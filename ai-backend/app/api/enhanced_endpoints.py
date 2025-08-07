"""
Enhanced API Endpoints - Integration of All Advanced Services
Provides comprehensive API endpoints for the enhanced AI system
"""

from fastapi import APIRouter, HTTPException, WebSocket, WebSocketDisconnect, BackgroundTasks, Depends
from typing import Dict, List, Optional, Any
import structlog
from datetime import datetime
import json
import asyncio

# Import all the enhanced services
from app.services.enhanced_provider_manager import EnhancedProviderManager, TaskType
from app.services.enhanced_cache_service import EnhancedCacheService
from app.services.error_recovery_service import EnhancedErrorRecovery
from app.services.streaming_analysis_service import StreamingAnalysisService
from app.services.advanced_analytics import AdvancedAnalytics
from app.services.provider_scaling import ProviderScaling
from app.services.alert_system import AlertingSystem, NotificationConfig

logger = structlog.get_logger()

# Initialize services
provider_manager = EnhancedProviderManager()
cache_service = EnhancedCacheService()
error_recovery = EnhancedErrorRecovery()
streaming_service = StreamingAnalysisService(provider_manager, cache_service, error_recovery)
analytics_service = AdvancedAnalytics()
scaling_service = ProviderScaling(provider_manager, analytics_service)
alert_system = AlertingSystem()

router = APIRouter(prefix="/api/v2", tags=["Enhanced AI Services"])

# WebSocket connections for real-time updates
active_connections: List[WebSocket] = []

async def broadcast_to_websockets(message: Dict[str, Any]):
    """Broadcast message to all connected WebSocket clients"""
    if active_connections:
        disconnected = []
        for connection in active_connections:
            try:
                await connection.send_json(message)
            except:
                disconnected.append(connection)
        
        # Remove disconnected clients
        for conn in disconnected:
            active_connections.remove(conn)

# Enhanced Symptom Analysis Endpoint
@router.post("/analyze-symptoms-enhanced")
async def analyze_symptoms_enhanced(
    symptoms: str,
    language: str = "en",
    patient_context: Optional[Dict[str, Any]] = None,
    use_cache: bool = True,
    use_ensemble: bool = True,
    min_providers: int = 2
):
    """Enhanced symptom analysis with caching, error recovery, and ensemble processing"""
    try:
        # Check cache first if enabled
        if use_cache:
            cache_context = {
                'language': language,
                'patient_context': patient_context,
                'task_type': 'symptom_analysis'
            }
            cached_result = await cache_service.get_cached_result(symptoms, cache_context)
            
            if cached_result:
                logger.info("Returning cached symptom analysis result")
                return {
                    "success": True,
                    "analysis": cached_result,
                    "source": "cache",
                    "processing_time": 0.1
                }
        
        # Perform enhanced analysis
        if use_ensemble:
            result = await provider_manager.get_ensemble_analysis(
                query=symptoms,
                task_type=TaskType.SYMPTOM_ANALYSIS,
                min_providers=min_providers,
                use_consensus=True
            )
        else:
            # Use error recovery for single provider
            result = await error_recovery.execute_with_recovery(
                'medgemma',
                provider_manager._get_provider_response,
                'medgemma',
                symptoms,
                TaskType.SYMPTOM_ANALYSIS
            )
        
        # Cache the result
        if use_cache and result:
            await cache_service.store_result(
                symptoms,
                result,
                context=cache_context,
                provider_scores={p: 1.0 for p in result.get('providers_used', [])}
            )
        
        # Monitor for alerts
        if result.get('confidence', 0) < 0.5:
            await alert_system.create_alert(
                type=alert_system.AlertType.SYSTEM,
                severity=alert_system.AlertSeverity.WARNING,
                title="Low Confidence Analysis",
                message=f"Symptom analysis returned low confidence: {result.get('confidence', 0):.2f}",
                metadata={'symptoms': symptoms, 'confidence': result.get('confidence', 0)}
            )
        
        return {
            "success": True,
            "analysis": result,
            "source": "ai_ensemble" if use_ensemble else "ai_single",
            "processing_time": result.get('latency', 0)
        }
        
    except Exception as e:
        logger.error(f"Enhanced symptom analysis failed: {str(e)}")
        
        # Create alert for analysis failure
        await alert_system.create_alert(
            type=alert_system.AlertType.SYSTEM,
            severity=alert_system.AlertSeverity.ERROR,
            title="Symptom Analysis Failed",
            message=f"Analysis failed: {str(e)}",
            metadata={'symptoms': symptoms, 'error': str(e)}
        )
        
        raise HTTPException(status_code=500, detail=str(e))

# Streaming Analysis WebSocket Endpoint
@router.websocket("/analyze-symptoms-stream")
async def analyze_symptoms_stream(websocket: WebSocket):
    """WebSocket endpoint for streaming symptom analysis"""
    await websocket.accept()
    active_connections.append(websocket)
    
    try:
        while True:
            # Wait for analysis request
            data = await websocket.receive_json()
            
            symptoms = data.get('symptoms', '')
            language = data.get('language', 'en')
            user_id = data.get('user_id', 'anonymous')
            
            if not symptoms:
                await websocket.send_json({
                    'type': 'error',
                    'message': 'No symptoms provided'
                })
                continue
            
            # Start streaming analysis
            stream_id = await streaming_service.start_streaming_analysis(
                websocket=websocket,
                query=symptoms,
                task_type='symptom_analysis',
                user_id=user_id,
                language=language
            )
            
    except WebSocketDisconnect:
        if websocket in active_connections:
            active_connections.remove(websocket)
        logger.info("WebSocket client disconnected")
    except Exception as e:
        logger.error(f"WebSocket error: {str(e)}")
        if websocket in active_connections:
            active_connections.remove(websocket)

# Provider Management Endpoints
@router.get("/providers/status")
async def get_providers_status():
    """Get comprehensive provider status and statistics"""
    try:
        stats = provider_manager.get_provider_statistics()
        health_report = error_recovery.get_system_health()
        scaling_status = scaling_service.get_scaling_status()
        
        return {
            "success": True,
            "provider_stats": stats,
            "system_health": health_report,
            "scaling_status": scaling_status,
            "timestamp": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Failed to get provider status: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/providers/{provider_name}/scale")
async def manual_provider_scaling(
    provider_name: str,
    action: str,
    new_weight: Optional[float] = None
):
    """Manually trigger provider scaling action"""
    try:
        scaling_action = scaling_service.ScalingAction(action.upper())
        success = await scaling_service.manual_scaling_action(
            provider_name,
            scaling_action,
            new_weight
        )
        
        if success:
            # Broadcast scaling update
            await broadcast_to_websockets({
                'type': 'scaling_update',
                'provider': provider_name,
                'action': action,
                'new_weight': new_weight,
                'timestamp': datetime.utcnow().isoformat()
            })
            
            return {
                "success": True,
                "message": f"Scaling action {action} applied to {provider_name}"
            }
        else:
            raise HTTPException(status_code=400, detail="Scaling action failed")
            
    except ValueError as e:
        raise HTTPException(status_code=400, detail=f"Invalid action: {action}")
    except Exception as e:
        logger.error(f"Manual scaling failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

# Analytics Endpoints
@router.get("/analytics/performance")
async def get_performance_analytics(
    time_window: str = "24h",
    provider: Optional[str] = None
):
    """Get comprehensive performance analytics"""
    try:
        # Get current provider metrics
        provider_stats = provider_manager.get_provider_statistics()
        
        # Convert to format expected by analytics service
        metrics_data = {}
        for provider_name, stats in provider_stats.items():
            metrics_data[provider_name] = [{
                'timestamp': datetime.utcnow(),
                'response_time': stats.get('avg_response_time', 1000),
                'success_rate': stats.get('success_rate', 0.95),
                'error_rate': 1 - stats.get('success_rate', 0.95),
                'cost_per_request': stats.get('total_cost', 0.01) / max(stats.get('total_requests', 1), 1)
            }]
        
        # Perform analytics
        analysis = await analytics_service.analyze_provider_performance(
            metrics_data,
            time_window
        )
        
        return {
            "success": True,
            "analytics": analysis,
            "time_window": time_window,
            "timestamp": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Performance analytics failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/analytics/insights")
async def get_real_time_insights():
    """Get real-time analytics insights"""
    try:
        insights = await analytics_service.get_real_time_insights()
        return {
            "success": True,
            "insights": insights,
            "timestamp": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Real-time insights failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

# Cache Management Endpoints
@router.get("/cache/statistics")
async def get_cache_statistics():
    """Get cache performance statistics"""
    try:
        stats = await cache_service.get_cache_statistics()
        return {
            "success": True,
            "cache_stats": stats,
            "timestamp": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Cache statistics failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/cache/invalidate")
async def invalidate_cache(
    pattern: Optional[str] = None,
    tags: Optional[List[str]] = None,
    older_than: Optional[int] = None
):
    """Invalidate cache entries based on criteria"""
    try:
        count = await cache_service.invalidate_cache(pattern, tags, older_than)
        return {
            "success": True,
            "invalidated_count": count,
            "message": f"Invalidated {count} cache entries"
        }
        
    except Exception as e:
        logger.error(f"Cache invalidation failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/cache/optimize")
async def optimize_cache():
    """Optimize cache by removing least used entries"""
    try:
        result = await cache_service.optimize_cache()
        return {
            "success": True,
            "optimization_result": result
        }
        
    except Exception as e:
        logger.error(f"Cache optimization failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

# Alert Management Endpoints
@router.get("/alerts/active")
async def get_active_alerts(
    severity: Optional[str] = None,
    provider: Optional[str] = None,
    alert_type: Optional[str] = None
):
    """Get active alerts with optional filtering"""
    try:
        severity_enum = alert_system.AlertSeverity(severity) if severity else None
        type_enum = alert_system.AlertType(alert_type) if alert_type else None
        
        alerts = alert_system.get_active_alerts(severity_enum, provider, type_enum)
        
        return {
            "success": True,
            "alerts": [
                {
                    "id": alert.id,
                    "type": alert.type.value,
                    "severity": alert.severity.value,
                    "title": alert.title,
                    "message": alert.message,
                    "provider": alert.provider,
                    "timestamp": alert.timestamp.isoformat(),
                    "status": alert.status.value,
                    "metadata": alert.metadata
                }
                for alert in alerts
            ],
            "total_count": len(alerts)
        }
        
    except Exception as e:
        logger.error(f"Failed to get active alerts: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/alerts/{alert_id}/acknowledge")
async def acknowledge_alert(alert_id: str, user_id: str):
    """Acknowledge an active alert"""
    try:
        success = await alert_system.acknowledge_alert(alert_id, user_id)
        
        if success:
            # Broadcast alert update
            await broadcast_to_websockets({
                'type': 'alert_acknowledged',
                'alert_id': alert_id,
                'user_id': user_id,
                'timestamp': datetime.utcnow().isoformat()
            })
            
            return {
                "success": True,
                "message": "Alert acknowledged successfully"
            }
        else:
            raise HTTPException(status_code=404, detail="Alert not found")
            
    except Exception as e:
        logger.error(f"Alert acknowledgment failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/alerts/{alert_id}/resolve")
async def resolve_alert(alert_id: str, user_id: Optional[str] = None):
    """Resolve an active alert"""
    try:
        success = await alert_system.resolve_alert(alert_id, user_id)
        
        if success:
            # Broadcast alert resolution
            await broadcast_to_websockets({
                'type': 'alert_resolved',
                'alert_id': alert_id,
                'user_id': user_id,
                'timestamp': datetime.utcnow().isoformat()
            })
            
            return {
                "success": True,
                "message": "Alert resolved successfully"
            }
        else:
            raise HTTPException(status_code=404, detail="Alert not found")
            
    except Exception as e:
        logger.error(f"Alert resolution failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/alerts/statistics")
async def get_alert_statistics():
    """Get comprehensive alert statistics"""
    try:
        stats = alert_system.get_alert_statistics()
        return {
            "success": True,
            "alert_stats": stats,
            "timestamp": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Alert statistics failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

# System Monitoring WebSocket
@router.websocket("/system-monitoring")
async def system_monitoring_websocket(websocket: WebSocket):
    """WebSocket endpoint for real-time system monitoring"""
    await websocket.accept()
    active_connections.append(websocket)
    
    try:
        # Send initial system status
        initial_status = {
            'type': 'system_status',
            'providers': provider_manager.get_provider_statistics(),
            'alerts': len(alert_system.get_active_alerts()),
            'cache_stats': await cache_service.get_cache_statistics(),
            'timestamp': datetime.utcnow().isoformat()
        }
        await websocket.send_json(initial_status)
        
        # Keep connection alive and send periodic updates
        while True:
            await asyncio.sleep(30)  # Send update every 30 seconds
            
            status_update = {
                'type': 'status_update',
                'providers': provider_manager.get_provider_statistics(),
                'system_health': error_recovery.get_system_health(),
                'timestamp': datetime.utcnow().isoformat()
            }
            await websocket.send_json(status_update)
            
    except WebSocketDisconnect:
        if websocket in active_connections:
            active_connections.remove(websocket)
        logger.info("System monitoring WebSocket disconnected")
    except Exception as e:
        logger.error(f"System monitoring WebSocket error: {str(e)}")
        if websocket in active_connections:
            active_connections.remove(websocket)

# Background Tasks
@router.on_event("startup")
async def startup_background_tasks():
    """Initialize background tasks for system monitoring"""
    asyncio.create_task(system_health_monitor())
    asyncio.create_task(performance_analytics_task())
    asyncio.create_task(cache_optimization_task())

async def system_health_monitor():
    """Background task to monitor system health and generate alerts"""
    while True:
        try:
            # Get current metrics
            provider_stats = provider_manager.get_provider_statistics()
            system_health = error_recovery.get_system_health()
            
            # Monitor system health
            await alert_system.monitor_system_health(provider_stats)
            
            # Perform scaling decisions
            scaling_decisions = await scaling_service.monitor_and_scale(provider_stats)
            
            # Broadcast updates if there are significant changes
            if scaling_decisions:
                await broadcast_to_websockets({
                    'type': 'scaling_decisions',
                    'decisions': [
                        {
                            'provider': d.provider,
                            'action': d.action.value,
                            'reason': d.reason,
                            'new_weight': d.new_weight
                        }
                        for d in scaling_decisions
                    ],
                    'timestamp': datetime.utcnow().isoformat()
                })
            
            await asyncio.sleep(60)  # Check every minute
            
        except Exception as e:
            logger.error(f"System health monitoring error: {str(e)}")
            await asyncio.sleep(60)

async def performance_analytics_task():
    """Background task to perform performance analytics"""
    while True:
        try:
            # Get provider metrics
            provider_stats = provider_manager.get_provider_statistics()
            
            # Convert to analytics format
            metrics_data = {}
            for provider_name, stats in provider_stats.items():
                metrics_data[provider_name] = [{
                    'timestamp': datetime.utcnow(),
                    'response_time': stats.get('avg_response_time', 1000),
                    'success_rate': stats.get('success_rate', 0.95),
                    'error_rate': 1 - stats.get('success_rate', 0.95),
                    'cost_per_request': stats.get('total_cost', 0.01) / max(stats.get('total_requests', 1), 1)
                }]
            
            # Perform analytics
            analysis = await analytics_service.analyze_provider_performance(metrics_data)
            
            # Broadcast analytics updates
            await broadcast_to_websockets({
                'type': 'analytics_update',
                'analytics': analysis,
                'timestamp': datetime.utcnow().isoformat()
            })
            
            await asyncio.sleep(300)  # Run every 5 minutes
            
        except Exception as e:
            logger.error(f"Performance analytics task error: {str(e)}")
            await asyncio.sleep(300)

async def cache_optimization_task():
    """Background task to optimize cache performance"""
    while True:
        try:
            # Optimize cache every hour
            await asyncio.sleep(3600)
            
            optimization_result = await cache_service.optimize_cache()
            logger.info("Cache optimization completed", **optimization_result)
            
        except Exception as e:
            logger.error(f"Cache optimization task error: {str(e)}")
            await asyncio.sleep(3600)

# Health Check Endpoint
@router.get("/health")
async def health_check():
    """Comprehensive health check endpoint"""
    try:
        health_status = {
            "status": "healthy",
            "timestamp": datetime.utcnow().isoformat(),
            "services": {
                "provider_manager": "healthy",
                "cache_service": "healthy",
                "error_recovery": "healthy",
                "streaming_service": "healthy",
                "analytics_service": "healthy",
                "scaling_service": "healthy",
                "alert_system": "healthy"
            },
            "system_health": error_recovery.get_system_health(),
            "active_connections": len(active_connections),
            "cache_stats": await cache_service.get_cache_statistics(),
            "provider_stats": provider_manager.get_provider_statistics()
        }
        
        return health_status
        
    except Exception as e:
        logger.error(f"Health check failed: {str(e)}")
        return {
            "status": "unhealthy",
            "error": str(e),
            "timestamp": datetime.utcnow().isoformat()
        } 