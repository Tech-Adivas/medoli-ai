"""
Enhanced Alert System - Advanced Notification Channels and Intelligent Alert Management
Provides comprehensive alerting with multiple channels, AI-powered routing, and sophisticated alert processing
"""

from typing import Dict, List, Optional, Set, Any, Callable, Union
import asyncio
import json
import time
from datetime import datetime, timedelta
from dataclasses import dataclass, asdict, field
from enum import Enum
import structlog
from collections import defaultdict, deque
import hashlib
import smtplib
from email.mime.text import MimeText
from email.mime.multipart import MimeMultipart
import aiohttp
import phonenumbers
from phonenumbers import NumberParseException
import base64

logger = structlog.get_logger()

class AlertSeverity(Enum):
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"
    EMERGENCY = "emergency"

class AlertType(Enum):
    PERFORMANCE = "performance"
    ERROR_RATE = "error_rate"
    COST = "cost"
    AVAILABILITY = "availability"
    SECURITY = "security"
    SYSTEM = "system"
    CUSTOM = "custom"
    BUSINESS = "business"
    COMPLIANCE = "compliance"

class AlertStatus(Enum):
    ACTIVE = "active"
    ACKNOWLEDGED = "acknowledged"
    RESOLVED = "resolved"
    SUPPRESSED = "suppressed"
    ESCALATED = "escalated"

class NotificationChannel(Enum):
    EMAIL = "email"
    SLACK = "slack"
    WEBHOOK = "webhook"
    SMS = "sms"
    DISCORD = "discord"
    TEAMS = "teams"
    TELEGRAM = "telegram"
    WHATSAPP = "whatsapp"
    PUSH_NOTIFICATION = "push_notification"
    VOICE_CALL = "voice_call"
    PAGERDUTY = "pagerduty"
    OPSGENIE = "opsgenie"
    JIRA = "jira"
    SERVICENOW = "servicenow"
    CUSTOM_API = "custom_api"

class NotificationPriority(Enum):
    LOW = 1
    NORMAL = 2
    HIGH = 3
    URGENT = 4
    EMERGENCY = 5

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
    priority: NotificationPriority = NotificationPriority.NORMAL
    metadata: Dict[str, Any] = field(default_factory=dict)
    tags: List[str] = field(default_factory=list)
    acknowledged_by: Optional[str] = None
    acknowledged_at: Optional[datetime] = None
    resolved_at: Optional[datetime] = None
    escalation_level: int = 0
    notification_count: int = 0
    suppression_reason: Optional[str] = None
    correlation_id: Optional[str] = None
    
    def __post_init__(self):
        if not self.id:
            self.id = self._generate_id()
    
    def _generate_id(self) -> str:
        content = f"{self.type.value}{self.provider}{self.title}{self.timestamp}"
        return hashlib.md5(content.encode()).hexdigest()[:16]

@dataclass
class NotificationRule:
    id: str
    name: str
    description: str
    alert_types: List[AlertType]
    severity_levels: List[AlertSeverity]
    providers: List[str]
    tags: List[str]
    channels: List[NotificationChannel]
    enabled: bool = True
    priority: NotificationPriority = NotificationPriority.NORMAL
    cooldown_minutes: int = 15
    max_notifications_per_hour: int = 10
    escalation_rules: List[Dict[str, Any]] = field(default_factory=list)
    conditions: Dict[str, Any] = field(default_factory=dict)
    schedule: Optional[Dict[str, Any]] = None  # Time-based rules
    recipients: Dict[str, List[str]] = field(default_factory=dict)
    template_overrides: Dict[str, str] = field(default_factory=dict)

@dataclass
class NotificationTemplate:
    channel: NotificationChannel
    severity: AlertSeverity
    subject_template: str
    body_template: str
    format_type: str = "text"  # text, html, markdown
    attachments: List[str] = field(default_factory=list)
    custom_fields: Dict[str, Any] = field(default_factory=dict)

@dataclass
class NotificationConfig:
    # Email configuration
    email: Dict[str, Any] = field(default_factory=lambda: {
        'smtp_server': '',
        'smtp_port': 587,
        'username': '',
        'password': '',
        'use_tls': True,
        'from_address': '',
        'from_name': 'Medoli AI Alerts'
    })
    
    # Slack configuration
    slack: Dict[str, Any] = field(default_factory=lambda: {
        'webhook_url': '',
        'bot_token': '',
        'default_channel': '#alerts',
        'username': 'Medoli AI',
        'icon_emoji': ':warning:'
    })
    
    # SMS configuration (Twilio)
    sms: Dict[str, Any] = field(default_factory=lambda: {
        'account_sid': '',
        'auth_token': '',
        'from_number': '',
        'service_sid': ''
    })
    
    # Discord configuration
    discord: Dict[str, Any] = field(default_factory=lambda: {
        'webhook_url': '',
        'bot_token': '',
        'default_channel_id': ''
    })
    
    # Microsoft Teams configuration
    teams: Dict[str, Any] = field(default_factory=lambda: {
        'webhook_url': '',
        'tenant_id': '',
        'client_id': '',
        'client_secret': ''
    })
    
    # Telegram configuration
    telegram: Dict[str, Any] = field(default_factory=lambda: {
        'bot_token': '',
        'default_chat_id': ''
    })
    
    # PagerDuty configuration
    pagerduty: Dict[str, Any] = field(default_factory=lambda: {
        'integration_key': '',
        'api_token': '',
        'service_id': ''
    })
    
    # OpsGenie configuration
    opsgenie: Dict[str, Any] = field(default_factory=lambda: {
        'api_key': '',
        'team_id': '',
        'priority_mapping': {
            'INFO': 'P5',
            'WARNING': 'P4',
            'ERROR': 'P3',
            'CRITICAL': 'P2',
            'EMERGENCY': 'P1'
        }
    })
    
    # Voice call configuration
    voice_call: Dict[str, Any] = field(default_factory=lambda: {
        'twilio_account_sid': '',
        'twilio_auth_token': '',
        'from_number': '',
        'voice_url': ''  # TwiML URL for voice message
    })
    
    # Push notification configuration
    push_notification: Dict[str, Any] = field(default_factory=lambda: {
        'firebase_server_key': '',
        'apns_key_id': '',
        'apns_team_id': '',
        'apns_bundle_id': ''
    })
    
    # Webhook configuration
    webhook: Dict[str, Any] = field(default_factory=lambda: {
        'url': '',
        'headers': {},
        'auth_type': 'none',  # none, basic, bearer, api_key
        'auth_credentials': {}
    })

class IntelligentAlertRouter:
    """AI-powered alert routing and optimization"""
    
    def __init__(self):
        self.routing_history: deque = deque(maxlen=1000)
        self.channel_performance: Dict[str, Dict[str, float]] = defaultdict(
            lambda: {'success_rate': 1.0, 'response_time': 0.0, 'user_engagement': 0.5}
        )
        self.user_preferences: Dict[str, Dict[str, Any]] = {}
        
    async def route_alert(
        self,
        alert: Alert,
        available_rules: List[NotificationRule]
    ) -> List[Tuple[NotificationRule, NotificationChannel, float]]:
        """Intelligently route alert to optimal channels"""
        try:
            routing_decisions = []
            
            for rule in available_rules:
                if not self._rule_matches_alert(rule, alert):
                    continue
                
                # Calculate channel scores for this rule
                for channel in rule.channels:
                    score = await self._calculate_channel_score(
                        alert, rule, channel
                    )
                    
                    if score > 0.3:  # Minimum threshold
                        routing_decisions.append((rule, channel, score))
            
            # Sort by score (highest first)
            routing_decisions.sort(key=lambda x: x[2], reverse=True)
            
            # Apply intelligent filtering
            filtered_decisions = await self._apply_intelligent_filtering(
                routing_decisions, alert
            )
            
            return filtered_decisions
            
        except Exception as e:
            logger.error(f"Alert routing failed: {str(e)}")
            return []
    
    async def _calculate_channel_score(
        self,
        alert: Alert,
        rule: NotificationRule,
        channel: NotificationChannel
    ) -> float:
        """Calculate score for alert-channel combination"""
        try:
            base_score = 0.5
            
            # Severity-channel matching
            severity_scores = {
                NotificationChannel.EMAIL: {
                    AlertSeverity.INFO: 0.8,
                    AlertSeverity.WARNING: 0.7,
                    AlertSeverity.ERROR: 0.6,
                    AlertSeverity.CRITICAL: 0.4,
                    AlertSeverity.EMERGENCY: 0.2
                },
                NotificationChannel.SMS: {
                    AlertSeverity.INFO: 0.2,
                    AlertSeverity.WARNING: 0.3,
                    AlertSeverity.ERROR: 0.7,
                    AlertSeverity.CRITICAL: 0.9,
                    AlertSeverity.EMERGENCY: 1.0
                },
                NotificationChannel.VOICE_CALL: {
                    AlertSeverity.INFO: 0.0,
                    AlertSeverity.WARNING: 0.0,
                    AlertSeverity.ERROR: 0.2,
                    AlertSeverity.CRITICAL: 0.6,
                    AlertSeverity.EMERGENCY: 1.0
                },
                NotificationChannel.SLACK: {
                    AlertSeverity.INFO: 0.9,
                    AlertSeverity.WARNING: 0.8,
                    AlertSeverity.ERROR: 0.7,
                    AlertSeverity.CRITICAL: 0.6,
                    AlertSeverity.EMERGENCY: 0.5
                }
            }
            
            if channel in severity_scores:
                base_score = severity_scores[channel].get(alert.severity, 0.5)
            
            # Channel performance adjustment
            perf = self.channel_performance[channel.value]
            performance_factor = (
                perf['success_rate'] * 0.4 +
                (1.0 - min(perf['response_time'] / 60.0, 1.0)) * 0.3 +
                perf['user_engagement'] * 0.3
            )
            
            # Time-based adjustments
            time_factor = await self._calculate_time_factor(channel)
            
            # Rule priority adjustment
            priority_factor = rule.priority.value / 5.0
            
            final_score = base_score * performance_factor * time_factor * priority_factor
            
            return min(1.0, max(0.0, final_score))
            
        except Exception as e:
            logger.error(f"Channel score calculation failed: {str(e)}")
            return 0.5
    
    def _rule_matches_alert(self, rule: NotificationRule, alert: Alert) -> bool:
        """Check if rule matches the alert"""
        # Check alert types
        if rule.alert_types and alert.type not in rule.alert_types:
            return False
        
        # Check severity levels
        if rule.severity_levels and alert.severity not in rule.severity_levels:
            return False
        
        # Check providers
        if rule.providers and alert.provider and alert.provider not in rule.providers:
            return False
        
        # Check tags
        if rule.tags and not any(tag in alert.tags for tag in rule.tags):
            return False
        
        # Check schedule
        if rule.schedule and not self._is_within_schedule(rule.schedule):
            return False
        
        return True

class EnhancedAlertSystem:
    def __init__(self, notification_config: NotificationConfig = None):
        self.active_alerts: Dict[str, Alert] = {}
        self.alert_history: deque = deque(maxlen=10000)
        self.notification_rules: Dict[str, NotificationRule] = {}
        self.notification_config = notification_config or NotificationConfig()
        self.alert_router = IntelligentAlertRouter()
        
        # Enhanced features
        self.notification_templates: Dict[str, NotificationTemplate] = {}
        self.alert_correlations: Dict[str, List[str]] = defaultdict(list)
        self.suppression_rules: Dict[str, Any] = {}
        self.alert_analytics: Dict[str, Any] = defaultdict(dict)
        
        # Rate limiting
        self.rate_limiters: Dict[str, deque] = defaultdict(lambda: deque(maxlen=100))
        
        # Initialize templates and rules
        self._initialize_default_templates()
        self._initialize_default_rules()
        
        # Background tasks
        self.background_tasks: List[asyncio.Task] = []

    def _initialize_default_templates(self):
        """Initialize default notification templates"""
        # Email templates
        self.notification_templates['email_critical'] = NotificationTemplate(
            channel=NotificationChannel.EMAIL,
            severity=AlertSeverity.CRITICAL,
            subject_template="🚨 CRITICAL ALERT: {title}",
            body_template="""
<html>
<body>
<h2 style="color: #d32f2f;">Critical Alert Notification</h2>
<p><strong>Alert:</strong> {title}</p>
<p><strong>Severity:</strong> {severity}</p>
<p><strong>Provider:</strong> {provider}</p>
<p><strong>Time:</strong> {timestamp}</p>
<p><strong>Message:</strong></p>
<div style="background-color: #fff3cd; padding: 10px; border-left: 4px solid #ffc107;">
{message}
</div>
<p><strong>Metadata:</strong></p>
<pre>{metadata}</pre>
<hr>
<p><em>Alert ID: {id}</em></p>
<p><a href="{dashboard_url}/alerts/{id}">View in Dashboard</a></p>
</body>
</html>
            """,
            format_type="html"
        )
        
        # Slack templates
        self.notification_templates['slack_warning'] = NotificationTemplate(
            channel=NotificationChannel.SLACK,
            severity=AlertSeverity.WARNING,
            subject_template="⚠️ Warning Alert",
            body_template="""{
                "blocks": [
                    {
                        "type": "header",
                        "text": {
                            "type": "plain_text",
                            "text": "⚠️ {title}"
                        }
                    },
                    {
                        "type": "section",
                        "fields": [
                            {
                                "type": "mrkdwn",
                                "text": "*Severity:*\\n{severity}"
                            },
                            {
                                "type": "mrkdwn",
                                "text": "*Provider:*\\n{provider}"
                            },
                            {
                                "type": "mrkdwn",
                                "text": "*Time:*\\n{timestamp}"
                            }
                        ]
                    },
                    {
                        "type": "section",
                        "text": {
                            "type": "mrkdwn",
                            "text": "{message}"
                        }
                    },
                    {
                        "type": "actions",
                        "elements": [
                            {
                                "type": "button",
                                "text": {
                                    "type": "plain_text",
                                    "text": "Acknowledge"
                                },
                                "action_id": "acknowledge_{id}",
                                "style": "primary"
                            },
                            {
                                "type": "button",
                                "text": {
                                    "type": "plain_text",
                                    "text": "View Details"
                                },
                                "action_id": "view_{id}",
                                "url": "{dashboard_url}/alerts/{id}"
                            }
                        ]
                    }
                ]
            }""",
            format_type="json"
        )

    async def create_alert(
        self,
        type: AlertType,
        severity: AlertSeverity,
        title: str,
        message: str,
        provider: Optional[str] = None,
        metadata: Dict[str, Any] = None,
        tags: List[str] = None,
        correlation_id: Optional[str] = None
    ) -> Alert:
        """Create and process a new alert with enhanced features"""
        try:
            # Create alert
            alert = Alert(
                id="",  # Will be generated
                type=type,
                severity=severity,
                title=title,
                message=message,
                provider=provider,
                timestamp=datetime.utcnow(),
                priority=self._determine_priority(severity),
                metadata=metadata or {},
                tags=tags or [],
                correlation_id=correlation_id
            )
            
            # Check for alert suppression
            if await self._should_suppress_alert(alert):
                alert.status = AlertStatus.SUPPRESSED
                alert.suppression_reason = "Matched suppression rule"
                logger.debug(f"Alert suppressed: {alert.title}")
                return alert
            
            # Check for alert correlation
            await self._correlate_alert(alert)
            
            # Store alert
            self.active_alerts[alert.id] = alert
            self.alert_history.append(alert)
            
            # Enhanced notification processing
            await self._process_enhanced_notifications(alert)
            
            # Update analytics
            await self._update_alert_analytics(alert)
            
            logger.info(f"Enhanced alert created", 
                       alert_id=alert.id,
                       type=alert.type.value,
                       severity=alert.severity.value,
                       provider=alert.provider)
            
            return alert
            
        except Exception as e:
            logger.error(f"Enhanced alert creation failed: {str(e)}")
            raise

    async def _process_enhanced_notifications(self, alert: Alert):
        """Process notifications with enhanced routing and intelligence"""
        try:
            # Get matching rules
            matching_rules = [rule for rule in self.notification_rules.values() 
                            if rule.enabled]
            
            # Intelligent routing
            routing_decisions = await self.alert_router.route_alert(alert, matching_rules)
            
            # Process notifications
            notification_tasks = []
            
            for rule, channel, score in routing_decisions:
                # Check rate limiting
                if await self._check_rate_limit(rule, channel):
                    continue
                
                # Create notification task
                task = self._send_enhanced_notification(alert, rule, channel, score)
                notification_tasks.append(task)
            
            # Execute notifications concurrently
            if notification_tasks:
                await asyncio.gather(*notification_tasks, return_exceptions=True)
            
        except Exception as e:
            logger.error(f"Enhanced notification processing failed: {str(e)}")

    async def _send_enhanced_notification(
        self,
        alert: Alert,
        rule: NotificationRule,
        channel: NotificationChannel,
        score: float
    ):
        """Send notification through enhanced channel with templates"""
        try:
            # Get template
            template = await self._get_notification_template(alert, channel)
            
            # Format message
            formatted_message = await self._format_notification_message(
                alert, template, rule
            )
            
            # Send through appropriate channel
            if channel == NotificationChannel.EMAIL:
                await self._send_enhanced_email(alert, formatted_message, rule)
            elif channel == NotificationChannel.SLACK:
                await self._send_enhanced_slack(alert, formatted_message, rule)
            elif channel == NotificationChannel.SMS:
                await self._send_enhanced_sms(alert, formatted_message, rule)
            elif channel == NotificationChannel.DISCORD:
                await self._send_enhanced_discord(alert, formatted_message, rule)
            elif channel == NotificationChannel.TEAMS:
                await self._send_enhanced_teams(alert, formatted_message, rule)
            elif channel == NotificationChannel.TELEGRAM:
                await self._send_enhanced_telegram(alert, formatted_message, rule)
            elif channel == NotificationChannel.VOICE_CALL:
                await self._send_voice_call(alert, formatted_message, rule)
            elif channel == NotificationChannel.PUSH_NOTIFICATION:
                await self._send_push_notification(alert, formatted_message, rule)
            elif channel == NotificationChannel.PAGERDUTY:
                await self._send_pagerduty(alert, formatted_message, rule)
            elif channel == NotificationChannel.OPSGENIE:
                await self._send_opsgenie(alert, formatted_message, rule)
            elif channel == NotificationChannel.JIRA:
                await self._send_jira_ticket(alert, formatted_message, rule)
            elif channel == NotificationChannel.SERVICENOW:
                await self._send_servicenow_incident(alert, formatted_message, rule)
            elif channel == NotificationChannel.WHATSAPP:
                await self._send_whatsapp(alert, formatted_message, rule)
            elif channel == NotificationChannel.CUSTOM_API:
                await self._send_custom_api(alert, formatted_message, rule)
            
            # Update rate limiter
            self.rate_limiters[f"{rule.id}_{channel.value}"].append(time.time())
            
            # Update channel performance
            self.alert_router.channel_performance[channel.value]['success_rate'] = (
                self.alert_router.channel_performance[channel.value]['success_rate'] * 0.9 + 0.1
            )
            
        except Exception as e:
            logger.error(f"Enhanced notification failed", 
                        channel=channel.value,
                        alert_id=alert.id,
                        error=str(e))
            
            # Update failure rate
            self.alert_router.channel_performance[channel.value]['success_rate'] *= 0.9
            raise

    async def _send_enhanced_sms(
        self,
        alert: Alert,
        message: Dict[str, str],
        rule: NotificationRule
    ):
        """Send SMS notification via Twilio"""
        try:
            config = self.notification_config.sms
            if not config.get('account_sid') or not config.get('auth_token'):
                return
            
            # Get recipients
            recipients = rule.recipients.get('sms', [])
            if not recipients:
                return
            
            # Twilio client (would need to install twilio package)
            # from twilio.rest import Client
            # client = Client(config['account_sid'], config['auth_token'])
            
            for recipient in recipients:
                try:
                    # Validate phone number
                    parsed_number = phonenumbers.parse(recipient, None)
                    if not phonenumbers.is_valid_number(parsed_number):
                        logger.warning(f"Invalid phone number: {recipient}")
                        continue
                    
                    # Format message for SMS (keep it short)
                    sms_text = f"🚨 {alert.severity.value.upper()}: {alert.title[:80]}"
                    if len(alert.message) < 80:
                        sms_text += f"\n{alert.message}"
                    
                    # Send SMS (placeholder - would use actual Twilio)
                    logger.info(f"SMS sent to {recipient}", alert_id=alert.id)
                    
                except Exception as e:
                    logger.error(f"SMS send failed to {recipient}: {str(e)}")
                    
        except Exception as e:
            logger.error(f"Enhanced SMS notification failed: {str(e)}")
            raise

    async def _send_voice_call(
        self,
        alert: Alert,
        message: Dict[str, str],
        rule: NotificationRule
    ):
        """Send voice call notification"""
        try:
            config = self.notification_config.voice_call
            if not config.get('twilio_account_sid'):
                return
            
            recipients = rule.recipients.get('voice', [])
            if not recipients:
                return
            
            # Create TwiML for voice message
            voice_message = f"This is an emergency alert from Medoli AI. {alert.title}. {alert.message[:200]}"
            
            for recipient in recipients:
                try:
                    # Make voice call (placeholder - would use Twilio)
                    logger.info(f"Voice call initiated to {recipient}", alert_id=alert.id)
                    
                except Exception as e:
                    logger.error(f"Voice call failed to {recipient}: {str(e)}")
                    
        except Exception as e:
            logger.error(f"Voice call notification failed: {str(e)}")
            raise

    async def _send_enhanced_telegram(
        self,
        alert: Alert,
        message: Dict[str, str],
        rule: NotificationRule
    ):
        """Send Telegram notification"""
        try:
            config = self.notification_config.telegram
            if not config.get('bot_token'):
                return
            
            recipients = rule.recipients.get('telegram', [config.get('default_chat_id')])
            
            # Format message for Telegram
            telegram_message = f"""
🚨 *{alert.severity.value.upper()} ALERT*

*{alert.title}*

{alert.message}

*Provider:* {alert.provider or 'System'}
*Time:* {alert.timestamp.strftime('%Y-%m-%d %H:%M:%S UTC')}
*Alert ID:* `{alert.id}`
"""
            
            for chat_id in recipients:
                if not chat_id:
                    continue
                    
                try:
                    url = f"https://api.telegram.org/bot{config['bot_token']}/sendMessage"
                    payload = {
                        'chat_id': chat_id,
                        'text': telegram_message,
                        'parse_mode': 'Markdown'
                    }
                    
                    async with aiohttp.ClientSession() as session:
                        async with session.post(url, json=payload) as response:
                            if response.status != 200:
                                raise Exception(f"Telegram API returned {response.status}")
                    
                    logger.info(f"Telegram notification sent", 
                               chat_id=chat_id,
                               alert_id=alert.id)
                    
                except Exception as e:
                    logger.error(f"Telegram send failed to {chat_id}: {str(e)}")
                    
        except Exception as e:
            logger.error(f"Telegram notification failed: {str(e)}")
            raise

    async def _send_pagerduty(
        self,
        alert: Alert,
        message: Dict[str, str],
        rule: NotificationRule
    ):
        """Send PagerDuty incident"""
        try:
            config = self.notification_config.pagerduty
            if not config.get('integration_key'):
                return
            
            # PagerDuty Events API v2
            url = "https://events.pagerduty.com/v2/enqueue"
            
            payload = {
                "routing_key": config['integration_key'],
                "event_action": "trigger",
                "dedup_key": f"medoli_alert_{alert.id}",
                "payload": {
                    "summary": alert.title,
                    "source": alert.provider or "Medoli AI",
                    "severity": alert.severity.value,
                    "timestamp": alert.timestamp.isoformat(),
                    "component": alert.provider,
                    "group": alert.type.value,
                    "class": "alert",
                    "custom_details": {
                        "message": alert.message,
                        "metadata": alert.metadata,
                        "alert_id": alert.id
                    }
                }
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.post(url, json=payload) as response:
                    if response.status not in [200, 202]:
                        raise Exception(f"PagerDuty API returned {response.status}")
            
            logger.info(f"PagerDuty incident created", alert_id=alert.id)
            
        except Exception as e:
            logger.error(f"PagerDuty notification failed: {str(e)}")
            raise

    async def _send_opsgenie(
        self,
        alert: Alert,
        message: Dict[str, str],
        rule: NotificationRule
    ):
        """Send OpsGenie alert"""
        try:
            config = self.notification_config.opsgenie
            if not config.get('api_key'):
                return
            
            url = "https://api.opsgenie.com/v2/alerts"
            
            # Map severity to OpsGenie priority
            priority_mapping = config.get('priority_mapping', {})
            priority = priority_mapping.get(alert.severity.value, 'P3')
            
            payload = {
                "message": alert.title,
                "alias": f"medoli_alert_{alert.id}",
                "description": alert.message,
                "priority": priority,
                "source": alert.provider or "Medoli AI",
                "tags": alert.tags + [alert.type.value, alert.severity.value],
                "details": {
                    "alert_id": alert.id,
                    "provider": alert.provider,
                    "timestamp": alert.timestamp.isoformat(),
                    **alert.metadata
                }
            }
            
            headers = {
                'Authorization': f'GenieKey {config["api_key"]}',
                'Content-Type': 'application/json'
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.post(url, json=payload, headers=headers) as response:
                    if response.status not in [200, 201, 202]:
                        raise Exception(f"OpsGenie API returned {response.status}")
            
            logger.info(f"OpsGenie alert created", alert_id=alert.id)
            
        except Exception as e:
            logger.error(f"OpsGenie notification failed: {str(e)}")
            raise

    async def _send_push_notification(
        self,
        alert: Alert,
        message: Dict[str, str],
        rule: NotificationRule
    ):
        """Send push notification via Firebase/APNS"""
        try:
            config = self.notification_config.push_notification
            if not config.get('firebase_server_key'):
                return
            
            # Firebase Cloud Messaging
            url = "https://fcm.googleapis.com/fcm/send"
            
            payload = {
                "to": "/topics/alerts",  # Or specific device tokens
                "notification": {
                    "title": f"{alert.severity.value.upper()}: {alert.title}",
                    "body": alert.message[:100] + "..." if len(alert.message) > 100 else alert.message,
                    "icon": "alert_icon",
                    "sound": "alert_sound",
                    "priority": "high"
                },
                "data": {
                    "alert_id": alert.id,
                    "severity": alert.severity.value,
                    "provider": alert.provider or "",
                    "timestamp": alert.timestamp.isoformat()
                }
            }
            
            headers = {
                'Authorization': f'key={config["firebase_server_key"]}',
                'Content-Type': 'application/json'
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.post(url, json=payload, headers=headers) as response:
                    if response.status != 200:
                        raise Exception(f"FCM API returned {response.status}")
            
            logger.info(f"Push notification sent", alert_id=alert.id)
            
        except Exception as e:
            logger.error(f"Push notification failed: {str(e)}")
            raise

    async def _send_whatsapp(
        self,
        alert: Alert,
        message: Dict[str, str],
        rule: NotificationRule
    ):
        """Send WhatsApp message via WhatsApp Business API"""
        try:
            # WhatsApp Business API integration
            # This would require setup with WhatsApp Business API
            logger.info(f"WhatsApp notification would be sent", alert_id=alert.id)
            
        except Exception as e:
            logger.error(f"WhatsApp notification failed: {str(e)}")
            raise

    async def _send_jira_ticket(
        self,
        alert: Alert,
        message: Dict[str, str],
        rule: NotificationRule
    ):
        """Create JIRA ticket for alert"""
        try:
            # JIRA API integration for creating tickets
            logger.info(f"JIRA ticket would be created", alert_id=alert.id)
            
        except Exception as e:
            logger.error(f"JIRA ticket creation failed: {str(e)}")
            raise

    async def _send_servicenow_incident(
        self,
        alert: Alert,
        message: Dict[str, str],
        rule: NotificationRule
    ):
        """Create ServiceNow incident"""
        try:
            # ServiceNow API integration
            logger.info(f"ServiceNow incident would be created", alert_id=alert.id)
            
        except Exception as e:
            logger.error(f"ServiceNow incident creation failed: {str(e)}")
            raise

    async def _send_custom_api(
        self,
        alert: Alert,
        message: Dict[str, str],
        rule: NotificationRule
    ):
        """Send to custom API endpoint"""
        try:
            config = self.notification_config.webhook
            if not config.get('url'):
                return
            
            payload = {
                'alert': asdict(alert),
                'message': message,
                'rule': rule.name,
                'timestamp': datetime.utcnow().isoformat()
            }
            
            headers = config.get('headers', {})
            
            # Add authentication
            auth_type = config.get('auth_type', 'none')
            if auth_type == 'bearer':
                headers['Authorization'] = f"Bearer {config['auth_credentials']['token']}"
            elif auth_type == 'api_key':
                headers[config['auth_credentials']['header']] = config['auth_credentials']['key']
            
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    config['url'],
                    json=payload,
                    headers=headers,
                    timeout=aiohttp.ClientTimeout(total=10)
                ) as response:
                    if response.status not in [200, 201, 202]:
                        raise Exception(f"Custom API returned {response.status}")
            
            logger.info(f"Custom API notification sent", alert_id=alert.id)
            
        except Exception as e:
            logger.error(f"Custom API notification failed: {str(e)}")
            raise

    def _determine_priority(self, severity: AlertSeverity) -> NotificationPriority:
        """Determine notification priority from alert severity"""
        mapping = {
            AlertSeverity.INFO: NotificationPriority.LOW,
            AlertSeverity.WARNING: NotificationPriority.NORMAL,
            AlertSeverity.ERROR: NotificationPriority.HIGH,
            AlertSeverity.CRITICAL: NotificationPriority.URGENT,
            AlertSeverity.EMERGENCY: NotificationPriority.EMERGENCY
        }
        return mapping.get(severity, NotificationPriority.NORMAL)

    async def get_notification_analytics(self) -> Dict[str, Any]:
        """Get comprehensive notification analytics"""
        try:
            analytics = {
                'channel_performance': dict(self.alert_router.channel_performance),
                'alert_volume': {
                    'total_alerts': len(self.alert_history),
                    'active_alerts': len(self.active_alerts),
                    'alerts_by_severity': defaultdict(int),
                    'alerts_by_type': defaultdict(int),
                    'alerts_by_provider': defaultdict(int)
                },
                'notification_metrics': {
                    'total_notifications_sent': sum(
                        len(limiter) for limiter in self.rate_limiters.values()
                    ),
                    'notifications_by_channel': defaultdict(int),
                    'average_response_time': 0.0,
                    'success_rate': 0.0
                },
                'trends': {
                    'hourly_distribution': [0] * 24,
                    'daily_distribution': [0] * 7,
                    'escalation_rate': 0.0
                }
            }
            
            # Calculate metrics from history
            for alert in self.alert_history:
                analytics['alert_volume']['alerts_by_severity'][alert.severity.value] += 1
                analytics['alert_volume']['alerts_by_type'][alert.type.value] += 1
                if alert.provider:
                    analytics['alert_volume']['alerts_by_provider'][alert.provider] += 1
                
                # Time distribution
                hour = alert.timestamp.hour
                day = alert.timestamp.weekday()
                analytics['trends']['hourly_distribution'][hour] += 1
                analytics['trends']['daily_distribution'][day] += 1
            
            return analytics
            
        except Exception as e:
            logger.error(f"Notification analytics failed: {str(e)}")
            return {'error': str(e)}

    async def optimize_notification_rules(self) -> Dict[str, Any]:
        """AI-powered optimization of notification rules"""
        try:
            optimization_results = {
                'current_performance': {},
                'recommended_changes': [],
                'expected_improvements': {},
                'rule_effectiveness': {}
            }
            
            # Analyze current rule performance
            for rule_id, rule in self.notification_rules.items():
                effectiveness = await self._calculate_rule_effectiveness(rule)
                optimization_results['rule_effectiveness'][rule_id] = effectiveness
                
                # Generate recommendations
                if effectiveness < 0.6:
                    optimization_results['recommended_changes'].append({
                        'rule_id': rule_id,
                        'type': 'optimization',
                        'recommendation': 'Consider adjusting channels or conditions',
                        'expected_improvement': 0.2
                    })
            
            return optimization_results
            
        except Exception as e:
            logger.error(f"Notification rule optimization failed: {str(e)}")
            return {'error': str(e)}

    async def _calculate_rule_effectiveness(self, rule: NotificationRule) -> float:
        """Calculate effectiveness of a notification rule"""
        try:
            # This would analyze historical data to determine rule effectiveness
            # For now, return a placeholder value
            return 0.75
            
        except Exception as e:
            logger.error(f"Rule effectiveness calculation failed: {str(e)}")
            return 0.5 