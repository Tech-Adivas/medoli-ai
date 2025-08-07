"""
IoT Wearables Integration Service
Continuous health monitoring and predictive analytics through smart devices
"""

from typing import Dict, List, Any, Optional, Tuple, Union
from datetime import datetime, timedelta
from enum import Enum
from dataclasses import dataclass, field
import asyncio
import logging
import json
import numpy as np
from uuid import uuid4

logger = logging.getLogger(__name__)

class WearableType(Enum):
    """Types of wearable devices"""
    SMARTWATCH = "smartwatch"
    FITNESS_TRACKER = "fitness_tracker"
    SMART_RING = "smart_ring"
    SMART_CLOTHING = "smart_clothing"
    CONTINUOUS_GLUCOSE_MONITOR = "continuous_glucose_monitor"
    BLOOD_PRESSURE_MONITOR = "blood_pressure_monitor"
    SLEEP_TRACKER = "sleep_tracker"
    ECG_MONITOR = "ecg_monitor"
    PULSE_OXIMETER = "pulse_oximeter"
    SMART_INHALER = "smart_inhaler"

class DeviceBrand(Enum):
    """Supported device brands"""
    APPLE_WATCH = "apple_watch"
    FITBIT = "fitbit"
    GARMIN = "garmin"
    SAMSUNG_GALAXY = "samsung_galaxy"
    OURA_RING = "oura_ring"
    DEXCOM = "dexcom"
    FREESTYLE_LIBRE = "freestyle_libre"
    WITHINGS = "withings"
    POLAR = "polar"
    WHOOP = "whoop"

class AlertSeverity(Enum):
    """Alert severity levels"""
    INFO = "info"
    LOW = "low"
    MODERATE = "moderate"
    HIGH = "high"
    CRITICAL = "critical"
    EMERGENCY = "emergency"

class HealthMetric(Enum):
    """Health metrics tracked by wearables"""
    HEART_RATE = "heart_rate"
    BLOOD_PRESSURE = "blood_pressure"
    BLOOD_OXYGEN = "blood_oxygen"
    BLOOD_GLUCOSE = "blood_glucose"
    BODY_TEMPERATURE = "body_temperature"
    STEPS = "steps"
    CALORIES_BURNED = "calories_burned"
    SLEEP_DURATION = "sleep_duration"
    SLEEP_QUALITY = "sleep_quality"
    STRESS_LEVEL = "stress_level"
    HRV = "heart_rate_variability"
    RESPIRATORY_RATE = "respiratory_rate"
    ECG = "electrocardiogram"
    FALL_DETECTION = "fall_detection"
    MEDICATION_ADHERENCE = "medication_adherence"

@dataclass
class WearableDevice:
    """Wearable device information"""
    device_id: str
    patient_id: str
    device_type: WearableType
    brand: DeviceBrand
    model: str
    firmware_version: str
    last_sync: datetime
    battery_level: float
    connection_status: str
    enabled_metrics: List[HealthMetric]
    device_settings: Dict[str, Any]

@dataclass
class HealthDataPoint:
    """Individual health data point from wearable"""
    data_id: str
    device_id: str
    patient_id: str
    metric_type: HealthMetric
    value: Union[float, int, str, Dict[str, Any]]
    unit: str
    timestamp: datetime
    confidence: float
    context: Optional[Dict[str, Any]] = None  # Activity, location, etc.

@dataclass
class HealthAlert:
    """Health alert generated from wearable data"""
    alert_id: str
    patient_id: str
    device_id: str
    severity: AlertSeverity
    metric_type: HealthMetric
    alert_message: str
    trigger_value: Any
    normal_range: Tuple[float, float]
    timestamp: datetime
    recommendations: List[str]
    auto_resolved: bool = False
    acknowledged: bool = False

@dataclass
class HealthTrend:
    """Health trend analysis from wearable data"""
    trend_id: str
    patient_id: str
    metric_type: HealthMetric
    trend_direction: str  # improving, declining, stable
    trend_strength: float  # 0-1
    time_period: str
    statistical_significance: float
    trend_description: str
    predictions: Dict[str, Any]
    recommendations: List[str]

class IoTWearablesIntegration:
    """IoT wearables integration and health monitoring service"""
    
    def __init__(self):
        self.connected_devices: Dict[str, WearableDevice] = {}
        self.device_apis = self._initialize_device_apis()
        self.normal_ranges = self._initialize_normal_ranges()
        self.alert_rules = self._initialize_alert_rules()
        self.trend_analyzers = self._initialize_trend_analyzers()
        
        # Real-time data streams
        self.active_streams: Dict[str, Any] = {}
        self.data_buffer: Dict[str, List[HealthDataPoint]] = {}
    
    def _initialize_device_apis(self) -> Dict[DeviceBrand, Dict[str, Any]]:
        """Initialize device-specific API configurations"""
        return {
            DeviceBrand.APPLE_WATCH: {
                "api_endpoint": "https://developer.apple.com/healthkit",
                "auth_method": "oauth2",
                "supported_metrics": [
                    HealthMetric.HEART_RATE, HealthMetric.BLOOD_OXYGEN,
                    HealthMetric.ECG, HealthMetric.STEPS, HealthMetric.SLEEP_DURATION,
                    HealthMetric.FALL_DETECTION
                ],
                "sync_frequency": "real_time",
                "battery_optimization": True
            },
            DeviceBrand.FITBIT: {
                "api_endpoint": "https://dev.fitbit.com/build/reference/web-api",
                "auth_method": "oauth2",
                "supported_metrics": [
                    HealthMetric.HEART_RATE, HealthMetric.STEPS, HealthMetric.SLEEP_QUALITY,
                    HealthMetric.CALORIES_BURNED, HealthMetric.STRESS_LEVEL
                ],
                "sync_frequency": "15_minutes",
                "battery_optimization": True
            },
            DeviceBrand.OURA_RING: {
                "api_endpoint": "https://cloud.ouraring.com/v1",
                "auth_method": "oauth2",
                "supported_metrics": [
                    HealthMetric.HEART_RATE, HealthMetric.HRV, HealthMetric.BODY_TEMPERATURE,
                    HealthMetric.SLEEP_QUALITY, HealthMetric.RESPIRATORY_RATE
                ],
                "sync_frequency": "hourly",
                "battery_optimization": True
            },
            DeviceBrand.DEXCOM: {
                "api_endpoint": "https://api.dexcom.com/v2",
                "auth_method": "oauth2", 
                "supported_metrics": [HealthMetric.BLOOD_GLUCOSE],
                "sync_frequency": "1_minute",
                "battery_optimization": False
            }
        }
    
    def _initialize_normal_ranges(self) -> Dict[HealthMetric, Dict[str, Any]]:
        """Initialize normal ranges for health metrics"""
        return {
            HealthMetric.HEART_RATE: {
                "adult_rest": (60, 100),
                "adult_exercise": (100, 185),
                "elderly_rest": (60, 90),
                "units": "bpm"
            },
            HealthMetric.BLOOD_PRESSURE: {
                "normal_systolic": (90, 120),
                "normal_diastolic": (60, 80),
                "high_systolic": (140, 180),
                "high_diastolic": (90, 120),
                "units": "mmHg"
            },
            HealthMetric.BLOOD_OXYGEN: {
                "normal": (95, 100),
                "concerning": (90, 95),
                "critical": (0, 90),
                "units": "%"
            },
            HealthMetric.BLOOD_GLUCOSE: {
                "fasting": (70, 100),
                "postprandial": (70, 140),
                "diabetic_target": (80, 130),
                "units": "mg/dL"
            },
            HealthMetric.BODY_TEMPERATURE: {
                "normal": (97.0, 99.5),
                "fever": (100.4, 104.0),
                "hypothermia": (95.0, 97.0),
                "units": "°F"
            },
            HealthMetric.SLEEP_DURATION: {
                "adult": (7, 9),
                "elderly": (7, 8),
                "teenager": (8, 10),
                "units": "hours"
            }
        }
    
    def _initialize_alert_rules(self) -> Dict[HealthMetric, List[Dict[str, Any]]]:
        """Initialize alert rules for different metrics"""
        return {
            HealthMetric.HEART_RATE: [
                {
                    "condition": "value > 100 and context.activity == 'resting'",
                    "severity": AlertSeverity.MODERATE,
                    "message": "Elevated resting heart rate detected",
                    "recommendations": ["Monitor for 15 minutes", "Consider medical evaluation if persistent"]
                },
                {
                    "condition": "value > 150 and context.activity == 'light'",
                    "severity": AlertSeverity.HIGH,
                    "message": "Tachycardia during light activity",
                    "recommendations": ["Stop activity", "Rest and monitor", "Seek medical attention"]
                },
                {
                    "condition": "value < 50 and context.activity == 'awake'",
                    "severity": AlertSeverity.MODERATE,
                    "message": "Bradycardia detected while awake",
                    "recommendations": ["Monitor symptoms", "Consider ECG if symptomatic"]
                }
            ],
            HealthMetric.BLOOD_OXYGEN: [
                {
                    "condition": "value < 90",
                    "severity": AlertSeverity.CRITICAL,
                    "message": "Critically low blood oxygen levels",
                    "recommendations": ["Seek immediate medical attention", "Consider supplemental oxygen"]
                },
                {
                    "condition": "value < 95 and value >= 90",
                    "severity": AlertSeverity.HIGH,
                    "message": "Low blood oxygen levels detected",
                    "recommendations": ["Monitor closely", "Consider medical evaluation"]
                }
            ],
            HealthMetric.BLOOD_GLUCOSE: [
                {
                    "condition": "value < 70",
                    "severity": AlertSeverity.HIGH,
                    "message": "Hypoglycemia detected",
                    "recommendations": ["Consume 15g fast-acting carbohydrates", "Recheck in 15 minutes"]
                },
                {
                    "condition": "value > 250",
                    "severity": AlertSeverity.CRITICAL,
                    "message": "Severe hyperglycemia detected",
                    "recommendations": ["Check ketones", "Contact healthcare provider immediately"]
                }
            ],
            HealthMetric.FALL_DETECTION: [
                {
                    "condition": "fall_detected == True",
                    "severity": AlertSeverity.EMERGENCY,
                    "message": "Fall detected - Emergency services may be contacted",
                    "recommendations": ["Check for injuries", "Contact emergency services if unable to respond"]
                }
            ]
        }
    
    def _initialize_trend_analyzers(self) -> Dict[HealthMetric, Dict[str, Any]]:
        """Initialize trend analysis configurations"""
        return {
            HealthMetric.HEART_RATE: {
                "window_size_days": 7,
                "min_data_points": 50,
                "trend_threshold": 0.15,  # 15% change
                "statistical_test": "mann_kendall"
            },
            HealthMetric.BLOOD_PRESSURE: {
                "window_size_days": 14,
                "min_data_points": 20,
                "trend_threshold": 0.10,
                "statistical_test": "linear_regression"
            },
            HealthMetric.SLEEP_QUALITY: {
                "window_size_days": 30,
                "min_data_points": 25,
                "trend_threshold": 0.20,
                "statistical_test": "moving_average"
            }
        }
    
    async def register_wearable_device(
        self,
        patient_id: str,
        device_info: Dict[str, Any],
        auth_credentials: Dict[str, str]
    ) -> WearableDevice:
        """Register a new wearable device for patient monitoring"""
        try:
            device_id = str(uuid4())
            
            device = WearableDevice(
                device_id=device_id,
                patient_id=patient_id,
                device_type=WearableType(device_info['type']),
                brand=DeviceBrand(device_info['brand']),
                model=device_info.get('model', 'Unknown'),
                firmware_version=device_info.get('firmware_version', '1.0.0'),
                last_sync=datetime.utcnow(),
                battery_level=device_info.get('battery_level', 100.0),
                connection_status="connected",
                enabled_metrics=self._get_supported_metrics(DeviceBrand(device_info['brand'])),
                device_settings=device_info.get('settings', {})
            )
            
            # Store device
            self.connected_devices[device_id] = device
            
            # Initialize data buffer
            self.data_buffer[device_id] = []
            
            # Set up real-time data streaming
            await self._setup_device_streaming(device, auth_credentials)
            
            logger.info(f"Wearable device registered: {device_id} for patient {patient_id}")
            return device
            
        except Exception as e:
            logger.error(f"Device registration failed: {e}")
            raise
    
    def _get_supported_metrics(self, brand: DeviceBrand) -> List[HealthMetric]:
        """Get supported metrics for device brand"""
        api_info = self.device_apis.get(brand, {})
        return api_info.get('supported_metrics', [])
    
    async def _setup_device_streaming(
        self, 
        device: WearableDevice, 
        auth_credentials: Dict[str, str]
    ):
        """Set up real-time data streaming from device"""
        try:
            api_info = self.device_apis.get(device.brand)
            if not api_info:
                logger.warning(f"No API configuration for brand: {device.brand}")
                return
            
            # Create streaming connection
            stream_config = {
                "device_id": device.device_id,
                "patient_id": device.patient_id,
                "api_endpoint": api_info['api_endpoint'],
                "auth_credentials": auth_credentials,
                "sync_frequency": api_info['sync_frequency'],
                "metrics": device.enabled_metrics
            }
            
            self.active_streams[device.device_id] = stream_config
            
            # Start background streaming task
            asyncio.create_task(self._stream_device_data(device.device_id))
            
        except Exception as e:
            logger.error(f"Failed to setup device streaming: {e}")
    
    async def _stream_device_data(self, device_id: str):
        """Stream real-time data from wearable device"""
        try:
            stream_config = self.active_streams.get(device_id)
            if not stream_config:
                return
            
            device = self.connected_devices[device_id]
            
            while device.connection_status == "connected":
                try:
                    # Simulate data collection (would be actual API calls)
                    data_points = await self._collect_device_data(device)
                    
                    for data_point in data_points:
                        # Store in buffer
                        self.data_buffer[device_id].append(data_point)
                        
                        # Real-time analysis
                        await self._analyze_real_time_data(data_point)
                        
                        # Check for alerts
                        alerts = await self._check_alert_conditions(data_point)
                        for alert in alerts:
                            await self._trigger_health_alert(alert)
                    
                    # Update last sync time
                    device.last_sync = datetime.utcnow()
                    
                    # Sync frequency delay
                    sync_frequency = stream_config['sync_frequency']
                    if sync_frequency == "real_time":
                        await asyncio.sleep(1)
                    elif sync_frequency == "1_minute":
                        await asyncio.sleep(60)
                    elif sync_frequency == "15_minutes":
                        await asyncio.sleep(900)
                    else:
                        await asyncio.sleep(300)  # Default 5 minutes
                    
                except Exception as e:
                    logger.error(f"Data streaming error for device {device_id}: {e}")
                    await asyncio.sleep(60)  # Wait before retry
                    
        except Exception as e:
            logger.error(f"Device streaming failed for {device_id}: {e}")
    
    async def _collect_device_data(self, device: WearableDevice) -> List[HealthDataPoint]:
        """Collect data from wearable device"""
        data_points = []
        
        # Simulate realistic health data based on device type
        for metric in device.enabled_metrics:
            value, context = self._generate_realistic_health_data(metric, device)
            
            data_point = HealthDataPoint(
                data_id=str(uuid4()),
                device_id=device.device_id,
                patient_id=device.patient_id,
                metric_type=metric,
                value=value,
                unit=self._get_metric_unit(metric),
                timestamp=datetime.utcnow(),
                confidence=0.95,  # High confidence for direct measurements
                context=context
            )
            
            data_points.append(data_point)
        
        return data_points
    
    def _generate_realistic_health_data(
        self, 
        metric: HealthMetric, 
        device: WearableDevice
    ) -> Tuple[Any, Dict[str, Any]]:
        """Generate realistic health data for simulation"""
        import random
        
        current_time = datetime.utcnow()
        
        if metric == HealthMetric.HEART_RATE:
            # Vary by time of day and activity
            base_hr = 70
            if 6 <= current_time.hour <= 22:  # Daytime
                value = random.gauss(base_hr + 10, 8)
            else:  # Nighttime
                value = random.gauss(base_hr - 10, 5)
            
            activity = "resting" if current_time.hour < 6 or current_time.hour > 22 else "light"
            context = {"activity": activity, "time_of_day": current_time.hour}
            
        elif metric == HealthMetric.BLOOD_OXYGEN:
            value = random.gauss(97, 1.5)  # Normal SpO2
            context = {"altitude": 0, "activity": "resting"}
            
        elif metric == HealthMetric.BLOOD_GLUCOSE:
            # Vary by meal times
            if 6 <= current_time.hour <= 8:  # Morning fasting
                value = random.gauss(90, 10)
                context = {"meal_status": "fasting"}
            elif current_time.hour in [13, 19]:  # Post-meal
                value = random.gauss(120, 20)
                context = {"meal_status": "postprandial"}
            else:
                value = random.gauss(100, 15)
                context = {"meal_status": "random"}
                
        elif metric == HealthMetric.BLOOD_PRESSURE:
            systolic = random.gauss(115, 12)
            diastolic = random.gauss(75, 8)
            value = {"systolic": systolic, "diastolic": diastolic}
            context = {"position": "sitting", "cuff_size": "adult"}
            
        elif metric == HealthMetric.BODY_TEMPERATURE:
            value = random.gauss(98.6, 0.5)
            context = {"measurement_site": "wrist", "ambient_temp": 72}
            
        elif metric == HealthMetric.STEPS:
            # Cumulative daily steps
            steps_per_hour = 400 if 6 <= current_time.hour <= 22 else 50
            value = steps_per_hour * current_time.hour
            context = {"daily_goal": 10000, "active_minutes": current_time.hour * 8}
            
        else:
            value = random.gauss(50, 10)  # Generic value
            context = {}
        
        return max(0, value), context
    
    def _get_metric_unit(self, metric: HealthMetric) -> str:
        """Get unit for health metric"""
        unit_map = {
            HealthMetric.HEART_RATE: "bpm",
            HealthMetric.BLOOD_PRESSURE: "mmHg",
            HealthMetric.BLOOD_OXYGEN: "%",
            HealthMetric.BLOOD_GLUCOSE: "mg/dL",
            HealthMetric.BODY_TEMPERATURE: "°F",
            HealthMetric.STEPS: "steps",
            HealthMetric.CALORIES_BURNED: "kcal",
            HealthMetric.SLEEP_DURATION: "hours",
            HealthMetric.RESPIRATORY_RATE: "breaths/min"
        }
        return unit_map.get(metric, "units")
    
    async def _analyze_real_time_data(self, data_point: HealthDataPoint):
        """Perform real-time analysis on incoming health data"""
        try:
            # Trend detection
            await self._update_trend_analysis(data_point)
            
            # Anomaly detection
            is_anomaly = await self._detect_anomaly(data_point)
            if is_anomaly:
                logger.info(f"Anomaly detected: {data_point.metric_type.value} = {data_point.value}")
            
            # Predictive analytics
            predictions = await self._generate_health_predictions(data_point)
            if predictions:
                logger.debug(f"Health predictions updated for patient {data_point.patient_id}")
            
        except Exception as e:
            logger.error(f"Real-time data analysis failed: {e}")
    
    async def _update_trend_analysis(self, data_point: HealthDataPoint):
        """Update trend analysis with new data point"""
        # Get recent data for this metric
        recent_data = self._get_recent_data_points(
            data_point.device_id, 
            data_point.metric_type,
            days=7
        )
        
        if len(recent_data) >= 10:  # Minimum data points for trend analysis
            trend = await self._calculate_trend(recent_data)
            if trend:
                # Store trend analysis result
                logger.debug(f"Trend updated: {trend.trend_direction} for {data_point.metric_type.value}")
    
    def _get_recent_data_points(
        self, 
        device_id: str, 
        metric_type: HealthMetric,
        days: int = 7
    ) -> List[HealthDataPoint]:
        """Get recent data points for trend analysis"""
        cutoff_time = datetime.utcnow() - timedelta(days=days)
        
        device_data = self.data_buffer.get(device_id, [])
        recent_data = [
            dp for dp in device_data 
            if dp.metric_type == metric_type and dp.timestamp >= cutoff_time
        ]
        
        return sorted(recent_data, key=lambda x: x.timestamp)
    
    async def _calculate_trend(self, data_points: List[HealthDataPoint]) -> Optional[HealthTrend]:
        """Calculate health trend from data points"""
        try:
            if len(data_points) < 5:
                return None
            
            values = [float(dp.value) if isinstance(dp.value, (int, float)) else 0 for dp in data_points]
            timestamps = [dp.timestamp for dp in data_points]
            
            # Simple linear regression for trend
            x = np.array([(ts - timestamps[0]).total_seconds() for ts in timestamps])
            y = np.array(values)
            
            if len(x) > 1 and np.std(y) > 0:
                correlation = np.corrcoef(x, y)[0, 1]
                
                if abs(correlation) > 0.3:  # Significant correlation
                    trend_direction = "improving" if correlation > 0 else "declining"
                    trend_strength = abs(correlation)
                else:
                    trend_direction = "stable"
                    trend_strength = 1 - abs(correlation)
                
                return HealthTrend(
                    trend_id=str(uuid4()),
                    patient_id=data_points[0].patient_id,
                    metric_type=data_points[0].metric_type,
                    trend_direction=trend_direction,
                    trend_strength=trend_strength,
                    time_period="7_days",
                    statistical_significance=abs(correlation),
                    trend_description=f"{data_points[0].metric_type.value} is {trend_direction}",
                    predictions={},
                    recommendations=self._generate_trend_recommendations(trend_direction, data_points[0].metric_type)
                )
        
        except Exception as e:
            logger.error(f"Trend calculation failed: {e}")
        
        return None
    
    def _generate_trend_recommendations(
        self, 
        trend_direction: str, 
        metric_type: HealthMetric
    ) -> List[str]:
        """Generate recommendations based on trend analysis"""
        recommendations = []
        
        if trend_direction == "declining":
            if metric_type == HealthMetric.HEART_RATE:
                recommendations.extend([
                    "Consider cardiovascular evaluation",
                    "Monitor for symptoms during activity",
                    "Discuss with healthcare provider"
                ])
            elif metric_type == HealthMetric.SLEEP_QUALITY:
                recommendations.extend([
                    "Review sleep hygiene practices",
                    "Consider sleep study if symptoms persist",
                    "Evaluate stress levels and management"
                ])
        
        elif trend_direction == "improving":
            recommendations.append("Continue current health practices")
            
        return recommendations
    
    async def _detect_anomaly(self, data_point: HealthDataPoint) -> bool:
        """Detect anomalies in health data"""
        try:
            # Get normal range for this metric
            normal_ranges = self.normal_ranges.get(data_point.metric_type)
            if not normal_ranges:
                return False
            
            value = data_point.value
            if isinstance(value, dict):
                # Handle complex values like blood pressure
                if data_point.metric_type == HealthMetric.BLOOD_PRESSURE:
                    systolic = value.get('systolic', 120)
                    diastolic = value.get('diastolic', 80)
                    
                    sys_normal = normal_ranges.get('normal_systolic', (90, 120))
                    dia_normal = normal_ranges.get('normal_diastolic', (60, 80))
                    
                    return (systolic < sys_normal[0] or systolic > sys_normal[1] or
                            diastolic < dia_normal[0] or diastolic > dia_normal[1])
            
            elif isinstance(value, (int, float)):
                # Handle single numeric values
                if 'normal' in normal_ranges:
                    normal_range = normal_ranges['normal']
                    return value < normal_range[0] or value > normal_range[1]
            
        except Exception as e:
            logger.error(f"Anomaly detection failed: {e}")
        
        return False
    
    async def _generate_health_predictions(self, data_point: HealthDataPoint) -> Optional[Dict[str, Any]]:
        """Generate health predictions based on current data"""
        try:
            # Get trend data for predictions
            recent_data = self._get_recent_data_points(
                data_point.device_id,
                data_point.metric_type,
                days=14
            )
            
            if len(recent_data) >= 20:
                # Simple prediction based on trend
                values = [float(dp.value) if isinstance(dp.value, (int, float)) else 0 for dp in recent_data]
                
                # Predict next few values
                mean_value = np.mean(values[-7:])  # Last week average
                trend_slope = (values[-1] - values[-7]) / 7  # Daily change rate
                
                predictions = {}
                for days_ahead in [1, 3, 7]:
                    predicted_value = mean_value + (trend_slope * days_ahead)
                    predictions[f"{days_ahead}_days"] = predicted_value
                
                return predictions
        
        except Exception as e:
            logger.error(f"Health prediction failed: {e}")
        
        return None
    
    async def _check_alert_conditions(self, data_point: HealthDataPoint) -> List[HealthAlert]:
        """Check if data point triggers any alert conditions"""
        alerts = []
        
        try:
            alert_rules = self.alert_rules.get(data_point.metric_type, [])
            
            for rule in alert_rules:
                if await self._evaluate_alert_condition(data_point, rule):
                    alert = HealthAlert(
                        alert_id=str(uuid4()),
                        patient_id=data_point.patient_id,
                        device_id=data_point.device_id,
                        severity=rule['severity'],
                        metric_type=data_point.metric_type,
                        alert_message=rule['message'],
                        trigger_value=data_point.value,
                        normal_range=self._get_normal_range(data_point.metric_type),
                        timestamp=datetime.utcnow(),
                        recommendations=rule['recommendations']
                    )
                    alerts.append(alert)
            
        except Exception as e:
            logger.error(f"Alert condition check failed: {e}")
        
        return alerts
    
    async def _evaluate_alert_condition(
        self, 
        data_point: HealthDataPoint, 
        rule: Dict[str, Any]
    ) -> bool:
        """Evaluate if alert condition is met"""
        try:
            condition = rule['condition']
            value = data_point.value
            context = data_point.context or {}
            
            # Simple condition evaluation (would be more sophisticated in production)
            if isinstance(value, (int, float)):
                if "value > " in condition:
                    threshold = float(condition.split("value > ")[1].split(" ")[0])
                    condition_met = value > threshold
                elif "value < " in condition:
                    threshold = float(condition.split("value < ")[1].split(" ")[0])
                    condition_met = value < threshold
                else:
                    condition_met = False
                
                # Check context conditions
                if "context." in condition and condition_met:
                    context_conditions = [c for c in condition.split(" and ") if "context." in c]
                    for ctx_condition in context_conditions:
                        # Parse context conditions (simplified)
                        if not self._evaluate_context_condition(ctx_condition, context):
                            condition_met = False
                            break
                
                return condition_met
            
            elif data_point.metric_type == HealthMetric.FALL_DETECTION:
                return condition == "fall_detected == True" and value is True
            
        except Exception as e:
            logger.error(f"Alert condition evaluation failed: {e}")
        
        return False
    
    def _evaluate_context_condition(self, condition: str, context: Dict[str, Any]) -> bool:
        """Evaluate context-specific conditions"""
        try:
            # Simple context condition evaluation
            if "context.activity ==" in condition:
                expected_activity = condition.split("== '")[1].split("'")[0]
                return context.get('activity') == expected_activity
            
        except Exception as e:
            logger.error(f"Context condition evaluation failed: {e}")
        
        return True
    
    def _get_normal_range(self, metric_type: HealthMetric) -> Tuple[float, float]:
        """Get normal range for metric type"""
        normal_ranges = self.normal_ranges.get(metric_type, {})
        
        if 'normal' in normal_ranges:
            return normal_ranges['normal']
        elif 'adult_rest' in normal_ranges:
            return normal_ranges['adult_rest']
        else:
            return (0.0, 100.0)  # Default range
    
    async def _trigger_health_alert(self, alert: HealthAlert):
        """Trigger health alert and notify relevant parties"""
        try:
            logger.warning(f"Health Alert: {alert.alert_message} for patient {alert.patient_id}")
            
            # Store alert
            # In production, this would be stored in database
            
            # Send notifications based on severity
            if alert.severity in [AlertSeverity.CRITICAL, AlertSeverity.EMERGENCY]:
                await self._send_emergency_notification(alert)
            elif alert.severity == AlertSeverity.HIGH:
                await self._send_urgent_notification(alert)
            else:
                await self._send_standard_notification(alert)
            
        except Exception as e:
            logger.error(f"Alert triggering failed: {e}")
    
    async def _send_emergency_notification(self, alert: HealthAlert):
        """Send emergency notification for critical alerts"""
        logger.critical(f"EMERGENCY ALERT: {alert.alert_message}")
        # In production: Contact emergency services, family, doctors
        
    async def _send_urgent_notification(self, alert: HealthAlert):
        """Send urgent notification for high-priority alerts"""
        logger.warning(f"URGENT ALERT: {alert.alert_message}")
        # In production: Contact healthcare providers, send push notifications
        
    async def _send_standard_notification(self, alert: HealthAlert):
        """Send standard notification for regular alerts"""
        logger.info(f"HEALTH ALERT: {alert.alert_message}")
        # In production: Send app notification, email summary

    async def get_patient_health_summary(
        self, 
        patient_id: str,
        time_period: str = "7_days"
    ) -> Dict[str, Any]:
        """Generate comprehensive health summary for patient"""
        try:
            # Get all devices for patient
            patient_devices = [
                device for device in self.connected_devices.values() 
                if device.patient_id == patient_id
            ]
            
            if not patient_devices:
                return {"error": "No connected devices found for patient"}
            
            summary = {
                "patient_id": patient_id,
                "summary_period": time_period,
                "generated_at": datetime.utcnow().isoformat(),
                "connected_devices": len(patient_devices),
                "metrics_summary": {},
                "health_trends": [],
                "recent_alerts": [],
                "recommendations": []
            }
            
            # Aggregate metrics from all devices
            for device in patient_devices:
                device_data = self.data_buffer.get(device.device_id, [])
                
                # Filter by time period
                days = self._parse_time_period(time_period)
                cutoff_time = datetime.utcnow() - timedelta(days=days)
                recent_data = [dp for dp in device_data if dp.timestamp >= cutoff_time]
                
                # Group by metric type
                for metric in device.enabled_metrics:
                    metric_data = [dp for dp in recent_data if dp.metric_type == metric]
                    
                    if metric_data:
                        metric_summary = await self._calculate_metric_summary(metric_data)
                        summary["metrics_summary"][metric.value] = metric_summary
                        
                        # Generate trends
                        trend = await self._calculate_trend(metric_data)
                        if trend:
                            summary["health_trends"].append({
                                "metric": metric.value,
                                "direction": trend.trend_direction,
                                "strength": trend.trend_strength,
                                "description": trend.trend_description
                            })
            
            # Get recent alerts
            # In production, this would query alert database
            summary["recent_alerts"] = []
            
            # Generate overall recommendations
            summary["recommendations"] = await self._generate_health_recommendations(summary)
            
            return summary
            
        except Exception as e:
            logger.error(f"Health summary generation failed: {e}")
            return {"error": str(e)}
    
    def _parse_time_period(self, time_period: str) -> int:
        """Parse time period string to days"""
        period_map = {
            "1_day": 1,
            "3_days": 3,
            "7_days": 7,
            "30_days": 30,
            "90_days": 90
        }
        return period_map.get(time_period, 7)
    
    async def _calculate_metric_summary(self, metric_data: List[HealthDataPoint]) -> Dict[str, Any]:
        """Calculate summary statistics for a metric"""
        try:
            values = []
            for dp in metric_data:
                if isinstance(dp.value, (int, float)):
                    values.append(float(dp.value))
                elif isinstance(dp.value, dict) and 'systolic' in dp.value:
                    values.append(float(dp.value['systolic']))
            
            if not values:
                return {"error": "No numeric values found"}
            
            return {
                "count": len(values),
                "average": np.mean(values),
                "minimum": np.min(values),
                "maximum": np.max(values),
                "std_deviation": np.std(values),
                "latest_value": values[-1],
                "unit": metric_data[0].unit
            }
            
        except Exception as e:
            logger.error(f"Metric summary calculation failed: {e}")
            return {"error": str(e)}
    
    async def _generate_health_recommendations(self, summary: Dict[str, Any]) -> List[str]:
        """Generate personalized health recommendations"""
        recommendations = []
        
        # Analyze trends for recommendations
        for trend in summary["health_trends"]:
            if trend["direction"] == "declining":
                if trend["metric"] == "sleep_duration":
                    recommendations.append("Consider improving sleep hygiene - aim for 7-9 hours nightly")
                elif trend["metric"] == "heart_rate":
                    recommendations.append("Monitor cardiovascular health - consider cardiology consultation")
                elif trend["metric"] == "steps":
                    recommendations.append("Increase physical activity gradually - aim for 10,000 steps daily")
        
        # General health recommendations
        recommendations.extend([
            "Continue regular monitoring with your wearable devices",
            "Maintain consistent sleep schedule",
            "Stay hydrated and eat a balanced diet",
            "Consult healthcare provider for any concerning trends"
        ])
        
        return recommendations

# Global service instance
iot_wearables_service = IoTWearablesIntegration() 