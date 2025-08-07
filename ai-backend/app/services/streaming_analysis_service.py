"""
Streaming Analysis Service - Real-time AI Response Streaming
Provides WebSocket-based streaming of AI analysis results with progressive updates
"""

from typing import AsyncGenerator, Dict, Any, List, Optional, Callable
import asyncio
import json
import time
from datetime import datetime
from dataclasses import dataclass, asdict
from enum import Enum
from fastapi import WebSocket, WebSocketDisconnect
import structlog
from collections import defaultdict
import uuid

logger = structlog.get_logger()

class StreamEventType(Enum):
    STATUS = "status"
    PROGRESS = "progress"
    PARTIAL_RESULT = "partial_result"
    PROVIDER_UPDATE = "provider_update"
    INTERMEDIATE_CONSENSUS = "intermediate_consensus"
    FINAL_RESULT = "final_result"
    ERROR = "error"
    CANCELLED = "cancelled"

@dataclass
class StreamEvent:
    type: StreamEventType
    data: Dict[str, Any]
    timestamp: float
    stream_id: str
    provider: Optional[str] = None
    progress: Optional[float] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

@dataclass
class StreamSession:
    stream_id: str
    websocket: WebSocket
    query: str
    task_type: str
    user_id: str
    start_time: float
    status: str = "active"
    progress: float = 0.0
    provider_results: Dict[str, Any] = None
    total_providers: int = 0
    completed_providers: int = 0
    
    def __post_init__(self):
        if self.provider_results is None:
            self.provider_results = {}

class StreamingAnalysisService:
    def __init__(self, provider_manager, cache_service=None, error_recovery=None):
        self.provider_manager = provider_manager
        self.cache_service = cache_service
        self.error_recovery = error_recovery
        self.active_streams: Dict[str, StreamSession] = {}
        self.stream_stats = {
            'total_streams': 0,
            'active_streams': 0,
            'completed_streams': 0,
            'cancelled_streams': 0,
            'error_streams': 0
        }

    async def start_streaming_analysis(
        self,
        websocket: WebSocket,
        query: str,
        task_type: str,
        user_id: str,
        language: str = 'en',
        min_providers: int = 2,
        use_cache: bool = True
    ) -> str:
        """Start a new streaming analysis session"""
        stream_id = str(uuid.uuid4())
        
        # Create stream session
        session = StreamSession(
            stream_id=stream_id,
            websocket=websocket,
            query=query,
            task_type=task_type,
            user_id=user_id,
            start_time=time.time()
        )
        
        self.active_streams[stream_id] = session
        self.stream_stats['total_streams'] += 1
        self.stream_stats['active_streams'] += 1
        
        try:
            await self._run_streaming_analysis(session, language, min_providers, use_cache)
        except Exception as e:
            await self._handle_stream_error(session, e)
        finally:
            await self._cleanup_stream(stream_id)
        
        return stream_id

    async def _run_streaming_analysis(
        self,
        session: StreamSession,
        language: str,
        min_providers: int,
        use_cache: bool
    ):
        """Run the streaming analysis process"""
        try:
            # Initial status
            await self._send_stream_event(
                session,
                StreamEventType.STATUS,
                {
                    'message': 'Starting analysis...',
                    'stage': 'initialization'
                }
            )
            
            # Check cache first if enabled
            if use_cache and self.cache_service:
                await self._send_stream_event(
                    session,
                    StreamEventType.STATUS,
                    {
                        'message': 'Checking cache...',
                        'stage': 'cache_check'
                    }
                )
                
                cached_result = await self.cache_service.get_cached_result(
                    session.query,
                    {'language': language, 'task_type': session.task_type}
                )
                
                if cached_result:
                    await self._send_stream_event(
                        session,
                        StreamEventType.FINAL_RESULT,
                        {
                            'result': cached_result,
                            'source': 'cache',
                            'processing_time': time.time() - session.start_time
                        }
                    )
                    return
            
            # Select providers for streaming
            selected_providers = self.provider_manager._select_providers(
                self.provider_manager.TaskType(session.task_type.upper()),
                min_providers
            )
            
            session.total_providers = len(selected_providers)
            
            await self._send_stream_event(
                session,
                StreamEventType.STATUS,
                {
                    'message': f'Starting analysis with {len(selected_providers)} providers...',
                    'stage': 'provider_selection',
                    'providers': selected_providers
                }
            )
            
            # Start parallel provider streams
            await self._run_parallel_provider_analysis(session, selected_providers, language)
            
        except Exception as e:
            logger.error(f"Streaming analysis failed for {session.stream_id}", error=str(e))
            raise

    async def _run_parallel_provider_analysis(
        self,
        session: StreamSession,
        providers: List[str],
        language: str
    ):
        """Run analysis on multiple providers in parallel with streaming updates"""
        # Create provider tasks
        provider_tasks = []
        for provider in providers:
            task = self._stream_provider_analysis(session, provider, language)
            provider_tasks.append((provider, task))
        
        # Process provider streams as they complete
        completed_tasks = []
        
        try:
            # Use asyncio.as_completed for streaming results
            for coro in asyncio.as_completed([task for _, task in provider_tasks]):
                try:
                    provider_result = await coro
                    completed_tasks.append(provider_result)
                    
                    # Find which provider completed
                    provider_name = provider_result['provider']
                    session.provider_results[provider_name] = provider_result
                    session.completed_providers += 1
                    
                    # Update progress
                    progress = (session.completed_providers / session.total_providers) * 100
                    session.progress = progress
                    
                    await self._send_stream_event(
                        session,
                        StreamEventType.PROVIDER_UPDATE,
                        {
                            'provider': provider_name,
                            'result': provider_result,
                            'progress': progress
                        }
                    )
                    
                    # Generate intermediate consensus if we have multiple results
                    if len(session.provider_results) >= 2:
                        intermediate_consensus = await self._generate_intermediate_consensus(
                            session.provider_results
                        )
                        
                        await self._send_stream_event(
                            session,
                            StreamEventType.INTERMEDIATE_CONSENSUS,
                            {
                                'consensus': intermediate_consensus,
                                'providers_count': len(session.provider_results),
                                'progress': progress
                            }
                        )
                    
                except Exception as provider_error:
                    logger.error(f"Provider analysis failed", 
                               provider=provider_name if 'provider_name' in locals() else 'unknown',
                               error=str(provider_error))
                    continue
            
            # Generate final consensus
            if session.provider_results:
                final_result = await self._generate_final_consensus(session)
                
                # Cache the result if cache service is available
                if self.cache_service:
                    await self.cache_service.store_result(
                        session.query,
                        final_result,
                        context={'language': language, 'task_type': session.task_type}
                    )
                
                await self._send_stream_event(
                    session,
                    StreamEventType.FINAL_RESULT,
                    {
                        'result': final_result,
                        'processing_time': time.time() - session.start_time,
                        'providers_used': list(session.provider_results.keys())
                    }
                )
            else:
                raise Exception("No providers returned valid results")
                
        except Exception as e:
            logger.error(f"Parallel provider analysis failed", error=str(e))
            raise

    async def _stream_provider_analysis(
        self,
        session: StreamSession,
        provider: str,
        language: str
    ) -> Dict[str, Any]:
        """Stream analysis from a single provider"""
        start_time = time.time()
        
        try:
            await self._send_stream_event(
                session,
                StreamEventType.STATUS,
                {
                    'message': f'Starting {provider} analysis...',
                    'stage': f'provider_{provider}',
                    'provider': provider
                }
            )
            
            # Execute provider analysis with error recovery if available
            if self.error_recovery:
                result = await self.error_recovery.execute_with_recovery(
                    provider,
                    self._call_provider_with_streaming,
                    session,
                    provider,
                    language
                )
            else:
                result = await self._call_provider_with_streaming(
                    session,
                    provider,
                    language
                )
            
            processing_time = time.time() - start_time
            
            return {
                'provider': provider,
                'result': result,
                'confidence': result.get('confidence', 0.8),
                'processing_time': processing_time,
                'timestamp': time.time()
            }
            
        except Exception as e:
            logger.error(f"Provider {provider} failed", error=str(e))
            raise

    async def _call_provider_with_streaming(
        self,
        session: StreamSession,
        provider: str,
        language: str
    ) -> Dict[str, Any]:
        """Call provider with streaming progress updates"""
        # Simulate streaming progress for provider analysis
        stages = [
            ('preprocessing', 20, 'Preprocessing query...'),
            ('analysis', 60, 'Analyzing with AI...'),
            ('postprocessing', 90, 'Processing results...'),
            ('complete', 100, 'Analysis complete')
        ]
        
        for stage, progress, message in stages:
            await self._send_stream_event(
                session,
                StreamEventType.PROGRESS,
                {
                    'provider': provider,
                    'stage': stage,
                    'progress': progress,
                    'message': message
                }
            )
            
            # Small delay to simulate processing time
            await asyncio.sleep(0.5)
        
        # Call the actual provider (using the enhanced provider manager)
        task_type = self.provider_manager.TaskType(session.task_type.upper())
        provider_response = await self.provider_manager._get_provider_response(
            provider,
            session.query,
            task_type
        )
        
        if provider_response.error:
            raise provider_response.error
        
        return {
            'content': provider_response.response,
            'confidence': provider_response.confidence,
            'metadata': provider_response.metadata
        }

    async def _generate_intermediate_consensus(
        self,
        provider_results: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Generate intermediate consensus from partial results"""
        if len(provider_results) < 2:
            return {}
        
        # Convert provider results to the format expected by consensus generation
        responses = []
        for provider_name, result_data in provider_results.items():
            # Create a mock response object
            response = type('MockResponse', (), {
                'provider_name': provider_name,
                'response': result_data['result']['content'],
                'confidence': result_data['confidence']
            })()
            responses.append(response)
        
        # Generate consensus using the provider manager
        consensus = self.provider_manager._generate_consensus(responses)
        
        return {
            'partial_consensus': consensus,
            'providers_included': list(provider_results.keys()),
            'confidence': consensus.get('confidence', 0.8),
            'timestamp': time.time()
        }

    async def _generate_final_consensus(
        self,
        session: StreamSession
    ) -> Dict[str, Any]:
        """Generate final consensus from all provider results"""
        # Convert provider results to response objects
        responses = []
        for provider_name, result_data in session.provider_results.items():
            response = type('MockResponse', (), {
                'provider_name': provider_name,
                'response': result_data['result']['content'],
                'confidence': result_data['confidence']
            })()
            responses.append(response)
        
        # Generate final consensus
        consensus = self.provider_manager._generate_consensus(responses)
        
        # Calculate total cost
        total_cost = sum(
            result_data.get('cost', 0.0) 
            for result_data in session.provider_results.values()
        )
        
        return {
            'analysis': consensus['primary_response'],
            'confidence': consensus['confidence'],
            'providers_used': list(session.provider_results.keys()),
            'consensus_metadata': consensus.get('consensus_metadata', {}),
            'supporting_responses': consensus.get('supporting_responses', []),
            'total_cost': total_cost,
            'processing_time': time.time() - session.start_time,
            'stream_id': session.stream_id
        }

    async def _send_stream_event(
        self,
        session: StreamSession,
        event_type: StreamEventType,
        data: Dict[str, Any],
        provider: Optional[str] = None
    ):
        """Send stream event to WebSocket client"""
        try:
            event = StreamEvent(
                type=event_type,
                data=data,
                timestamp=time.time(),
                stream_id=session.stream_id,
                provider=provider,
                progress=session.progress
            )
            
            await session.websocket.send_json(event.to_dict())
            
            logger.debug(f"Sent stream event", 
                        stream_id=session.stream_id,
                        event_type=event_type.value)
            
        except WebSocketDisconnect:
            logger.info(f"WebSocket disconnected for stream {session.stream_id}")
            session.status = "disconnected"
            raise
        except Exception as e:
            logger.error(f"Failed to send stream event", 
                        stream_id=session.stream_id,
                        error=str(e))
            raise

    async def _handle_stream_error(
        self,
        session: StreamSession,
        error: Exception
    ):
        """Handle stream errors gracefully"""
        try:
            await self._send_stream_event(
                session,
                StreamEventType.ERROR,
                {
                    'error_message': str(error),
                    'error_type': type(error).__name__,
                    'processing_time': time.time() - session.start_time
                }
            )
            
            session.status = "error"
            self.stream_stats['error_streams'] += 1
            
        except Exception as send_error:
            logger.error(f"Failed to send error event", error=str(send_error))

    async def _cleanup_stream(self, stream_id: str):
        """Cleanup stream resources"""
        if stream_id in self.active_streams:
            session = self.active_streams[stream_id]
            
            if session.status == "active":
                session.status = "completed"
                self.stream_stats['completed_streams'] += 1
            
            self.stream_stats['active_streams'] -= 1
            del self.active_streams[stream_id]
            
            logger.info(f"Cleaned up stream {stream_id}")

    async def cancel_stream(self, stream_id: str) -> bool:
        """Cancel an active stream"""
        if stream_id not in self.active_streams:
            return False
        
        session = self.active_streams[stream_id]
        session.status = "cancelled"
        
        try:
            await self._send_stream_event(
                session,
                StreamEventType.CANCELLED,
                {
                    'message': 'Analysis cancelled by user',
                    'processing_time': time.time() - session.start_time
                }
            )
            
            self.stream_stats['cancelled_streams'] += 1
            
        except Exception as e:
            logger.error(f"Error sending cancellation event", error=str(e))
        
        await self._cleanup_stream(stream_id)
        return True

    def get_stream_status(self, stream_id: str) -> Optional[Dict[str, Any]]:
        """Get status of a specific stream"""
        if stream_id not in self.active_streams:
            return None
        
        session = self.active_streams[stream_id]
        return {
            'stream_id': stream_id,
            'status': session.status,
            'progress': session.progress,
            'query': session.query,
            'task_type': session.task_type,
            'user_id': session.user_id,
            'start_time': session.start_time,
            'elapsed_time': time.time() - session.start_time,
            'total_providers': session.total_providers,
            'completed_providers': session.completed_providers,
            'provider_results_count': len(session.provider_results)
        }

    def get_streaming_statistics(self) -> Dict[str, Any]:
        """Get comprehensive streaming statistics"""
        active_streams_info = []
        for stream_id, session in self.active_streams.items():
            active_streams_info.append({
                'stream_id': stream_id,
                'elapsed_time': time.time() - session.start_time,
                'progress': session.progress,
                'status': session.status
            })
        
        return {
            **self.stream_stats,
            'active_streams_details': active_streams_info,
            'average_processing_time': self._calculate_average_processing_time(),
            'success_rate': self._calculate_success_rate()
        }

    def _calculate_average_processing_time(self) -> float:
        """Calculate average processing time for completed streams"""
        # This would be implemented with persistent storage
        # For now, return a placeholder
        return 0.0

    def _calculate_success_rate(self) -> float:
        """Calculate success rate for streams"""
        total_completed = (self.stream_stats['completed_streams'] + 
                          self.stream_stats['error_streams'] + 
                          self.stream_stats['cancelled_streams'])
        
        if total_completed == 0:
            return 1.0
        
        return self.stream_stats['completed_streams'] / total_completed

    async def get_active_streams(self) -> List[Dict[str, Any]]:
        """Get information about all active streams"""
        return [
            self.get_stream_status(stream_id)
            for stream_id in self.active_streams.keys()
        ] 