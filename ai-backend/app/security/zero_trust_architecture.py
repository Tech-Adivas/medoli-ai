"""
Zero-Trust Security Architecture
Implements comprehensive zero-trust security model with continuous verification
"""

import asyncio
import hashlib
import hmac
import time
import json
import ipaddress
from typing import Dict, List, Optional, Set, Any, Tuple
from datetime import datetime, timedelta
from dataclasses import dataclass, field
from enum import Enum
import structlog
import jwt
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
import geoip2.database
import user_agents
from collections import defaultdict, deque
import numpy as np
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler

logger = structlog.get_logger()

class ThreatLevel(Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class SecurityAction(Enum):
    ALLOW = "allow"
    CHALLENGE = "challenge"
    BLOCK = "block"
    QUARANTINE = "quarantine"
    ESCALATE = "escalate"

class DeviceTrustLevel(Enum):
    UNKNOWN = "unknown"
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    TRUSTED = "trusted"

@dataclass
class SecurityContext:
    """Security context for requests."""
    user_id: Optional[str]
    session_id: str
    ip_address: str
    user_agent: str
    timestamp: datetime
    location: Optional[Dict[str, str]] = None
    device_fingerprint: Optional[str] = None
    risk_score: float = 0.0
    threat_indicators: List[str] = field(default_factory=list)
    trust_level: DeviceTrustLevel = DeviceTrustLevel.UNKNOWN
    previous_sessions: List[str] = field(default_factory=list)

@dataclass
class ThreatIndicator:
    """Threat indicator with severity and confidence."""
    indicator_type: str
    severity: ThreatLevel
    confidence: float
    description: str
    timestamp: datetime
    source: str
    remediation: Optional[str] = None

@dataclass
class SecurityEvent:
    """Security event for logging and analysis."""
    event_id: str
    event_type: str
    severity: ThreatLevel
    user_id: Optional[str]
    ip_address: str
    timestamp: datetime
    description: str
    indicators: List[ThreatIndicator]
    action_taken: SecurityAction
    metadata: Dict[str, Any] = field(default_factory=dict)

class AdvancedEncryption:
    """Advanced encryption utilities for zero-trust."""
    
    def __init__(self):
        self.master_key = self._generate_master_key()
        self.field_encryption_keys = {}
        
    def _generate_master_key(self) -> bytes:
        """Generate master encryption key."""
        return Fernet.generate_key()
    
    def get_field_encryption_key(self, field_name: str) -> bytes:
        """Get or create field-specific encryption key."""
        if field_name not in self.field_encryption_keys:
            # Derive field-specific key from master key
            field_data = f"field:{field_name}".encode()
            key_material = hmac.new(self.master_key, field_data, hashlib.sha256).digest()
            self.field_encryption_keys[field_name] = key_material[:32]  # 256-bit key
        
        return self.field_encryption_keys[field_name]
    
    def encrypt_field(self, field_name: str, data: str) -> str:
        """Encrypt specific field data."""
        key = self.get_field_encryption_key(field_name)
        f = Fernet(key)
        encrypted_data = f.encrypt(data.encode())
        return encrypted_data.decode()
    
    def decrypt_field(self, field_name: str, encrypted_data: str) -> str:
        """Decrypt specific field data."""
        key = self.get_field_encryption_key(field_name)
        f = Fernet(key)
        decrypted_data = f.decrypt(encrypted_data.encode())
        return decrypted_data.decode()
    
    def homomorphic_encrypt(self, data: int, public_key: Any) -> int:
        """Homomorphic encryption for AI processing."""
        # Simplified homomorphic encryption (Paillier-like)
        # In production, use a proper homomorphic encryption library
        return pow(data, public_key[0], public_key[1])
    
    def generate_key_pair(self) -> Tuple[Any, Any]:
        """Generate RSA key pair."""
        private_key = rsa.generate_private_key(
            public_exponent=65537,
            key_size=2048
        )
        public_key = private_key.public_key()
        return private_key, public_key

class BehavioralAnalytics:
    """AI-powered behavioral analytics for threat detection."""
    
    def __init__(self):
        self.user_profiles = defaultdict(dict)
        self.session_patterns = defaultdict(list)
        self.anomaly_detector = IsolationForest(contamination=0.1, random_state=42)
        self.scaler = StandardScaler()
        self.is_trained = False
        
    async def analyze_user_behavior(self, context: SecurityContext) -> float:
        """Analyze user behavior and return risk score."""
        try:
            if not context.user_id:
                return 0.5  # Medium risk for anonymous users
            
            # Extract behavioral features
            features = self._extract_behavioral_features(context)
            
            # Get user's normal behavior profile
            normal_profile = self.user_profiles.get(context.user_id, {})
            
            # Calculate behavioral deviation
            risk_score = await self._calculate_behavioral_risk(features, normal_profile)
            
            # Update user profile
            await self._update_user_profile(context.user_id, features)
            
            return min(1.0, max(0.0, risk_score))
            
        except Exception as e:
            logger.error(f"Behavioral analysis failed: {str(e)}")
            return 0.3  # Default medium-low risk
    
    def _extract_behavioral_features(self, context: SecurityContext) -> Dict[str, Any]:
        """Extract behavioral features from security context."""
        features = {
            'hour_of_day': context.timestamp.hour,
            'day_of_week': context.timestamp.weekday(),
            'session_duration': 0,  # Would be calculated from actual session
            'request_frequency': 0,  # Would be calculated from recent requests
            'location_change': 0,   # Would be calculated from previous locations
            'device_change': 0,     # Would be calculated from device fingerprints
            'user_agent_change': 0  # Would be calculated from previous user agents
        }
        
        # Add IP-based features
        try:
            ip = ipaddress.ip_address(context.ip_address)
            features['is_private_ip'] = ip.is_private
            features['is_loopback'] = ip.is_loopback
        except:
            features['is_private_ip'] = False
            features['is_loopback'] = False
        
        return features
    
    async def _calculate_behavioral_risk(
        self, 
        features: Dict[str, Any], 
        normal_profile: Dict[str, Any]
    ) -> float:
        """Calculate behavioral risk score."""
        if not normal_profile:
            return 0.2  # Low risk for new users
        
        risk_factors = []
        
        # Time-based analysis
        normal_hours = normal_profile.get('typical_hours', set())
        if features['hour_of_day'] not in normal_hours:
            risk_factors.append(0.3)
        
        # Location-based analysis
        if features.get('location_change', 0) > 0:
            risk_factors.append(0.4)
        
        # Device-based analysis
        if features.get('device_change', 0) > 0:
            risk_factors.append(0.5)
        
        # Frequency analysis
        if features.get('request_frequency', 0) > normal_profile.get('avg_frequency', 10) * 3:
            risk_factors.append(0.6)
        
        # Calculate overall risk
        if not risk_factors:
            return 0.1  # Very low risk
        
        return min(1.0, sum(risk_factors) / len(risk_factors))
    
    async def _update_user_profile(self, user_id: str, features: Dict[str, Any]):
        """Update user behavioral profile."""
        profile = self.user_profiles[user_id]
        
        # Update typical hours
        typical_hours = profile.get('typical_hours', set())
        typical_hours.add(features['hour_of_day'])
        profile['typical_hours'] = typical_hours
        
        # Update frequency patterns
        frequencies = profile.get('request_frequencies', [])
        frequencies.append(features['request_frequency'])
        if len(frequencies) > 100:  # Keep last 100 observations
            frequencies = frequencies[-100:]
        profile['request_frequencies'] = frequencies
        profile['avg_frequency'] = sum(frequencies) / len(frequencies)
        
        # Update last seen
        profile['last_seen'] = datetime.utcnow()

class ThreatIntelligence:
    """Threat intelligence integration and analysis."""
    
    def __init__(self):
        self.threat_feeds = {}
        self.malicious_ips = set()
        self.malicious_domains = set()
        self.threat_signatures = []
        self.reputation_scores = defaultdict(float)
        
    async def check_ip_reputation(self, ip_address: str) -> Tuple[float, List[str]]:
        """Check IP address reputation."""
        threats = []
        risk_score = 0.0
        
        # Check against known malicious IPs
        if ip_address in self.malicious_ips:
            threats.append("Known malicious IP")
            risk_score += 0.8
        
        # Check IP reputation score
        reputation = self.reputation_scores.get(ip_address, 0.5)
        if reputation > 0.7:
            threats.append("Poor IP reputation")
            risk_score += reputation * 0.3
        
        # Geolocation-based risk
        try:
            location_risk = await self._assess_location_risk(ip_address)
            risk_score += location_risk
            if location_risk > 0.5:
                threats.append("High-risk geographical location")
        except:
            pass
        
        return min(1.0, risk_score), threats
    
    async def _assess_location_risk(self, ip_address: str) -> float:
        """Assess risk based on geographical location."""
        # This would integrate with GeoIP database
        # For now, return a mock risk score
        return 0.1  # Low risk by default
    
    async def check_user_agent_threats(self, user_agent: str) -> Tuple[float, List[str]]:
        """Check user agent for threats."""
        threats = []
        risk_score = 0.0
        
        try:
            ua = user_agents.parse(user_agent)
            
            # Check for suspicious user agents
            if not ua.is_bot and len(user_agent) < 10:
                threats.append("Suspicious user agent")
                risk_score += 0.4
            
            # Check for known malicious user agents
            malicious_patterns = [
                'sqlmap', 'nmap', 'nikto', 'dirb', 'gobuster',
                'masscan', 'zap', 'burp', 'w3af'
            ]
            
            user_agent_lower = user_agent.lower()
            for pattern in malicious_patterns:
                if pattern in user_agent_lower:
                    threats.append(f"Malicious tool detected: {pattern}")
                    risk_score += 0.8
                    break
            
            return min(1.0, risk_score), threats
            
        except Exception as e:
            logger.warning(f"User agent analysis failed: {str(e)}")
            return 0.2, ["Unable to parse user agent"]

class DeviceTrustManager:
    """Manage device trust and certificates."""
    
    def __init__(self):
        self.trusted_devices = {}
        self.device_certificates = {}
        self.device_fingerprints = {}
        
    async def assess_device_trust(self, context: SecurityContext) -> DeviceTrustLevel:
        """Assess device trust level."""
        device_id = await self._generate_device_id(context)
        
        # Check if device has certificate
        if device_id in self.device_certificates:
            cert_valid = await self._validate_device_certificate(device_id)
            if cert_valid:
                return DeviceTrustLevel.TRUSTED
        
        # Check device history
        device_history = self.trusted_devices.get(device_id, {})
        
        if not device_history:
            return DeviceTrustLevel.UNKNOWN
        
        # Calculate trust based on history
        successful_sessions = device_history.get('successful_sessions', 0)
        failed_sessions = device_history.get('failed_sessions', 0)
        last_seen = device_history.get('last_seen')
        
        if failed_sessions > successful_sessions * 0.1:  # More than 10% failure rate
            return DeviceTrustLevel.LOW
        
        if successful_sessions >= 10 and last_seen and \
           (datetime.utcnow() - last_seen).days < 30:
            return DeviceTrustLevel.HIGH
        
        if successful_sessions >= 3:
            return DeviceTrustLevel.MEDIUM
        
        return DeviceTrustLevel.LOW
    
    async def _generate_device_id(self, context: SecurityContext) -> str:
        """Generate device ID from context."""
        device_data = f"{context.user_agent}:{context.ip_address}"
        if context.device_fingerprint:
            device_data += f":{context.device_fingerprint}"
        
        return hashlib.sha256(device_data.encode()).hexdigest()
    
    async def _validate_device_certificate(self, device_id: str) -> bool:
        """Validate device certificate."""
        cert_info = self.device_certificates.get(device_id)
        if not cert_info:
            return False
        
        # Check certificate expiration
        if cert_info['expires'] < datetime.utcnow():
            return False
        
        # Check certificate signature (simplified)
        return cert_info.get('valid', False)
    
    async def register_trusted_device(
        self, 
        context: SecurityContext, 
        user_verification: bool = False
    ) -> str:
        """Register a device as trusted."""
        device_id = await self._generate_device_id(context)
        
        # Generate device certificate
        certificate = await self._generate_device_certificate(device_id, context)
        
        self.device_certificates[device_id] = certificate
        self.trusted_devices[device_id] = {
            'registered_at': datetime.utcnow(),
            'user_id': context.user_id,
            'ip_address': context.ip_address,
            'user_agent': context.user_agent,
            'user_verified': user_verification,
            'successful_sessions': 0,
            'failed_sessions': 0
        }
        
        return device_id
    
    async def _generate_device_certificate(
        self, 
        device_id: str, 
        context: SecurityContext
    ) -> Dict[str, Any]:
        """Generate device certificate."""
        return {
            'device_id': device_id,
            'issued_at': datetime.utcnow(),
            'expires': datetime.utcnow() + timedelta(days=90),
            'user_id': context.user_id,
            'signature': hashlib.sha256(f"{device_id}:{context.user_id}".encode()).hexdigest(),
            'valid': True
        }

class ZeroTrustEngine:
    """Main zero-trust security engine."""
    
    def __init__(self):
        self.behavioral_analytics = BehavioralAnalytics()
        self.threat_intelligence = ThreatIntelligence()
        self.device_trust_manager = DeviceTrustManager()
        self.encryption = AdvancedEncryption()
        
        # Security policies
        self.security_policies = {
            'max_risk_score': 0.7,
            'require_mfa_threshold': 0.5,
            'block_threshold': 0.9,
            'challenge_threshold': 0.6
        }
        
        # Event storage
        self.security_events = deque(maxlen=10000)
        self.active_sessions = {}
        
    async def evaluate_request(self, context: SecurityContext) -> Tuple[SecurityAction, List[ThreatIndicator]]:
        """Evaluate request and determine security action."""
        try:
            indicators = []
            total_risk_score = 0.0
            
            # Behavioral analysis
            behavioral_risk = await self.behavioral_analytics.analyze_user_behavior(context)
            total_risk_score += behavioral_risk * 0.4
            
            if behavioral_risk > 0.6:
                indicators.append(ThreatIndicator(
                    indicator_type="behavioral_anomaly",
                    severity=ThreatLevel.MEDIUM,
                    confidence=behavioral_risk,
                    description="Unusual user behavior detected",
                    timestamp=datetime.utcnow(),
                    source="behavioral_analytics"
                ))
            
            # IP reputation check
            ip_risk, ip_threats = await self.threat_intelligence.check_ip_reputation(context.ip_address)
            total_risk_score += ip_risk * 0.3
            
            for threat in ip_threats:
                indicators.append(ThreatIndicator(
                    indicator_type="ip_reputation",
                    severity=ThreatLevel.HIGH if ip_risk > 0.7 else ThreatLevel.MEDIUM,
                    confidence=ip_risk,
                    description=threat,
                    timestamp=datetime.utcnow(),
                    source="threat_intelligence"
                ))
            
            # User agent analysis
            ua_risk, ua_threats = await self.threat_intelligence.check_user_agent_threats(context.user_agent)
            total_risk_score += ua_risk * 0.2
            
            for threat in ua_threats:
                indicators.append(ThreatIndicator(
                    indicator_type="user_agent",
                    severity=ThreatLevel.HIGH if ua_risk > 0.7 else ThreatLevel.MEDIUM,
                    confidence=ua_risk,
                    description=threat,
                    timestamp=datetime.utcnow(),
                    source="user_agent_analysis"
                ))
            
            # Device trust assessment
            device_trust = await self.device_trust_manager.assess_device_trust(context)
            device_risk = self._calculate_device_risk(device_trust)
            total_risk_score += device_risk * 0.1
            
            if device_trust == DeviceTrustLevel.UNKNOWN:
                indicators.append(ThreatIndicator(
                    indicator_type="device_trust",
                    severity=ThreatLevel.LOW,
                    confidence=0.5,
                    description="Unknown device",
                    timestamp=datetime.utcnow(),
                    source="device_trust_manager"
                ))
            
            # Update context with risk score
            context.risk_score = total_risk_score
            context.threat_indicators = [i.description for i in indicators]
            context.trust_level = device_trust
            
            # Determine action based on risk score
            action = self._determine_security_action(total_risk_score, indicators)
            
            # Log security event
            await self._log_security_event(context, action, indicators)
            
            return action, indicators
            
        except Exception as e:
            logger.error(f"Zero-trust evaluation failed: {str(e)}")
            # Fail securely - block on error
            return SecurityAction.BLOCK, [ThreatIndicator(
                indicator_type="system_error",
                severity=ThreatLevel.HIGH,
                confidence=1.0,
                description=f"Security evaluation failed: {str(e)}",
                timestamp=datetime.utcnow(),
                source="zero_trust_engine"
            )]
    
    def _calculate_device_risk(self, trust_level: DeviceTrustLevel) -> float:
        """Calculate risk score based on device trust level."""
        risk_mapping = {
            DeviceTrustLevel.TRUSTED: 0.0,
            DeviceTrustLevel.HIGH: 0.1,
            DeviceTrustLevel.MEDIUM: 0.3,
            DeviceTrustLevel.LOW: 0.6,
            DeviceTrustLevel.UNKNOWN: 0.4
        }
        return risk_mapping.get(trust_level, 0.5)
    
    def _determine_security_action(
        self, 
        risk_score: float, 
        indicators: List[ThreatIndicator]
    ) -> SecurityAction:
        """Determine security action based on risk assessment."""
        
        # Check for critical threats
        for indicator in indicators:
            if indicator.severity == ThreatLevel.CRITICAL:
                return SecurityAction.BLOCK
        
        # Risk-based decisions
        if risk_score >= self.security_policies['block_threshold']:
            return SecurityAction.BLOCK
        elif risk_score >= self.security_policies['challenge_threshold']:
            return SecurityAction.CHALLENGE
        elif risk_score >= self.security_policies['require_mfa_threshold']:
            return SecurityAction.CHALLENGE  # Could be MFA challenge
        else:
            return SecurityAction.ALLOW
    
    async def _log_security_event(
        self, 
        context: SecurityContext, 
        action: SecurityAction, 
        indicators: List[ThreatIndicator]
    ):
        """Log security event."""
        event = SecurityEvent(
            event_id=f"event_{int(time.time())}_{hash(context.session_id)}",
            event_type="request_evaluation",
            severity=self._calculate_event_severity(indicators),
            user_id=context.user_id,
            ip_address=context.ip_address,
            timestamp=datetime.utcnow(),
            description=f"Zero-trust evaluation: {action.value}",
            indicators=indicators,
            action_taken=action,
            metadata={
                'risk_score': context.risk_score,
                'trust_level': context.trust_level.value,
                'session_id': context.session_id,
                'user_agent': context.user_agent
            }
        )
        
        self.security_events.append(event)
        
        # Alert on high-risk events
        if event.severity in [ThreatLevel.HIGH, ThreatLevel.CRITICAL]:
            await self._send_security_alert(event)
    
    def _calculate_event_severity(self, indicators: List[ThreatIndicator]) -> ThreatLevel:
        """Calculate overall event severity."""
        if not indicators:
            return ThreatLevel.LOW
        
        max_severity = max(indicator.severity for indicator in indicators)
        return max_severity
    
    async def _send_security_alert(self, event: SecurityEvent):
        """Send security alert for high-risk events."""
        # This would integrate with alerting system
        logger.warning(
            "High-risk security event detected",
            event_id=event.event_id,
            severity=event.severity.value,
            user_id=event.user_id,
            ip_address=event.ip_address,
            action_taken=event.action_taken.value
        )
    
    async def get_security_dashboard_data(self) -> Dict[str, Any]:
        """Get data for security dashboard."""
        recent_events = list(self.security_events)[-1000:]  # Last 1000 events
        
        # Calculate statistics
        total_events = len(recent_events)
        blocked_events = len([e for e in recent_events if e.action_taken == SecurityAction.BLOCK])
        challenged_events = len([e for e in recent_events if e.action_taken == SecurityAction.CHALLENGE])
        
        # Threat distribution
        threat_types = defaultdict(int)
        for event in recent_events:
            for indicator in event.indicators:
                threat_types[indicator.indicator_type] += 1
        
        # Risk score distribution
        risk_scores = [e.metadata.get('risk_score', 0) for e in recent_events]
        avg_risk_score = sum(risk_scores) / len(risk_scores) if risk_scores else 0
        
        return {
            'total_events': total_events,
            'blocked_events': blocked_events,
            'challenged_events': challenged_events,
            'block_rate': blocked_events / total_events if total_events > 0 else 0,
            'challenge_rate': challenged_events / total_events if total_events > 0 else 0,
            'average_risk_score': avg_risk_score,
            'threat_types': dict(threat_types),
            'active_sessions': len(self.active_sessions),
            'trusted_devices': len(self.device_trust_manager.trusted_devices)
        }
    
    async def update_security_policies(self, new_policies: Dict[str, Any]) -> bool:
        """Update security policies."""
        try:
            for key, value in new_policies.items():
                if key in self.security_policies:
                    self.security_policies[key] = value
            
            logger.info("Security policies updated", policies=self.security_policies)
            return True
            
        except Exception as e:
            logger.error(f"Failed to update security policies: {str(e)}")
            return False

# Global zero-trust engine instance
zero_trust_engine = ZeroTrustEngine() 