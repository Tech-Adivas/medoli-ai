"""
Base Autonomous Agent Class
Foundation for all autonomous agents in the Medoli AI system
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional
from datetime import datetime
import logging
import asyncio
from dataclasses import dataclass
from enum import Enum

logger = logging.getLogger(__name__)

class AgentStatus(Enum):
    """Agent operational status"""
    IDLE = "idle"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    ESCALATED = "escalated"

class AgentPriority(Enum):
    """Agent execution priority"""
    LOW = "low"
    NORMAL = "normal"
    HIGH = "high"
    CRITICAL = "critical"

@dataclass
class AgentResult:
    """Standard result structure for agent operations"""
    success: bool
    data: Dict[str, Any]
    status: AgentStatus
    timestamp: datetime
    processing_time: float
    confidence_score: float
    requires_escalation: bool = False
    escalation_reason: Optional[str] = None
    metadata: Dict[str, Any] = None

class BaseAutonomousAgent(ABC):
    """Base class for all autonomous agents"""
    
    def __init__(self, agent_name: str, agent_id: str):
        self.agent_name = agent_name
        self.agent_id = agent_id
        self.status = AgentStatus.IDLE
        self.start_time = None
        self.processing_time = 0.0
        self.confidence_score = 0.0
        self.requires_escalation = False
        self.escalation_reason = None
        self.metadata = {}
        
        # Initialize agent-specific components
        self._initialize_agent()
    
    @abstractmethod
    def _initialize_agent(self) -> None:
        """Initialize agent-specific components"""
        pass
    
    @abstractmethod
    async def _validate_input(self, input_data: Dict[str, Any]) -> bool:
        """Validate input data for the agent"""
        pass
    
    @abstractmethod
    async def _process_data(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process input data and return results"""
        pass
    
    @abstractmethod
    async def _validate_output(self, output_data: Dict[str, Any]) -> bool:
        """Validate output data from the agent"""
        pass
    
    async def execute(self, input_data: Dict[str, Any], priority: AgentPriority = AgentPriority.NORMAL) -> AgentResult:
        """Execute the autonomous agent"""
        try:
            start_time = datetime.utcnow()
            self.start_time = start_time
            self.status = AgentStatus.PROCESSING
            
            logger.info(f"Agent {self.agent_name} starting execution with priority {priority.value}")
            
            # Validate input
            if not await self._validate_input(input_data):
                raise ValueError(f"Invalid input data for agent {self.agent_name}")
            
            # Process data
            output_data = await self._process_data(input_data)
            
            # Validate output
            if not await self._validate_output(output_data):
                raise ValueError(f"Invalid output data from agent {self.agent_name}")
            
            # Calculate processing time
            end_time = datetime.utcnow()
            processing_time = (end_time - start_time).total_seconds()
            self.processing_time = processing_time
            
            # Determine status
            if self.requires_escalation:
                self.status = AgentStatus.ESCALATED
            else:
                self.status = AgentStatus.COMPLETED
            
            # Create result
            result = AgentResult(
                success=True,
                data=output_data,
                status=self.status,
                timestamp=end_time,
                processing_time=processing_time,
                confidence_score=self.confidence_score,
                requires_escalation=self.requires_escalation,
                escalation_reason=self.escalation_reason,
                metadata=self.metadata
            )
            
            logger.info(f"Agent {self.agent_name} completed successfully in {processing_time:.2f}s")
            return result
            
        except Exception as e:
            self.status = AgentStatus.FAILED
            end_time = datetime.utcnow()
            processing_time = (end_time - start_time).total_seconds() if self.start_time else 0.0
            
            logger.error(f"Agent {self.agent_name} failed: {str(e)}")
            
            return AgentResult(
                success=False,
                data={"error": str(e)},
                status=AgentStatus.FAILED,
                timestamp=end_time,
                processing_time=processing_time,
                confidence_score=0.0,
                requires_escalation=True,
                escalation_reason=f"Agent execution failed: {str(e)}",
                metadata=self.metadata
            )
    
    async def _escalate(self, reason: str) -> None:
        """Mark agent for escalation"""
        self.requires_escalation = True
        self.escalation_reason = reason
        logger.warning(f"Agent {self.agent_name} escalated: {reason}")
    
    def _update_confidence_score(self, score: float) -> None:
        """Update agent confidence score"""
        self.confidence_score = max(0.0, min(1.0, score))
    
    def _add_metadata(self, key: str, value: Any) -> None:
        """Add metadata to agent result"""
        self.metadata[key] = value
    
    async def _log_agent_activity(self, activity: str, details: Dict[str, Any] = None) -> None:
        """Log agent activity for monitoring and debugging"""
        log_data = {
            "agent_name": self.agent_name,
            "agent_id": self.agent_id,
            "activity": activity,
            "timestamp": datetime.utcnow().isoformat(),
            "status": self.status.value,
            "confidence_score": self.confidence_score
        }
        
        if details:
            log_data.update(details)
        
        logger.info(f"Agent activity: {log_data}")
    
    def get_agent_info(self) -> Dict[str, Any]:
        """Get agent information for monitoring"""
        return {
            "agent_name": self.agent_name,
            "agent_id": self.agent_id,
            "status": self.status.value,
            "confidence_score": self.confidence_score,
            "processing_time": self.processing_time,
            "requires_escalation": self.requires_escalation,
            "escalation_reason": self.escalation_reason,
            "metadata": self.metadata
        } 