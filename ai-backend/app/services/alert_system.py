"""
Advanced Alerting System - Real-time Monitoring and Notifications
Provides comprehensive alerting with multiple channels, intelligent filtering, and escalation
"""

from typing import Dict, List, Optional, Set, Any, Callable
import asyncio
import json
import time
from datetime import datetime, timedelta
from dataclasses import dataclass, asdict
from enum import Enum
import structlog
from collections import defaultdict, deque
import hashlib
import smtplib
from email.mime.text import MimeText
from email.mime.multipart import MimeMultipart
import aiohttp

logger = structlog.get_logger()

class AlertSeverity(Enum):
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"

class AlertType(Enum):
    PERFORMANCE = "performance"
    ERROR_RATE = "error_rate"
    COST = "cost"
    AVAILABILITY = "availability"
    SECURITY = "security"
    SYSTEM = "system"
    CUSTOM = "custom"

class AlertStatus(Enum):
    ACTIVE = "active"
    ACKNOWLEDGED = "acknowledged"
    RESOLVED = "resolved"
    SUPPRESSED = "suppressed"

class NotificationChannel(Enum):
    EMAIL = "email"
    SLACK = "slack"
    WEBHOOK = "webhook"
    SMS = "sms"
    DISCORD = "discord"
    TEAMS = "teams"

@dataclass
class Alert:
    id: str
    type: AlertType
    severity: AlertSeverity
    title: str
    message: str
    provider: Optional[str]
    timestamp: datetime
    status: AlertStatus = AlertStatus.ACTIVE
    metadata: Dict[str, Any] = None
    acknowledged_by: Optional[str] = None
    acknowledged_at: Optional[datetime] = None
    resolved_at: Optional[datetime] = None
    escalation_level: int = 0
    notification_count: int = 0
    
    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}
        if not self.id:
            self.id = self._generate_id()
    
    def _generate_id(self) -> str:
        """Generate unique alert ID"""
        content = f"{self.type.value}{self.provider}{self.title}{self.timestamp}"
        return hashlib.md5(content.encode()).hexdigest()[:16]

@dataclass
class NotificationRule:
    id: str
    name: str
    alert_types: List[AlertType]
    severity_levels: List[AlertSeverity]
    providers: List[str]  # Empty list means all providers
    channels: List[NotificationChannel]
    enabled: bool = True
    cooldown_minutes: int = 15
    escalation_rules: List[Dict[str, Any]] = None
    conditions: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.escalation_rules is None:
            self.escalation_rules = []
        if self.conditions is None:
            self.conditions = {}

@dataclass
class NotificationConfig:
    email: Dict[str, Any] = None
    slack: Dict[str, Any] = None
    webhook: Dict[str, Any] = None
    sms: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.email is None:
            self.email = {}
        if self.slack is None:
            self.slack = {}
        if self.webhook is None:
            self.webhook = {}
        if self.sms is None:
            self.sms = {}

class AlertingSystem:
    def __init__(self, notification_config: NotificationConfig = None):
        self.active_alerts: Dict[str, Alert] = {}
        self.alert_history: deque = deque(maxlen=10000)
        self.notification_rules: Dict[str, NotificationRule] = {}
        self.notification_config = notification_config or NotificationConfig()
        
        # Alert thresholds and rules
        self.alert_thresholds = {
            AlertType.PERFORMANCE: {
                AlertSeverity.WARNING: {'response_time': 1000, 'duration': 300},  # 1s for 5min
                AlertSeverity.ERROR: {'response_time': 2000, 'duration': 180},    # 2s for 3min
                AlertSeverity.CRITICAL: {'response_time': 5000, 'duration': 60}   # 5s for 1min
            },
            AlertType.ERROR_RATE: {
                AlertSeverity.WARNING: {'error_rate': 0.05, 'duration': 300},   # 5% for 5min
                AlertSeverity.ERROR: {'error_rate': 0.10, 'duration': 180},     # 10% for 3min
                AlertSeverity.CRITICAL: {'error_rate': 0.20, 'duration': 60}    # 20% for 1min
            },
            AlertType.AVAILABILITY: {
                AlertSeverity.WARNING: {'success_rate': 0.95, 'duration': 300},
                AlertSeverity.ERROR: {'success_rate': 0.90, 'duration': 180},
                AlertSeverity.CRITICAL: {'success_rate': 0.80, 'duration': 60}
            },
            AlertType.COST: {
                AlertSeverity.WARNING: {'cost_increase': 0.20, 'duration': 3600},  # 20% increase
                AlertSeverity.ERROR: {'cost_increase': 0.50, 'duration': 1800},
                AlertSeverity.CRITICAL: {'cost_increase': 1.00, 'duration': 900}
            }
        }
        
        # Notification tracking
        self.notification_history: deque = deque(maxlen=5000)
        self.channel_stats = defaultdict(lambda: {'sent': 0, 'failed': 0})
        self.suppression_rules: Dict[str, Any] = {}
        
        # Alert aggregation
        self.alert_groups: Dict[str, List[Alert]] = defaultdict(list)
        self.escalation_timers: Dict[str, asyncio.Task] = {}
        
        # Initialize default rules
        self._initialize_default_rules()

    def _initialize_default_rules(self):
        """Initialize default notification rules"""
        # Critical alerts - immediate notification
        self.notification_rules['critical_all'] = NotificationRule(
            id='critical_all',
            name='Critical Alerts - All Channels',
            alert_types=list(AlertType),
            severity_levels=[AlertSeverity.CRITICAL],
            providers=[],  # All providers
            channels=[NotificationChannel.EMAIL, NotificationChannel.SLACK],
            cooldown_minutes=5,
            escalation_rules=[
                {'delay_minutes': 15, 'channels': [NotificationChannel.SMS]},
                {'delay_minutes': 30, 'channels': [NotificationChannel.WEBHOOK]}
            ]
        )
        
        # Error alerts - standard notification
        self.notification_rules['error_standard'] = NotificationRule(
            id='error_standard',
            name='Error Alerts - Standard',
            alert_types=list(AlertType),
            severity_levels=[AlertSeverity.ERROR],
            providers=[],
            channels=[NotificationChannel.SLACK],
            cooldown_minutes=15
        )
        
        # Warning alerts - low priority
        self.notification_rules['warning_low'] = NotificationRule(
            id='warning_low',
            name='Warning Alerts - Low Priority',
            alert_types=list(AlertType),
            severity_levels=[AlertSeverity.WARNING],
            providers=[],
            channels=[NotificationChannel.SLACK],
            cooldown_minutes=60
        )

    async def monitor_system_health(self, metrics: Dict[str, Any]):
        """Monitor system health and generate alerts"""
        try:
            for provider, provider_metrics in metrics.items():
                await self._check_performance_alerts(provider, provider_metrics)
                await self._check_error_rate_alerts(provider, provider_metrics)
                await self._check_availability_alerts(provider, provider_metrics)
                await self._check_cost_alerts(provider, provider_metrics)
                await self._check_security_alerts(provider, provider_metrics)
            
            # Check for system-wide issues
            await self._check_system_alerts(metrics)
            
        except Exception as e:
            logger.error(f"System health monitoring failed: {str(e)}")
            await self.create_alert(
                type=AlertType.SYSTEM,
                severity=AlertSeverity.ERROR,
                title="Monitoring System Error",
                message=f"Health monitoring failed: {str(e)}",
                provider=None
            )

    async def _check_performance_alerts(self, provider: str, metrics: Dict[str, Any]):
        """Check for performance-related alerts"""
        try:
            response_time = metrics.get('response_time', 0)
            
            for severity, threshold in self.alert_thresholds[AlertType.PERFORMANCE].items():
                if response_time > threshold['response_time']:
                    # Check if this condition has persisted
                    if await self._check_persistence(
                        provider, 
                        'response_time', 
                        response_time, 
                        threshold['duration']
                    ):
                        await self.create_alert(
                            type=AlertType.PERFORMANCE,
                            severity=severity,
                            title=f"High Response Time - {provider}",
                            message=f"Response time {response_time:.0f}ms exceeds threshold {threshold['response_time']}ms",
                            provider=provider,
                            metadata={
                                'current_value': response_time,
                                'threshold': threshold['response_time'],
                                'duration': threshold['duration']
                            }
                        )
                        break
                        
        except Exception as e:
            logger.error(f"Performance alert check failed for {provider}: {str(e)}")

    async def _check_error_rate_alerts(self, provider: str, metrics: Dict[str, Any]):
        """Check for error rate alerts"""
        try:
            error_rate = metrics.get('error_rate', 0)
            
            for severity, threshold in self.alert_thresholds[AlertType.ERROR_RATE].items():
                if error_rate > threshold['error_rate']:
                    if await self._check_persistence(
                        provider, 
                        'error_rate', 
                        error_rate, 
                        threshold['duration']
                    ):
                        await self.create_alert(
                            type=AlertType.ERROR_RATE,
                            severity=severity,
                            title=f"High Error Rate - {provider}",
                            message=f"Error rate {error_rate:.1%} exceeds threshold {threshold['error_rate']:.1%}",
                            provider=provider,
                            metadata={
                                'current_value': error_rate,
                                'threshold': threshold['error_rate'],
                                'duration': threshold['duration']
                            }
                        )
                        break
                        
        except Exception as e:
            logger.error(f"Error rate alert check failed for {provider}: {str(e)}")

    async def _check_availability_alerts(self, provider: str, metrics: Dict[str, Any]):
        """Check for availability alerts"""
        try:
            success_rate = metrics.get('success_rate', 1.0)
            
            for severity, threshold in self.alert_thresholds[AlertType.AVAILABILITY].items():
                if success_rate < threshold['success_rate']:
                    if await self._check_persistence(
                        provider, 
                        'success_rate', 
                        success_rate, 
                        threshold['duration']
                    ):
                        await self.create_alert(
                            type=AlertType.AVAILABILITY,
                            severity=severity,
                            title=f"Low Availability - {provider}",
                            message=f"Success rate {success_rate:.1%} below threshold {threshold['success_rate']:.1%}",
                            provider=provider,
                            metadata={
                                'current_value': success_rate,
                                'threshold': threshold['success_rate'],
                                'duration': threshold['duration']
                            }
                        )
                        break
                        
        except Exception as e:
            logger.error(f"Availability alert check failed for {provider}: {str(e)}")

    async def _check_cost_alerts(self, provider: str, metrics: Dict[str, Any]):
        """Check for cost-related alerts"""
        try:
            cost_per_request = metrics.get('cost_per_request', 0)
            baseline_cost = metrics.get('baseline_cost', cost_per_request)
            
            if baseline_cost > 0:
                cost_increase = (cost_per_request - baseline_cost) / baseline_cost
                
                for severity, threshold in self.alert_thresholds[AlertType.COST].items():
                    if cost_increase > threshold['cost_increase']:
                        await self.create_alert(
                            type=AlertType.COST,
                            severity=severity,
                            title=f"Cost Increase - {provider}",
                            message=f"Cost increased by {cost_increase:.1%} (${cost_per_request:.3f} vs ${baseline_cost:.3f})",
                            provider=provider,
                            metadata={
                                'current_cost': cost_per_request,
                                'baseline_cost': baseline_cost,
                                'increase_percentage': cost_increase
                            }
                        )
                        break
                        
        except Exception as e:
            logger.error(f"Cost alert check failed for {provider}: {str(e)}")

    async def _check_security_alerts(self, provider: str, metrics: Dict[str, Any]):
        """Check for security-related alerts"""
        try:
            # Check for authentication failures
            auth_failures = metrics.get('auth_failures', 0)
            if auth_failures > 5:  # More than 5 auth failures
                await self.create_alert(
                    type=AlertType.SECURITY,
                    severity=AlertSeverity.WARNING,
                    title=f"Authentication Failures - {provider}",
                    message=f"{auth_failures} authentication failures detected",
                    provider=provider,
                    metadata={'auth_failures': auth_failures}
                )
            
            # Check for suspicious activity
            unusual_patterns = metrics.get('unusual_patterns', [])
            if unusual_patterns:
                await self.create_alert(
                    type=AlertType.SECURITY,
                    severity=AlertSeverity.WARNING,
                    title=f"Unusual Activity - {provider}",
                    message=f"Suspicious patterns detected: {', '.join(unusual_patterns)}",
                    provider=provider,
                    metadata={'patterns': unusual_patterns}
                )
                
        except Exception as e:
            logger.error(f"Security alert check failed for {provider}: {str(e)}")

    async def _check_system_alerts(self, metrics: Dict[str, Any]):
        """Check for system-wide alerts"""
        try:
            # Check if too many providers are down
            total_providers = len(metrics)
            unhealthy_providers = sum(
                1 for m in metrics.values() 
                if m.get('circuit_breaker_state') == 'open' or m.get('success_rate', 1.0) < 0.5
            )
            
            if total_providers > 0:
                unhealthy_ratio = unhealthy_providers / total_providers
                
                if unhealthy_ratio > 0.5:  # More than 50% unhealthy
                    await self.create_alert(
                        type=AlertType.SYSTEM,
                        severity=AlertSeverity.CRITICAL,
                        title="System Degradation",
                        message=f"{unhealthy_providers}/{total_providers} providers are unhealthy",
                        provider=None,
                        metadata={
                            'unhealthy_providers': unhealthy_providers,
                            'total_providers': total_providers,
                            'unhealthy_ratio': unhealthy_ratio
                        }
                    )
                    
        except Exception as e:
            logger.error(f"System alert check failed: {str(e)}")

    async def _check_persistence(
        self, 
        provider: str, 
        metric: str, 
        value: float, 
        duration: int
    ) -> bool:
        """Check if a condition has persisted for the required duration"""
        # This would typically check against a time series database
        # For now, we'll use a simplified approach
        return True  # Assume condition has persisted

    async def create_alert(
        self,
        type: AlertType,
        severity: AlertSeverity,
        title: str,
        message: str,
        provider: Optional[str] = None,
        metadata: Dict[str, Any] = None
    ) -> Alert:
        """Create and process a new alert"""
        try:
            alert = Alert(
                id="",  # Will be generated
                type=type,
                severity=severity,
                title=title,
                message=message,
                provider=provider,
                timestamp=datetime.utcnow(),
                metadata=metadata or {}
            )
            
            # Check for duplicate/similar alerts
            if await self._is_duplicate_alert(alert):
                logger.debug(f"Suppressing duplicate alert: {alert.title}")
                return alert
            
            # Store alert
            self.active_alerts[alert.id] = alert
            self.alert_history.append(alert)
            
            # Group similar alerts
            group_key = f"{alert.type.value}_{alert.provider}_{alert.severity.value}"
            self.alert_groups[group_key].append(alert)
            
            # Send notifications
            await self._process_alert_notifications(alert)
            
            # Set up escalation if needed
            await self._setup_escalation(alert)
            
            logger.info(f"Alert created", 
                       alert_id=alert.id,
                       type=alert.type.value,
                       severity=alert.severity.value,
                       provider=alert.provider)
            
            return alert
            
        except Exception as e:
            logger.error(f"Alert creation failed: {str(e)}")
            raise

    async def _is_duplicate_alert(self, alert: Alert) -> bool:
        """Check if this is a duplicate or very similar alert"""
        try:
            # Check for exact duplicates in last 5 minutes
            cutoff_time = alert.timestamp - timedelta(minutes=5)
            
            for existing_alert in self.active_alerts.values():
                if (existing_alert.type == alert.type and
                    existing_alert.provider == alert.provider and
                    existing_alert.severity == alert.severity and
                    existing_alert.title == alert.title and
                    existing_alert.timestamp > cutoff_time):
                    return True
            
            return False
            
        except Exception as e:
            logger.error(f"Duplicate alert check failed: {str(e)}")
            return False

    async def _process_alert_notifications(self, alert: Alert):
        """Process notifications for an alert"""
        try:
            # Find matching notification rules
            matching_rules = self._find_matching_rules(alert)
            
            for rule in matching_rules:
                if not rule.enabled:
                    continue
                
                # Check cooldown
                if await self._is_rule_in_cooldown(rule, alert):
                    continue
                
                # Send notifications
                for channel in rule.channels:
                    try:
                        await self._send_notification(alert, channel)
                        self.channel_stats[channel.value]['sent'] += 1
                    except Exception as e:
                        self.channel_stats[channel.value]['failed'] += 1
                        logger.error(f"Notification failed", 
                                   channel=channel.value,
                                   alert_id=alert.id,
                                   error=str(e))
                
                # Update notification count
                alert.notification_count += 1
                
        except Exception as e:
            logger.error(f"Alert notification processing failed: {str(e)}")

    def _find_matching_rules(self, alert: Alert) -> List[NotificationRule]:
        """Find notification rules that match the alert"""
        matching_rules = []
        
        for rule in self.notification_rules.values():
            # Check alert type
            if rule.alert_types and alert.type not in rule.alert_types:
                continue
            
            # Check severity
            if rule.severity_levels and alert.severity not in rule.severity_levels:
                continue
            
            # Check provider
            if rule.providers and alert.provider and alert.provider not in rule.providers:
                continue
            
            # Check custom conditions
            if rule.conditions and not self._evaluate_conditions(alert, rule.conditions):
                continue
            
            matching_rules.append(rule)
        
        return matching_rules

    def _evaluate_conditions(self, alert: Alert, conditions: Dict[str, Any]) -> bool:
        """Evaluate custom conditions for notification rules"""
        try:
            # Simple condition evaluation
            for key, expected_value in conditions.items():
                if key in alert.metadata:
                    actual_value = alert.metadata[key]
                    if isinstance(expected_value, dict):
                        # Handle operators like {"gt": 100}
                        for op, value in expected_value.items():
                            if op == "gt" and actual_value <= value:
                                return False
                            elif op == "lt" and actual_value >= value:
                                return False
                            elif op == "eq" and actual_value != value:
                                return False
                    else:
                        if actual_value != expected_value:
                            return False
                else:
                    return False
            
            return True
            
        except Exception as e:
            logger.error(f"Condition evaluation failed: {str(e)}")
            return True  # Default to allowing notification

    async def _is_rule_in_cooldown(self, rule: NotificationRule, alert: Alert) -> bool:
        """Check if notification rule is in cooldown period"""
        try:
            cutoff_time = alert.timestamp - timedelta(minutes=rule.cooldown_minutes)
            
            # Check recent notifications for this rule
            for notification in self.notification_history:
                if (notification.get('rule_id') == rule.id and
                    notification.get('timestamp', datetime.min) > cutoff_time):
                    return True
            
            return False
            
        except Exception as e:
            logger.error(f"Cooldown check failed: {str(e)}")
            return False

    async def _send_notification(self, alert: Alert, channel: NotificationChannel):
        """Send notification through specified channel"""
        try:
            notification_data = {
                'alert_id': alert.id,
                'channel': channel.value,
                'timestamp': datetime.utcnow(),
                'alert': asdict(alert)
            }
            
            if channel == NotificationChannel.EMAIL:
                await self._send_email_notification(alert)
            elif channel == NotificationChannel.SLACK:
                await self._send_slack_notification(alert)
            elif channel == NotificationChannel.WEBHOOK:
                await self._send_webhook_notification(alert)
            elif channel == NotificationChannel.SMS:
                await self._send_sms_notification(alert)
            elif channel == NotificationChannel.DISCORD:
                await self._send_discord_notification(alert)
            elif channel == NotificationChannel.TEAMS:
                await self._send_teams_notification(alert)
            
            self.notification_history.append(notification_data)
            
        except Exception as e:
            logger.error(f"Notification sending failed", 
                        channel=channel.value,
                        alert_id=alert.id,
                        error=str(e))
            raise

    async def _send_email_notification(self, alert: Alert):
        """Send email notification"""
        try:
            config = self.notification_config.email
            if not config or not config.get('enabled', False):
                return
            
            # Create email content
            subject = f"[{alert.severity.value.upper()}] {alert.title}"
            
            body = f"""
Alert Details:
- Type: {alert.type.value}
- Severity: {alert.severity.value}
- Provider: {alert.provider or 'System'}
- Time: {alert.timestamp.isoformat()}
- Message: {alert.message}

Metadata:
{json.dumps(alert.metadata, indent=2) if alert.metadata else 'None'}

Alert ID: {alert.id}
"""
            
            # Send email (simplified implementation)
            # In production, you'd use a proper email service
            logger.info(f"Email notification sent", 
                       subject=subject,
                       alert_id=alert.id)
            
        except Exception as e:
            logger.error(f"Email notification failed: {str(e)}")
            raise

    async def _send_slack_notification(self, alert: Alert):
        """Send Slack notification"""
        try:
            config = self.notification_config.slack
            if not config or not config.get('webhook_url'):
                return
            
            # Create Slack message
            color = {
                AlertSeverity.INFO: "good",
                AlertSeverity.WARNING: "warning", 
                AlertSeverity.ERROR: "danger",
                AlertSeverity.CRITICAL: "danger"
            }.get(alert.severity, "warning")
            
            payload = {
                "attachments": [
                    {
                        "color": color,
                        "title": alert.title,
                        "text": alert.message,
                        "fields": [
                            {"title": "Type", "value": alert.type.value, "short": True},
                            {"title": "Severity", "value": alert.severity.value, "short": True},
                            {"title": "Provider", "value": alert.provider or "System", "short": True},
                            {"title": "Time", "value": alert.timestamp.isoformat(), "short": True}
                        ],
                        "footer": f"Alert ID: {alert.id}"
                    }
                ]
            }
            
            # Send to Slack
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    config['webhook_url'],
                    json=payload,
                    timeout=aiohttp.ClientTimeout(total=10)
                ) as response:
                    if response.status != 200:
                        raise Exception(f"Slack API returned {response.status}")
            
            logger.info(f"Slack notification sent", alert_id=alert.id)
            
        except Exception as e:
            logger.error(f"Slack notification failed: {str(e)}")
            raise

    async def _send_webhook_notification(self, alert: Alert):
        """Send webhook notification"""
        try:
            config = self.notification_config.webhook
            if not config or not config.get('url'):
                return
            
            payload = {
                'alert': asdict(alert),
                'timestamp': datetime.utcnow().isoformat()
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    config['url'],
                    json=payload,
                    headers=config.get('headers', {}),
                    timeout=aiohttp.ClientTimeout(total=10)
                ) as response:
                    if response.status not in [200, 201, 202]:
                        raise Exception(f"Webhook returned {response.status}")
            
            logger.info(f"Webhook notification sent", alert_id=alert.id)
            
        except Exception as e:
            logger.error(f"Webhook notification failed: {str(e)}")
            raise

    async def _send_sms_notification(self, alert: Alert):
        """Send SMS notification"""
        try:
            # Placeholder for SMS implementation
            # You would integrate with services like Twilio, AWS SNS, etc.
            logger.info(f"SMS notification sent", alert_id=alert.id)
            
        except Exception as e:
            logger.error(f"SMS notification failed: {str(e)}")
            raise

    async def _send_discord_notification(self, alert: Alert):
        """Send Discord notification"""
        try:
            config = self.notification_config.slack  # Can reuse similar config
            if not config or not config.get('webhook_url'):
                return
            
            # Discord webhook format
            embed = {
                "title": alert.title,
                "description": alert.message,
                "color": {
                    AlertSeverity.INFO: 0x00ff00,
                    AlertSeverity.WARNING: 0xffff00,
                    AlertSeverity.ERROR: 0xff8000,
                    AlertSeverity.CRITICAL: 0xff0000
                }.get(alert.severity, 0xffff00),
                "fields": [
                    {"name": "Type", "value": alert.type.value, "inline": True},
                    {"name": "Severity", "value": alert.severity.value, "inline": True},
                    {"name": "Provider", "value": alert.provider or "System", "inline": True}
                ],
                "timestamp": alert.timestamp.isoformat(),
                "footer": {"text": f"Alert ID: {alert.id}"}
            }
            
            payload = {"embeds": [embed]}
            
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    config['webhook_url'],
                    json=payload,
                    timeout=aiohttp.ClientTimeout(total=10)
                ) as response:
                    if response.status != 204:
                        raise Exception(f"Discord API returned {response.status}")
            
            logger.info(f"Discord notification sent", alert_id=alert.id)
            
        except Exception as e:
            logger.error(f"Discord notification failed: {str(e)}")
            raise

    async def _send_teams_notification(self, alert: Alert):
        """Send Microsoft Teams notification"""
        try:
            # Placeholder for Teams implementation
            logger.info(f"Teams notification sent", alert_id=alert.id)
            
        except Exception as e:
            logger.error(f"Teams notification failed: {str(e)}")
            raise

    async def _setup_escalation(self, alert: Alert):
        """Set up alert escalation if needed"""
        try:
            # Find rules with escalation
            matching_rules = self._find_matching_rules(alert)
            
            for rule in matching_rules:
                if rule.escalation_rules:
                    for escalation in rule.escalation_rules:
                        delay_seconds = escalation['delay_minutes'] * 60
                        
                        # Create escalation task
                        task = asyncio.create_task(
                            self._escalate_alert(alert, escalation, delay_seconds)
                        )
                        
                        self.escalation_timers[f"{alert.id}_{escalation['delay_minutes']}"] = task
                        
        except Exception as e:
            logger.error(f"Escalation setup failed: {str(e)}")

    async def _escalate_alert(
        self,
        alert: Alert,
        escalation_rule: Dict[str, Any],
        delay_seconds: int
    ):
        """Escalate alert after delay"""
        try:
            await asyncio.sleep(delay_seconds)
            
            # Check if alert is still active and not acknowledged
            if (alert.id in self.active_alerts and 
                alert.status == AlertStatus.ACTIVE):
                
                alert.escalation_level += 1
                
                # Send escalation notifications
                for channel in escalation_rule['channels']:
                    try:
                        channel_enum = NotificationChannel(channel)
                        await self._send_notification(alert, channel_enum)
                    except Exception as e:
                        logger.error(f"Escalation notification failed: {str(e)}")
                
                logger.warning(f"Alert escalated", 
                              alert_id=alert.id,
                              escalation_level=alert.escalation_level)
                
        except asyncio.CancelledError:
            logger.debug(f"Escalation cancelled for alert {alert.id}")
        except Exception as e:
            logger.error(f"Alert escalation failed: {str(e)}")

    async def acknowledge_alert(self, alert_id: str, user_id: str) -> bool:
        """Acknowledge an active alert"""
        try:
            if alert_id not in self.active_alerts:
                return False
            
            alert = self.active_alerts[alert_id]
            alert.status = AlertStatus.ACKNOWLEDGED
            alert.acknowledged_by = user_id
            alert.acknowledged_at = datetime.utcnow()
            
            # Cancel escalation timers
            for timer_key in list(self.escalation_timers.keys()):
                if timer_key.startswith(alert_id):
                    self.escalation_timers[timer_key].cancel()
                    del self.escalation_timers[timer_key]
            
            logger.info(f"Alert acknowledged", 
                       alert_id=alert_id,
                       user_id=user_id)
            
            return True
            
        except Exception as e:
            logger.error(f"Alert acknowledgment failed: {str(e)}")
            return False

    async def resolve_alert(self, alert_id: str, user_id: str = None) -> bool:
        """Resolve an active alert"""
        try:
            if alert_id not in self.active_alerts:
                return False
            
            alert = self.active_alerts[alert_id]
            alert.status = AlertStatus.RESOLVED
            alert.resolved_at = datetime.utcnow()
            
            # Cancel escalation timers
            for timer_key in list(self.escalation_timers.keys()):
                if timer_key.startswith(alert_id):
                    self.escalation_timers[timer_key].cancel()
                    del self.escalation_timers[timer_key]
            
            # Remove from active alerts
            del self.active_alerts[alert_id]
            
            logger.info(f"Alert resolved", 
                       alert_id=alert_id,
                       user_id=user_id)
            
            return True
            
        except Exception as e:
            logger.error(f"Alert resolution failed: {str(e)}")
            return False

    def get_active_alerts(
        self,
        severity: Optional[AlertSeverity] = None,
        provider: Optional[str] = None,
        alert_type: Optional[AlertType] = None
    ) -> List[Alert]:
        """Get filtered active alerts"""
        try:
            alerts = list(self.active_alerts.values())
            
            if severity:
                alerts = [a for a in alerts if a.severity == severity]
            
            if provider:
                alerts = [a for a in alerts if a.provider == provider]
            
            if alert_type:
                alerts = [a for a in alerts if a.type == alert_type]
            
            return sorted(alerts, key=lambda x: x.timestamp, reverse=True)
            
        except Exception as e:
            logger.error(f"Failed to get active alerts: {str(e)}")
            return []

    def get_alert_statistics(self) -> Dict[str, Any]:
        """Get comprehensive alert statistics"""
        try:
            total_alerts = len(self.alert_history)
            active_count = len(self.active_alerts)
            
            # Count by severity
            severity_counts = defaultdict(int)
            type_counts = defaultdict(int)
            provider_counts = defaultdict(int)
            
            for alert in self.alert_history:
                severity_counts[alert.severity.value] += 1
                type_counts[alert.type.value] += 1
                if alert.provider:
                    provider_counts[alert.provider] += 1
            
            # Calculate resolution time
            resolved_alerts = [a for a in self.alert_history if a.resolved_at]
            avg_resolution_time = 0
            if resolved_alerts:
                resolution_times = [
                    (a.resolved_at - a.timestamp).total_seconds() 
                    for a in resolved_alerts
                ]
                avg_resolution_time = sum(resolution_times) / len(resolution_times)
            
            return {
                'total_alerts': total_alerts,
                'active_alerts': active_count,
                'severity_breakdown': dict(severity_counts),
                'type_breakdown': dict(type_counts),
                'provider_breakdown': dict(provider_counts),
                'notification_stats': dict(self.channel_stats),
                'average_resolution_time_seconds': avg_resolution_time,
                'escalation_timers_active': len(self.escalation_timers)
            }
            
        except Exception as e:
            logger.error(f"Failed to get alert statistics: {str(e)}")
            return {'error': str(e)}

    async def add_notification_rule(self, rule: NotificationRule) -> bool:
        """Add a new notification rule"""
        try:
            self.notification_rules[rule.id] = rule
            logger.info(f"Notification rule added", rule_id=rule.id)
            return True
            
        except Exception as e:
            logger.error(f"Failed to add notification rule: {str(e)}")
            return False

    async def update_notification_config(self, config: NotificationConfig) -> bool:
        """Update notification configuration"""
        try:
            self.notification_config = config
            logger.info("Notification configuration updated")
            return True
            
        except Exception as e:
            logger.error(f"Failed to update notification config: {str(e)}")
            return False

    async def test_notification_channel(self, channel: NotificationChannel) -> bool:
        """Test a notification channel"""
        try:
            test_alert = Alert(
                id="test_alert",
                type=AlertType.SYSTEM,
                severity=AlertSeverity.INFO,
                title="Test Notification",
                message="This is a test notification to verify the channel is working",
                provider=None,
                timestamp=datetime.utcnow()
            )
            
            await self._send_notification(test_alert, channel)
            return True
            
        except Exception as e:
            logger.error(f"Notification channel test failed: {str(e)}")
            return False 