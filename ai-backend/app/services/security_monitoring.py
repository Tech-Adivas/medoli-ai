"""
Security Monitoring Service
Real-time security monitoring and breach detection
"""

import asyncio
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional, Callable
from collections import defaultdict, deque
import structlog

logger = structlog.get_logger()

class SecurityEvent:
    """Security event for monitoring"""
    
    def __init__(self, event_type: str, user_id: str, details: Dict[str, Any], severity: str = "medium"):
        self.event_type = event_type
        self.user_id = user_id
        self.details = details
        self.severity = severity
        self.timestamp = datetime.utcnow()
        self.id = f"{event_type}_{user_id}_{self.timestamp.timestamp()}"

class SecurityMonitoringService:
    """Real-time security monitoring and breach detection"""
    
    def __init__(self):
        # Event storage
        self.events: deque = deque(maxlen=10000)  # Keep last 10k events
        self.user_events: Dict[str, deque] = defaultdict(lambda: deque(maxlen=1000))
        
        # Thresholds for alerts
        self.thresholds = {
            "failed_logins": {"count": 5, "window_minutes": 15},
            "data_access_frequency": {"count": 100, "window_minutes": 60},
            "unusual_locations": {"enabled": True},
            "privilege_escalation": {"enabled": True},
            "data_export_frequency": {"count": 10, "window_minutes": 60},
            "suspicious_queries": {"count": 50, "window_minutes": 30}
        }
        
        # Alert handlers
        self.alert_handlers: List[Callable] = []
        
        # Suspicious patterns
        self.suspicious_patterns = {
            "sql_injection": [r"(\b(union|select|insert|update|delete|drop|create)\b)", r"(--|/\*|\*/)"],
            "xss": [r"(<script|javascript:|on\w+\s*=)"],
            "path_traversal": [r"(\.\./|\.\.\\)"],
            "command_injection": [r"(;|\||&|\$\(|\`)"]
        }
        
        # IP whitelist/blacklist
        self.ip_whitelist = set()
        self.ip_blacklist = set()
        
        # User risk scores
        self.user_risk_scores: Dict[str, float] = defaultdict(float)
        
        # Monitoring state
        self.is_monitoring = True
        self.alert_cooldown: Dict[str, datetime] = {}
    
    async def monitor_event(self, event: SecurityEvent):
        """Monitor a security event"""
        try:
            if not self.is_monitoring:
                return
            
            # Store event
            self.events.append(event)
            self.user_events[event.user_id].append(event)
            
            # Analyze event
            await self._analyze_event(event)
            
            # Check thresholds
            await self._check_thresholds(event.user_id)
            
            # Update risk score
            self._update_risk_score(event)
            
            logger.info("Security event monitored", 
                       event_type=event.event_type,
                       user_id=event.user_id,
                       severity=event.severity)
            
        except Exception as e:
            logger.error("Failed to monitor security event", error=str(e))
    
    async def _analyze_event(self, event: SecurityEvent):
        """Analyze a security event for suspicious patterns"""
        try:
            # Check for suspicious patterns in details
            if "request_data" in event.details:
                request_data = str(event.details["request_data"])
                
                for pattern_name, patterns in self.suspicious_patterns.items():
                    for pattern in patterns:
                        if pattern in request_data.lower():
                            await self._trigger_alert(
                                f"suspicious_pattern_{pattern_name}",
                                event.user_id,
                                {
                                    "pattern": pattern_name,
                                    "request_data": request_data[:200],  # Truncate for logging
                                    "original_event": event.event_type
                                },
                                "high"
                            )
            
            # Check for unusual activity
            if event.event_type == "login_attempt":
                await self._check_login_patterns(event)
            elif event.event_type == "data_access":
                await self._check_data_access_patterns(event)
            elif event.event_type == "privilege_change":
                await self._check_privilege_escalation(event)
                
        except Exception as e:
            logger.error("Failed to analyze security event", error=str(e))
    
    async def _check_login_patterns(self, event: SecurityEvent):
        """Check for suspicious login patterns"""
        try:
            user_events = self.user_events[event.user_id]
            recent_failed_logins = [
                e for e in user_events 
                if e.event_type == "login_failed" 
                and e.timestamp > datetime.utcnow() - timedelta(minutes=15)
            ]
            
            if len(recent_failed_logins) >= self.thresholds["failed_logins"]["count"]:
                await self._trigger_alert(
                    "multiple_failed_logins",
                    event.user_id,
                    {
                        "failed_attempts": len(recent_failed_logins),
                        "time_window": "15 minutes"
                    },
                    "high"
                )
                
        except Exception as e:
            logger.error("Failed to check login patterns", error=str(e))
    
    async def _check_data_access_patterns(self, event: SecurityEvent):
        """Check for suspicious data access patterns"""
        try:
            user_events = self.user_events[event.user_id]
            recent_data_access = [
                e for e in user_events 
                if e.event_type == "data_access" 
                and e.timestamp > datetime.utcnow() - timedelta(minutes=60)
            ]
            
            if len(recent_data_access) >= self.thresholds["data_access_frequency"]["count"]:
                await self._trigger_alert(
                    "excessive_data_access",
                    event.user_id,
                    {
                        "access_count": len(recent_data_access),
                        "time_window": "60 minutes"
                    },
                    "medium"
                )
                
        except Exception as e:
            logger.error("Failed to check data access patterns", error=str(e))
    
    async def _check_privilege_escalation(self, event: SecurityEvent):
        """Check for privilege escalation attempts"""
        try:
            if self.thresholds["privilege_escalation"]["enabled"]:
                await self._trigger_alert(
                    "privilege_escalation_attempt",
                    event.user_id,
                    {
                        "new_privileges": event.details.get("new_privileges", []),
                        "previous_privileges": event.details.get("previous_privileges", [])
                    },
                    "high"
                )
                
        except Exception as e:
            logger.error("Failed to check privilege escalation", error=str(e))
    
    async def _check_thresholds(self, user_id: str):
        """Check if user has exceeded any thresholds"""
        try:
            user_events = self.user_events[user_id]
            now = datetime.utcnow()
            
            # Check failed logins
            recent_failed_logins = [
                e for e in user_events 
                if e.event_type == "login_failed" 
                and e.timestamp > now - timedelta(minutes=self.thresholds["failed_logins"]["window_minutes"])
            ]
            
            if len(recent_failed_logins) >= self.thresholds["failed_logins"]["count"]:
                await self._trigger_alert(
                    "threshold_exceeded_failed_logins",
                    user_id,
                    {
                        "count": len(recent_failed_logins),
                        "threshold": self.thresholds["failed_logins"]["count"]
                    },
                    "high"
                )
            
            # Check data access frequency
            recent_data_access = [
                e for e in user_events 
                if e.event_type == "data_access" 
                and e.timestamp > now - timedelta(minutes=self.thresholds["data_access_frequency"]["window_minutes"])
            ]
            
            if len(recent_data_access) >= self.thresholds["data_access_frequency"]["count"]:
                await self._trigger_alert(
                    "threshold_exceeded_data_access",
                    user_id,
                    {
                        "count": len(recent_data_access),
                        "threshold": self.thresholds["data_access_frequency"]["count"]
                    },
                    "medium"
                )
                
        except Exception as e:
            logger.error("Failed to check thresholds", error=str(e))
    
    def _update_risk_score(self, event: SecurityEvent):
        """Update user risk score based on events"""
        try:
            base_score = 0
            
            # Assign base scores by event type
            event_scores = {
                "login_failed": 10,
                "suspicious_pattern": 50,
                "privilege_escalation_attempt": 100,
                "data_access": 1,
                "login_success": -5
            }
            
            base_score = event_scores.get(event.event_type, 0)
            
            # Adjust by severity
            severity_multipliers = {
                "low": 0.5,
                "medium": 1.0,
                "high": 2.0,
                "critical": 5.0
            }
            
            multiplier = severity_multipliers.get(event.severity, 1.0)
            score_change = base_score * multiplier
            
            # Apply score change with decay
            current_score = self.user_risk_scores[event.user_id]
            decay_factor = 0.95  # 5% decay per event
            new_score = (current_score * decay_factor) + score_change
            
            self.user_risk_scores[event.user_id] = max(0, new_score)
            
        except Exception as e:
            logger.error("Failed to update risk score", error=str(e))
    
    async def _trigger_alert(self, alert_type: str, user_id: str, details: Dict[str, Any], severity: str):
        """Trigger a security alert"""
        try:
            # Check cooldown
            alert_key = f"{alert_type}_{user_id}"
            if alert_key in self.alert_cooldown:
                last_alert = self.alert_cooldown[alert_key]
                if datetime.utcnow() - last_alert < timedelta(minutes=5):
                    return  # Still in cooldown
            
            # Create alert
            alert = {
                "alert_type": alert_type,
                "user_id": user_id,
                "details": details,
                "severity": severity,
                "timestamp": datetime.utcnow().isoformat(),
                "risk_score": self.user_risk_scores[user_id]
            }
            
            # Update cooldown
            self.alert_cooldown[alert_key] = datetime.utcnow()
            
            # Log alert
            logger.warning("Security alert triggered", **alert)
            
            # Call alert handlers
            for handler in self.alert_handlers:
                try:
                    await handler(alert)
                except Exception as e:
                    logger.error("Alert handler failed", error=str(e))
            
        except Exception as e:
            logger.error("Failed to trigger alert", error=str(e))
    
    def add_alert_handler(self, handler: Callable):
        """Add an alert handler"""
        self.alert_handlers.append(handler)
    
    def get_user_risk_score(self, user_id: str) -> float:
        """Get current risk score for a user"""
        return self.user_risk_scores.get(user_id, 0.0)
    
    def get_security_events(self, user_id: Optional[str] = None, 
                          event_type: Optional[str] = None,
                          hours: int = 24) -> List[Dict[str, Any]]:
        """Get security events with filters"""
        try:
            cutoff_time = datetime.utcnow() - timedelta(hours=hours)
            
            if user_id:
                events = self.user_events.get(user_id, [])
            else:
                events = list(self.events)
            
            # Filter by time and type
            filtered_events = [
                {
                    "id": e.id,
                    "event_type": e.event_type,
                    "user_id": e.user_id,
                    "severity": e.severity,
                    "timestamp": e.timestamp.isoformat(),
                    "details": e.details
                }
                for e in events
                if e.timestamp > cutoff_time
                and (event_type is None or e.event_type == event_type)
            ]
            
            return filtered_events
            
        except Exception as e:
            logger.error("Failed to get security events", error=str(e))
            return []
    
    def get_security_summary(self) -> Dict[str, Any]:
        """Get security monitoring summary"""
        try:
            now = datetime.utcnow()
            last_24h = now - timedelta(hours=24)
            
            recent_events = [e for e in self.events if e.timestamp > last_24h]
            
            summary = {
                "total_events_24h": len(recent_events),
                "high_severity_events": len([e for e in recent_events if e.severity == "high"]),
                "critical_severity_events": len([e for e in recent_events if e.severity == "critical"]),
                "active_users": len(self.user_events),
                "high_risk_users": len([uid for uid, score in self.user_risk_scores.items() if score > 50]),
                "monitoring_active": self.is_monitoring,
                "last_updated": now.isoformat()
            }
            
            return summary
            
        except Exception as e:
            logger.error("Failed to get security summary", error=str(e))
            return {}
    
    def set_threshold(self, threshold_name: str, value: Any):
        """Update a monitoring threshold"""
        if threshold_name in self.thresholds:
            self.thresholds[threshold_name].update(value)
            logger.info("Threshold updated", threshold_name=threshold_name, value=value)
    
    def enable_monitoring(self):
        """Enable security monitoring"""
        self.is_monitoring = True
        logger.info("Security monitoring enabled")
    
    def disable_monitoring(self):
        """Disable security monitoring"""
        self.is_monitoring = False
        logger.info("Security monitoring disabled") 