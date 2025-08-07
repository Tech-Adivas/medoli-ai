"""
IoT and Wearable Device Integration for Medical AI
Supports real-time health monitoring and data collection from various devices
"""

import asyncio
import json
import time
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Union
from dataclasses import dataclass, asdict
from enum import Enum
import uuid
import websockets
import aiohttp
from pydantic import BaseModel, Field
import numpy as np
from scipy import signal
from scipy.stats import zscore
import pandas as pd

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DeviceType(Enum):
    SMARTWATCH = "smartwatch"
    FITNESS_TRACKER = "fitness_tracker"
    BLOOD_PRESSURE_MONITOR = "blood_pressure_monitor"
    GLUCOMETER = "glucometer"
    PULSE_OXIMETER = "pulse_oximeter"
    SMART_SCALE = "smart_scale"
    ECG_MONITOR = "ecg_monitor"
    TEMPERATURE_SENSOR = "temperature_sensor"
    SLEEP_TRACKER = "sleep_tracker"
    CONTINUOUS_GLUCOSE_MONITOR = "cgm"
    SMART_INHALER = "smart_inhaler"
    MEDICATION_DISPENSER = "medication_dispenser"

class DeviceStatus(Enum):
    CONNECTED = "connected"
    DISCONNECTED = "disconnected"
    SYNCING = "syncing"
    ERROR = "error"
    LOW_BATTERY = "low_battery"
    CALIBRATING = "calibrating"

@dataclass
class DeviceInfo:
    device_id: str
    name: str
    type: DeviceType
    manufacturer: str
    model: str
    firmware_version: str
    battery_level: Optional[int] = None
    last_sync: Optional[datetime] = None
    status: DeviceStatus = DeviceStatus.DISCONNECTED

@dataclass
class HealthMetric:
    metric_id: str
    device_id: str
    timestamp: datetime
    metric_type: str
    value: Union[float, int, str, Dict[str, Any]]
    unit: str
    confidence: float = 1.0
    metadata: Optional[Dict[str, Any]] = None

@dataclass
class HealthAlert:
    alert_id: str
    device_id: str
    timestamp: datetime
    severity: str  # low, medium, high, critical
    metric_type: str
    message: str
    value: Union[float, int, str]
    threshold: Union[float, int, str]
    recommendations: List[str]
    requires_immediate_attention: bool = False

class IoTWearableIntegration:
    """
    Advanced IoT and Wearable Device Integration System
    """
    
    def __init__(self):
        self.connected_devices: Dict[str, DeviceInfo] = {}
        self.device_data: Dict[str, List[HealthMetric]] = {}
        self.active_connections: Dict[str, Any] = {}
        self.alert_thresholds: Dict[str, Dict[str, Any]] = self._initialize_alert_thresholds()
        self.websocket_servers: Dict[str, Any] = {}
        self.data_processors: Dict[str, Any] = {}
        self.health_alerts: List[HealthAlert] = []
        
        # Initialize device simulators for demo
        self._initialize_device_simulators()
        
    def _initialize_alert_thresholds(self) -> Dict[str, Dict[str, Any]]:
        """Initialize health metric alert thresholds"""
        return {
            "heart_rate": {
                "resting_low": 60,
                "resting_high": 100,
                "active_low": 50,
                "active_high": 180,
                "critical_low": 40,
                "critical_high": 200
            },
            "blood_pressure": {
                "systolic_normal": 120,
                "systolic_high": 140,
                "systolic_critical": 180,
                "diastolic_normal": 80,
                "diastolic_high": 90,
                "diastolic_critical": 110
            },
            "blood_glucose": {
                "normal_low": 70,
                "normal_high": 140,
                "pre_meal_target": 100,
                "post_meal_target": 140,
                "hypoglycemia": 70,
                "hyperglycemia": 250
            },
            "oxygen_saturation": {
                "normal_low": 95,
                "concerning": 92,
                "critical": 88
            },
            "temperature": {
                "normal_low": 36.1,
                "normal_high": 37.2,
                "fever_low": 37.3,
                "fever_high": 38.9,
                "high_fever": 39.0
            },
            "sleep_quality": {
                "poor": 60,
                "fair": 70,
                "good": 80,
                "excellent": 90
            }
        }
    
    def _initialize_device_simulators(self):
        """Initialize device simulators for demonstration"""
        demo_devices = [
            DeviceInfo(
                device_id="apple_watch_001",
                name="Apple Watch Series 9",
                type=DeviceType.SMARTWATCH,
                manufacturer="Apple",
                model="Series 9",
                firmware_version="10.1.1",
                battery_level=85,
                status=DeviceStatus.CONNECTED
            ),
            DeviceInfo(
                device_id="fitbit_charge_001",
                name="Fitbit Charge 5",
                type=DeviceType.FITNESS_TRACKER,
                manufacturer="Fitbit",
                model="Charge 5",
                firmware_version="1.174.47",
                battery_level=72,
                status=DeviceStatus.CONNECTED
            ),
            DeviceInfo(
                device_id="omron_bp_001",
                name="Omron HeartGuide",
                type=DeviceType.BLOOD_PRESSURE_MONITOR,
                manufacturer="Omron",
                model="HeartGuide",
                firmware_version="2.1.0",
                battery_level=45,
                status=DeviceStatus.CONNECTED
            ),
            DeviceInfo(
                device_id="freestyle_cgm_001",
                name="FreeStyle Libre 3",
                type=DeviceType.CONTINUOUS_GLUCOSE_MONITOR,
                manufacturer="Abbott",
                model="Libre 3",
                firmware_version="1.2.3",
                battery_level=None,  # Disposable sensor
                status=DeviceStatus.CONNECTED
            )
        ]
        
        for device in demo_devices:
            self.connected_devices[device.device_id] = device
            self.device_data[device.device_id] = []
    
    async def discover_devices(self, device_types: Optional[List[DeviceType]] = None) -> List[DeviceInfo]:
        """
        Discover available IoT and wearable devices
        """
        discovered_devices = []
        
        try:
            # Simulate device discovery process
            logger.info("🔍 Starting device discovery...")
            
            # Mock discovery for different device types
            discovery_results = await self._simulate_device_discovery(device_types)
            
            for device_info in discovery_results:
                discovered_devices.append(device_info)
                logger.info(f"📱 Discovered {device_info.name} ({device_info.type.value})")
            
            return discovered_devices
            
        except Exception as e:
            logger.error(f"❌ Device discovery failed: {e}")
            return []
    
    async def _simulate_device_discovery(self, device_types: Optional[List[DeviceType]] = None) -> List[DeviceInfo]:
        """Simulate device discovery for demo purposes"""
        # Simulate discovery delay
        await asyncio.sleep(2)
        
        mock_devices = [
            DeviceInfo(
                device_id="samsung_galaxy_watch_001",
                name="Samsung Galaxy Watch 6",
                type=DeviceType.SMARTWATCH,
                manufacturer="Samsung",
                model="Galaxy Watch 6",
                firmware_version="5.0.0.4",
                battery_level=91,
                status=DeviceStatus.DISCONNECTED
            ),
            DeviceInfo(
                device_id="withings_scale_001",
                name="Withings Body+",
                type=DeviceType.SMART_SCALE,
                manufacturer="Withings",
                model="Body+",
                firmware_version="2.1.1",
                battery_level=78,
                status=DeviceStatus.DISCONNECTED
            ),
            DeviceInfo(
                device_id="kardia_ecg_001",
                name="KardiaMobile 6L",
                type=DeviceType.ECG_MONITOR,
                manufacturer="AliveCor",
                model="KardiaMobile 6L",
                firmware_version="1.5.2",
                battery_level=34,
                status=DeviceStatus.DISCONNECTED
            )
        ]
        
        if device_types:
            mock_devices = [d for d in mock_devices if d.type in device_types]
        
        return mock_devices
    
    async def connect_device(self, device_id: str) -> Dict[str, Any]:
        """
        Connect to a specific IoT/wearable device
        """
        try:
            if device_id not in self.connected_devices:
                return {
                    "success": False,
                    "error": "Device not found",
                    "device_id": device_id
                }
            
            device = self.connected_devices[device_id]
            
            # Simulate connection process
            logger.info(f"🔗 Connecting to {device.name}...")
            await asyncio.sleep(1)
            
            # Update device status
            device.status = DeviceStatus.CONNECTED
            device.last_sync = datetime.now()
            
            # Start data collection for this device
            asyncio.create_task(self._start_device_data_collection(device_id))
            
            logger.info(f"✅ Connected to {device.name}")
            
            return {
                "success": True,
                "device_id": device_id,
                "device_name": device.name,
                "connection_time": datetime.now().isoformat(),
                "status": device.status.value
            }
            
        except Exception as e:
            logger.error(f"❌ Failed to connect to device {device_id}: {e}")
            return {
                "success": False,
                "error": str(e),
                "device_id": device_id
            }
    
    async def _start_device_data_collection(self, device_id: str):
        """Start collecting data from a connected device"""
        device = self.connected_devices[device_id]
        
        while device.status == DeviceStatus.CONNECTED:
            try:
                # Generate mock data based on device type
                metrics = await self._generate_mock_device_data(device)
                
                # Store metrics
                for metric in metrics:
                    self.device_data[device_id].append(metric)
                    
                    # Check for alerts
                    alert = self._check_health_alerts(metric)
                    if alert:
                        self.health_alerts.append(alert)
                        logger.warning(f"🚨 Health alert: {alert.message}")
                
                # Update last sync time
                device.last_sync = datetime.now()
                
                # Wait before next data collection
                await asyncio.sleep(30)  # Collect data every 30 seconds
                
            except Exception as e:
                logger.error(f"❌ Data collection error for {device_id}: {e}")
                device.status = DeviceStatus.ERROR
                break
    
    async def _generate_mock_device_data(self, device: DeviceInfo) -> List[HealthMetric]:
        """Generate realistic mock data for different device types"""
        metrics = []
        current_time = datetime.now()
        
        if device.type == DeviceType.SMARTWATCH:
            # Generate heart rate, steps, calories
            heart_rate = np.random.normal(75, 10)
            heart_rate = max(50, min(120, heart_rate))  # Clamp to realistic range
            
            metrics.extend([
                HealthMetric(
                    metric_id=str(uuid.uuid4()),
                    device_id=device.device_id,
                    timestamp=current_time,
                    metric_type="heart_rate",
                    value=round(heart_rate),
                    unit="bpm",
                    confidence=0.95,
                    metadata={"activity_level": "resting"}
                ),
                HealthMetric(
                    metric_id=str(uuid.uuid4()),
                    device_id=device.device_id,
                    timestamp=current_time,
                    metric_type="steps",
                    value=np.random.randint(0, 100),
                    unit="steps",
                    confidence=0.99
                ),
                HealthMetric(
                    metric_id=str(uuid.uuid4()),
                    device_id=device.device_id,
                    timestamp=current_time,
                    metric_type="calories_burned",
                    value=round(np.random.uniform(1, 5), 1),
                    unit="kcal",
                    confidence=0.85
                )
            ])
            
        elif device.type == DeviceType.BLOOD_PRESSURE_MONITOR:
            systolic = np.random.normal(120, 15)
            diastolic = np.random.normal(80, 10)
            
            metrics.append(
                HealthMetric(
                    metric_id=str(uuid.uuid4()),
                    device_id=device.device_id,
                    timestamp=current_time,
                    metric_type="blood_pressure",
                    value={
                        "systolic": round(max(90, min(180, systolic))),
                        "diastolic": round(max(60, min(120, diastolic)))
                    },
                    unit="mmHg",
                    confidence=0.92
                )
            )
            
        elif device.type == DeviceType.CONTINUOUS_GLUCOSE_MONITOR:
            glucose = np.random.normal(100, 20)
            glucose = max(70, min(200, glucose))
            
            metrics.append(
                HealthMetric(
                    metric_id=str(uuid.uuid4()),
                    device_id=device.device_id,
                    timestamp=current_time,
                    metric_type="blood_glucose",
                    value=round(glucose),
                    unit="mg/dL",
                    confidence=0.94,
                    metadata={"trend": "stable"}
                )
            )
            
        elif device.type == DeviceType.FITNESS_TRACKER:
            metrics.extend([
                HealthMetric(
                    metric_id=str(uuid.uuid4()),
                    device_id=device.device_id,
                    timestamp=current_time,
                    metric_type="sleep_quality",
                    value=round(np.random.uniform(70, 95)),
                    unit="score",
                    confidence=0.88
                ),
                HealthMetric(
                    metric_id=str(uuid.uuid4()),
                    device_id=device.device_id,
                    timestamp=current_time,
                    metric_type="stress_level",
                    value=round(np.random.uniform(20, 80)),
                    unit="score",
                    confidence=0.75
                )
            ])
        
        return metrics
    
    def _check_health_alerts(self, metric: HealthMetric) -> Optional[HealthAlert]:
        """Check if a health metric triggers an alert"""
        thresholds = self.alert_thresholds.get(metric.metric_type)
        if not thresholds:
            return None
        
        alert_conditions = []
        severity = "low"
        
        if metric.metric_type == "heart_rate":
            if isinstance(metric.value, (int, float)):
                if metric.value < thresholds["critical_low"] or metric.value > thresholds["critical_high"]:
                    severity = "critical"
                    alert_conditions.append(f"Critical heart rate: {metric.value} bpm")
                elif metric.value < thresholds["resting_low"] or metric.value > thresholds["resting_high"]:
                    severity = "medium"
                    alert_conditions.append(f"Abnormal heart rate: {metric.value} bpm")
                    
        elif metric.metric_type == "blood_pressure" and isinstance(metric.value, dict):
            systolic = metric.value.get("systolic", 0)
            diastolic = metric.value.get("diastolic", 0)
            
            if systolic > thresholds["systolic_critical"] or diastolic > thresholds["diastolic_critical"]:
                severity = "critical"
                alert_conditions.append(f"Critical blood pressure: {systolic}/{diastolic} mmHg")
            elif systolic > thresholds["systolic_high"] or diastolic > thresholds["diastolic_high"]:
                severity = "medium"
                alert_conditions.append(f"High blood pressure: {systolic}/{diastolic} mmHg")
                
        elif metric.metric_type == "blood_glucose":
            if isinstance(metric.value, (int, float)):
                if metric.value < thresholds["hypoglycemia"]:
                    severity = "high"
                    alert_conditions.append(f"Hypoglycemia detected: {metric.value} mg/dL")
                elif metric.value > thresholds["hyperglycemia"]:
                    severity = "high"
                    alert_conditions.append(f"Hyperglycemia detected: {metric.value} mg/dL")
        
        if alert_conditions:
            recommendations = self._generate_health_recommendations(metric.metric_type, severity, metric.value)
            
            return HealthAlert(
                alert_id=str(uuid.uuid4()),
                device_id=metric.device_id,
                timestamp=metric.timestamp,
                severity=severity,
                metric_type=metric.metric_type,
                message=alert_conditions[0],
                value=metric.value,
                threshold=thresholds,
                recommendations=recommendations,
                requires_immediate_attention=(severity in ["high", "critical"])
            )
        
        return None
    
    def _generate_health_recommendations(self, metric_type: str, severity: str, value: Any) -> List[str]:
        """Generate health recommendations based on alerts"""
        recommendations = []
        
        if metric_type == "heart_rate":
            if severity == "critical":
                recommendations.extend([
                    "Seek immediate medical attention",
                    "Call emergency services if experiencing chest pain",
                    "Stop all physical activity immediately"
                ])
            elif severity == "medium":
                recommendations.extend([
                    "Monitor heart rate closely",
                    "Consider consulting with healthcare provider",
                    "Review current medications with doctor"
                ])
                
        elif metric_type == "blood_pressure":
            if severity == "critical":
                recommendations.extend([
                    "Seek emergency medical care immediately",
                    "Do not drive yourself to hospital",
                    "Take prescribed emergency medication if available"
                ])
            elif severity == "medium":
                recommendations.extend([
                    "Schedule appointment with healthcare provider",
                    "Monitor blood pressure daily",
                    "Review diet and reduce sodium intake"
                ])
                
        elif metric_type == "blood_glucose":
            if severity == "high":
                if isinstance(value, (int, float)) and value < 70:
                    recommendations.extend([
                        "Consume 15g of fast-acting carbohydrates immediately",
                        "Recheck glucose in 15 minutes",
                        "Contact healthcare provider if levels don't improve"
                    ])
                else:
                    recommendations.extend([
                        "Check ketones if glucose > 250 mg/dL",
                        "Increase fluid intake",
                        "Contact healthcare provider for medication adjustment"
                    ])
        
        return recommendations
    
    async def get_device_data(
        self, 
        device_id: str, 
        metric_types: Optional[List[str]] = None,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
        limit: int = 100
    ) -> Dict[str, Any]:
        """
        Retrieve health data from a specific device
        """
        try:
            if device_id not in self.device_data:
                return {
                    "success": False,
                    "error": "Device not found or no data available",
                    "device_id": device_id
                }
            
            device_metrics = self.device_data[device_id]
            
            # Filter by time range
            if start_time or end_time:
                filtered_metrics = []
                for metric in device_metrics:
                    if start_time and metric.timestamp < start_time:
                        continue
                    if end_time and metric.timestamp > end_time:
                        continue
                    filtered_metrics.append(metric)
                device_metrics = filtered_metrics
            
            # Filter by metric types
            if metric_types:
                device_metrics = [m for m in device_metrics if m.metric_type in metric_types]
            
            # Apply limit
            device_metrics = device_metrics[-limit:] if len(device_metrics) > limit else device_metrics
            
            # Organize data by metric type
            organized_data = {}
            for metric in device_metrics:
                if metric.metric_type not in organized_data:
                    organized_data[metric.metric_type] = []
                
                organized_data[metric.metric_type].append({
                    "timestamp": metric.timestamp.isoformat(),
                    "value": metric.value,
                    "unit": metric.unit,
                    "confidence": metric.confidence,
                    "metadata": metric.metadata
                })
            
            # Generate analytics
            analytics = self._generate_health_analytics(device_metrics)
            
            return {
                "success": True,
                "device_id": device_id,
                "device_name": self.connected_devices[device_id].name,
                "data_points": len(device_metrics),
                "metrics": organized_data,
                "analytics": analytics,
                "last_updated": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"❌ Failed to retrieve device data: {e}")
            return {
                "success": False,
                "error": str(e),
                "device_id": device_id
            }
    
    def _generate_health_analytics(self, metrics: List[HealthMetric]) -> Dict[str, Any]:
        """Generate analytics and insights from health metrics"""
        analytics = {
            "summary": {},
            "trends": {},
            "insights": [],
            "risk_factors": []
        }
        
        # Group metrics by type
        metric_groups = {}
        for metric in metrics:
            if metric.metric_type not in metric_groups:
                metric_groups[metric.metric_type] = []
            metric_groups[metric.metric_type].append(metric)
        
        # Generate analytics for each metric type
        for metric_type, metric_list in metric_groups.items():
            if not metric_list:
                continue
                
            values = []
            timestamps = []
            
            for metric in metric_list:
                if isinstance(metric.value, (int, float)):
                    values.append(metric.value)
                    timestamps.append(metric.timestamp)
                elif isinstance(metric.value, dict) and metric_type == "blood_pressure":
                    # Handle blood pressure specially
                    if "systolic" in metric.value:
                        values.append(metric.value["systolic"])
                        timestamps.append(metric.timestamp)
            
            if values:
                analytics["summary"][metric_type] = {
                    "latest_value": values[-1] if values else None,
                    "average": round(np.mean(values), 2),
                    "min": min(values),
                    "max": max(values),
                    "std_dev": round(np.std(values), 2),
                    "data_points": len(values)
                }
                
                # Trend analysis
                if len(values) > 1:
                    trend_slope = np.polyfit(range(len(values)), values, 1)[0]
                    analytics["trends"][metric_type] = {
                        "direction": "increasing" if trend_slope > 0 else "decreasing" if trend_slope < 0 else "stable",
                        "slope": round(trend_slope, 4),
                        "correlation": "strong" if abs(trend_slope) > 0.5 else "moderate" if abs(trend_slope) > 0.2 else "weak"
                    }
        
        # Generate health insights
        analytics["insights"] = self._generate_health_insights(analytics["summary"], analytics["trends"])
        
        return analytics
    
    def _generate_health_insights(self, summary: Dict, trends: Dict) -> List[str]:
        """Generate actionable health insights"""
        insights = []
        
        # Heart rate insights
        if "heart_rate" in summary:
            hr_data = summary["heart_rate"]
            avg_hr = hr_data["average"]
            
            if avg_hr < 60:
                insights.append("Your average heart rate suggests good cardiovascular fitness")
            elif avg_hr > 90:
                insights.append("Consider monitoring stress levels - elevated resting heart rate detected")
            
            if "heart_rate" in trends:
                hr_trend = trends["heart_rate"]
                if hr_trend["direction"] == "increasing":
                    insights.append("Heart rate trend is increasing - consider reviewing activity levels")
        
        # Blood pressure insights
        if "blood_pressure" in summary:
            bp_data = summary["blood_pressure"]
            avg_systolic = bp_data["average"]
            
            if avg_systolic > 130:
                insights.append("Blood pressure readings suggest monitoring and lifestyle adjustments may be beneficial")
            elif avg_systolic < 110:
                insights.append("Blood pressure readings are in healthy range")
        
        # Blood glucose insights
        if "blood_glucose" in summary:
            glucose_data = summary["blood_glucose"]
            avg_glucose = glucose_data["average"]
            
            if avg_glucose > 140:
                insights.append("Blood glucose levels may need attention - consult healthcare provider")
            elif 100 <= avg_glucose <= 125:
                insights.append("Blood glucose in pre-diabetic range - consider lifestyle modifications")
        
        return insights
    
    async def get_health_alerts(
        self, 
        device_id: Optional[str] = None,
        severity: Optional[str] = None,
        limit: int = 50
    ) -> Dict[str, Any]:
        """
        Retrieve health alerts from connected devices
        """
        try:
            filtered_alerts = self.health_alerts
            
            # Filter by device
            if device_id:
                filtered_alerts = [a for a in filtered_alerts if a.device_id == device_id]
            
            # Filter by severity
            if severity:
                filtered_alerts = [a for a in filtered_alerts if a.severity == severity]
            
            # Sort by timestamp (most recent first) and apply limit
            filtered_alerts = sorted(filtered_alerts, key=lambda x: x.timestamp, reverse=True)[:limit]
            
            # Convert to dict format
            alerts_data = []
            for alert in filtered_alerts:
                device_name = self.connected_devices.get(alert.device_id, {}).name if alert.device_id in self.connected_devices else "Unknown Device"
                
                alerts_data.append({
                    "alert_id": alert.alert_id,
                    "device_id": alert.device_id,
                    "device_name": device_name,
                    "timestamp": alert.timestamp.isoformat(),
                    "severity": alert.severity,
                    "metric_type": alert.metric_type,
                    "message": alert.message,
                    "value": alert.value,
                    "recommendations": alert.recommendations,
                    "requires_immediate_attention": alert.requires_immediate_attention
                })
            
            return {
                "success": True,
                "total_alerts": len(alerts_data),
                "alerts": alerts_data,
                "summary": {
                    "critical": len([a for a in filtered_alerts if a.severity == "critical"]),
                    "high": len([a for a in filtered_alerts if a.severity == "high"]),
                    "medium": len([a for a in filtered_alerts if a.severity == "medium"]),
                    "low": len([a for a in filtered_alerts if a.severity == "low"])
                }
            }
            
        except Exception as e:
            logger.error(f"❌ Failed to retrieve health alerts: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    async def get_connected_devices(self) -> Dict[str, Any]:
        """
        Get list of all connected devices and their status
        """
        try:
            devices_info = []
            
            for device_id, device in self.connected_devices.items():
                data_points = len(self.device_data.get(device_id, []))
                recent_alerts = len([a for a in self.health_alerts if a.device_id == device_id and 
                                   a.timestamp > datetime.now() - timedelta(hours=24)])
                
                devices_info.append({
                    "device_id": device.device_id,
                    "name": device.name,
                    "type": device.type.value,
                    "manufacturer": device.manufacturer,
                    "model": device.model,
                    "firmware_version": device.firmware_version,
                    "battery_level": device.battery_level,
                    "status": device.status.value,
                    "last_sync": device.last_sync.isoformat() if device.last_sync else None,
                    "data_points_today": data_points,
                    "recent_alerts": recent_alerts
                })
            
            return {
                "success": True,
                "total_devices": len(devices_info),
                "connected_devices": len([d for d in devices_info if d["status"] == "connected"]),
                "devices": devices_info
            }
            
        except Exception as e:
            logger.error(f"❌ Failed to get device list: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    async def sync_device_data(self, device_id: str) -> Dict[str, Any]:
        """
        Manually sync data from a specific device
        """
        try:
            if device_id not in self.connected_devices:
                return {
                    "success": False,
                    "error": "Device not found",
                    "device_id": device_id
                }
            
            device = self.connected_devices[device_id]
            device.status = DeviceStatus.SYNCING
            
            logger.info(f"🔄 Syncing data from {device.name}...")
            
            # Simulate sync process
            await asyncio.sleep(2)
            
            # Generate batch of historical data
            sync_metrics = []
            for i in range(10):  # Sync last 10 readings
                timestamp = datetime.now() - timedelta(minutes=i * 5)
                metrics = await self._generate_mock_device_data(device)
                
                for metric in metrics:
                    metric.timestamp = timestamp
                    sync_metrics.append(metric)
            
            # Add synced data
            self.device_data[device_id].extend(sync_metrics)
            
            # Update device status
            device.status = DeviceStatus.CONNECTED
            device.last_sync = datetime.now()
            
            logger.info(f"✅ Synced {len(sync_metrics)} data points from {device.name}")
            
            return {
                "success": True,
                "device_id": device_id,
                "device_name": device.name,
                "synced_data_points": len(sync_metrics),
                "last_sync": device.last_sync.isoformat(),
                "status": device.status.value
            }
            
        except Exception as e:
            logger.error(f"❌ Failed to sync device data: {e}")
            return {
                "success": False,
                "error": str(e),
                "device_id": device_id
            }
    
    async def generate_health_report(
        self, 
        patient_id: str,
        time_period: str = "week",  # day, week, month, year
        include_devices: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Generate comprehensive health report from IoT/wearable data
        """
        try:
            # Determine time range
            end_time = datetime.now()
            if time_period == "day":
                start_time = end_time - timedelta(days=1)
            elif time_period == "week":
                start_time = end_time - timedelta(weeks=1)
            elif time_period == "month":
                start_time = end_time - timedelta(days=30)
            elif time_period == "year":
                start_time = end_time - timedelta(days=365)
            else:
                start_time = end_time - timedelta(weeks=1)
            
            # Collect data from specified devices
            devices_to_include = include_devices or list(self.connected_devices.keys())
            
            report_data = {
                "patient_id": patient_id,
                "report_period": time_period,
                "start_date": start_time.isoformat(),
                "end_date": end_time.isoformat(),
                "devices_included": [],
                "health_metrics": {},
                "alerts_summary": {},
                "insights": [],
                "recommendations": [],
                "risk_assessment": {}
            }
            
            all_metrics = []
            
            for device_id in devices_to_include:
                if device_id not in self.connected_devices:
                    continue
                
                device = self.connected_devices[device_id]
                device_data = await self.get_device_data(
                    device_id=device_id,
                    start_time=start_time,
                    end_time=end_time,
                    limit=1000
                )
                
                if device_data["success"]:
                    report_data["devices_included"].append({
                        "device_id": device_id,
                        "device_name": device.name,
                        "device_type": device.type.value,
                        "data_points": device_data["data_points"]
                    })
                    
                    # Merge metrics
                    for metric_type, metrics in device_data["metrics"].items():
                        if metric_type not in report_data["health_metrics"]:
                            report_data["health_metrics"][metric_type] = []
                        report_data["health_metrics"][metric_type].extend(metrics)
                    
                    # Collect all metrics for comprehensive analysis
                    if device_id in self.device_data:
                        device_metrics = [
                            m for m in self.device_data[device_id]
                            if start_time <= m.timestamp <= end_time
                        ]
                        all_metrics.extend(device_metrics)
            
            # Generate comprehensive analytics
            if all_metrics:
                comprehensive_analytics = self._generate_health_analytics(all_metrics)
                report_data["insights"] = comprehensive_analytics["insights"]
                
                # Generate health recommendations
                report_data["recommendations"] = self._generate_comprehensive_recommendations(
                    comprehensive_analytics["summary"],
                    comprehensive_analytics["trends"]
                )
                
                # Risk assessment
                report_data["risk_assessment"] = self._assess_health_risks(comprehensive_analytics["summary"])
            
            # Alerts summary
            period_alerts = [
                a for a in self.health_alerts
                if start_time <= a.timestamp <= end_time and
                (not include_devices or a.device_id in include_devices)
            ]
            
            report_data["alerts_summary"] = {
                "total_alerts": len(period_alerts),
                "critical": len([a for a in period_alerts if a.severity == "critical"]),
                "high": len([a for a in period_alerts if a.severity == "high"]),
                "medium": len([a for a in period_alerts if a.severity == "medium"]),
                "low": len([a for a in period_alerts if a.severity == "low"])
            }
            
            return {
                "success": True,
                "report": report_data,
                "generated_at": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"❌ Failed to generate health report: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def _generate_comprehensive_recommendations(self, summary: Dict, trends: Dict) -> List[str]:
        """Generate comprehensive health recommendations"""
        recommendations = []
        
        # Cardiovascular recommendations
        if "heart_rate" in summary:
            hr_avg = summary["heart_rate"]["average"]
            if hr_avg > 85:
                recommendations.append("Consider stress management techniques and regular cardio exercise")
            elif hr_avg < 55:
                recommendations.append("Excellent cardiovascular fitness - maintain current activity level")
        
        # Activity recommendations
        if "steps" in summary:
            steps_avg = summary["steps"]["average"] * 48  # Approximate daily steps
            if steps_avg < 8000:
                recommendations.append("Aim for at least 8,000-10,000 steps daily for optimal health")
            elif steps_avg > 12000:
                recommendations.append("Great activity level - you're exceeding recommended daily steps")
        
        # Sleep recommendations
        if "sleep_quality" in summary:
            sleep_avg = summary["sleep_quality"]["average"]
            if sleep_avg < 70:
                recommendations.append("Focus on sleep hygiene - aim for 7-9 hours of quality sleep")
            elif sleep_avg > 85:
                recommendations.append("Excellent sleep quality - maintain current sleep habits")
        
        return recommendations
    
    def _assess_health_risks(self, summary: Dict) -> Dict[str, Any]:
        """Assess health risks based on collected data"""
        risk_assessment = {
            "cardiovascular_risk": "low",
            "diabetes_risk": "low",
            "hypertension_risk": "low",
            "overall_risk": "low",
            "risk_factors": []
        }
        
        # Cardiovascular risk assessment
        if "heart_rate" in summary and summary["heart_rate"]["average"] > 90:
            risk_assessment["cardiovascular_risk"] = "moderate"
            risk_assessment["risk_factors"].append("Elevated resting heart rate")
        
        # Diabetes risk assessment
        if "blood_glucose" in summary:
            avg_glucose = summary["blood_glucose"]["average"]
            if avg_glucose > 125:
                risk_assessment["diabetes_risk"] = "high"
                risk_assessment["risk_factors"].append("Elevated blood glucose levels")
            elif avg_glucose > 100:
                risk_assessment["diabetes_risk"] = "moderate"
                risk_assessment["risk_factors"].append("Pre-diabetic glucose levels")
        
        # Hypertension risk assessment
        if "blood_pressure" in summary and summary["blood_pressure"]["average"] > 130:
            risk_assessment["hypertension_risk"] = "moderate"
            risk_assessment["risk_factors"].append("Elevated blood pressure readings")
        
        # Overall risk calculation
        risk_scores = {
            "low": 1,
            "moderate": 2,
            "high": 3
        }
        
        total_risk = sum([
            risk_scores[risk_assessment["cardiovascular_risk"]],
            risk_scores[risk_assessment["diabetes_risk"]],
            risk_scores[risk_assessment["hypertension_risk"]]
        ])
        
        if total_risk >= 7:
            risk_assessment["overall_risk"] = "high"
        elif total_risk >= 5:
            risk_assessment["overall_risk"] = "moderate"
        else:
            risk_assessment["overall_risk"] = "low"
        
        return risk_assessment 