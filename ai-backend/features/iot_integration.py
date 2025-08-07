"""
IoT and Wearable Device Integration
Connects with smart medical devices, wearables, and home monitoring systems for real-time health data.
"""

import asyncio
import logging
import json
from typing import Dict, List, Any, Optional, Callable
from datetime import datetime, timedelta
from dataclasses import dataclass
import aiohttp
import asyncio_mqtt as aiomqtt
from pydantic import BaseModel

logger = logging.getLogger(__name__)

@dataclass
class DeviceData:
    """Device data structure"""
    device_id: str
    device_type: str
    patient_id: str
    data_type: str
    value: Any
    unit: str
    timestamp: datetime
    quality: float
    location: Optional[str] = None

@dataclass
class DeviceConfig:
    """Device configuration"""
    device_id: str
    device_type: str
    patient_id: str
    sampling_rate: int
    enabled: bool
    alerts_enabled: bool
    threshold_min: Optional[float] = None
    threshold_max: Optional[float] = None

class IoTIntegration:
    """IoT and wearable device integration system"""
    
    def __init__(self):
        self.devices = {}
        self.data_streams = {}
        self.alert_handlers = {}
        self.device_configs = {}
        self.mqtt_client = None
        self.websocket_connections = {}
        self.initialize_device_types()
    
    def initialize_device_types(self):
        """Initialize supported device types"""
        self.supported_devices = {
            "smartwatch": {
                "data_types": ["heart_rate", "steps", "sleep", "activity", "gps"],
                "sampling_rate": 60,  # seconds
                "protocol": "bluetooth"
            },
            "blood_pressure_monitor": {
                "data_types": ["systolic", "diastolic", "pulse"],
                "sampling_rate": 300,  # 5 minutes
                "protocol": "bluetooth"
            },
            "glucose_monitor": {
                "data_types": ["glucose_level", "trend"],
                "sampling_rate": 900,  # 15 minutes
                "protocol": "bluetooth"
            },
            "pulse_oximeter": {
                "data_types": ["oxygen_saturation", "heart_rate"],
                "sampling_rate": 30,  # 30 seconds
                "protocol": "bluetooth"
            },
            "smart_scale": {
                "data_types": ["weight", "body_fat", "muscle_mass", "bmi"],
                "sampling_rate": 86400,  # daily
                "protocol": "wifi"
            },
            "sleep_tracker": {
                "data_types": ["sleep_duration", "sleep_quality", "sleep_stages"],
                "sampling_rate": 3600,  # hourly
                "protocol": "bluetooth"
            },
            "activity_tracker": {
                "data_types": ["steps", "calories", "distance", "active_minutes"],
                "sampling_rate": 300,  # 5 minutes
                "protocol": "bluetooth"
            },
            "smart_thermometer": {
                "data_types": ["temperature", "fever_alert"],
                "sampling_rate": 1800,  # 30 minutes
                "protocol": "bluetooth"
            },
            "ecg_monitor": {
                "data_types": ["ecg_waveform", "heart_rate", "rhythm_analysis"],
                "sampling_rate": 1,  # 1 second
                "protocol": "bluetooth"
            },
            "inhaler_tracker": {
                "data_types": ["usage_count", "last_used", "adherence"],
                "sampling_rate": 3600,  # hourly
                "protocol": "bluetooth"
            }
        }
    
    async def connect_device(
        self,
        device_id: str,
        device_type: str,
        patient_id: str,
        connection_params: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Connect a new IoT device"""
        
        try:
            # Validate device type
            if device_type not in self.supported_devices:
                raise ValueError(f"Unsupported device type: {device_type}")
            
            # Create device configuration
            device_config = DeviceConfig(
                device_id=device_id,
                device_type=device_type,
                patient_id=patient_id,
                sampling_rate=self.supported_devices[device_type]["sampling_rate"],
                enabled=True,
                alerts_enabled=True
            )
            
            # Store device config
            self.device_configs[device_id] = device_config
            
            # Initialize data stream
            self.data_streams[device_id] = []
            
            # Connect based on protocol
            protocol = self.supported_devices[device_type]["protocol"]
            
            if protocol == "bluetooth":
                await self._connect_bluetooth_device(device_id, connection_params)
            elif protocol == "wifi":
                await self._connect_wifi_device(device_id, connection_params)
            elif protocol == "mqtt":
                await self._connect_mqtt_device(device_id, connection_params)
            
            # Start data collection
            await self._start_data_collection(device_id)
            
            logger.info(f"Device {device_id} connected successfully")
            
            return {
                "device_id": device_id,
                "status": "connected",
                "device_type": device_type,
                "patient_id": patient_id,
                "sampling_rate": device_config.sampling_rate,
                "data_types": self.supported_devices[device_type]["data_types"]
            }
            
        except Exception as e:
            logger.error(f"Failed to connect device {device_id}: {e}")
            return {"error": str(e)}
    
    async def disconnect_device(self, device_id: str) -> Dict[str, Any]:
        """Disconnect an IoT device"""
        
        try:
            if device_id not in self.device_configs:
                raise ValueError(f"Device {device_id} not found")
            
            # Stop data collection
            await self._stop_data_collection(device_id)
            
            # Disconnect device
            if device_id in self.devices:
                await self._disconnect_device_protocol(device_id)
            
            # Update config
            self.device_configs[device_id].enabled = False
            
            return {
                "device_id": device_id,
                "status": "disconnected",
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Failed to disconnect device {device_id}: {e}")
            return {"error": str(e)}
    
    async def get_device_data(
        self,
        device_id: str,
        data_type: Optional[str] = None,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
        limit: int = 100
    ) -> Dict[str, Any]:
        """Get data from a specific device"""
        
        try:
            if device_id not in self.data_streams:
                raise ValueError(f"Device {device_id} not found")
            
            data_stream = self.data_streams[device_id]
            
            # Apply filters
            filtered_data = []
            for data_point in data_stream:
                # Time filter
                if start_time and data_point.timestamp < start_time:
                    continue
                if end_time and data_point.timestamp > end_time:
                    continue
                
                # Data type filter
                if data_type and data_point.data_type != data_type:
                    continue
                
                filtered_data.append({
                    "timestamp": data_point.timestamp.isoformat(),
                    "data_type": data_point.data_type,
                    "value": data_point.value,
                    "unit": data_point.unit,
                    "quality": data_point.quality,
                    "location": data_point.location
                })
            
            # Apply limit
            filtered_data = filtered_data[-limit:]
            
            return {
                "device_id": device_id,
                "data": filtered_data,
                "total_points": len(filtered_data),
                "data_types": list(set(d["data_type"] for d in filtered_data))
            }
            
        except Exception as e:
            logger.error(f"Failed to get device data: {e}")
            return {"error": str(e)}
    
    async def get_patient_devices(self, patient_id: str) -> Dict[str, Any]:
        """Get all devices for a patient"""
        
        try:
            patient_devices = []
            
            for device_id, config in self.device_configs.items():
                if config.patient_id == patient_id:
                    device_info = {
                        "device_id": device_id,
                        "device_type": config.device_type,
                        "enabled": config.enabled,
                        "alerts_enabled": config.alerts_enabled,
                        "sampling_rate": config.sampling_rate,
                        "data_types": self.supported_devices[config.device_type]["data_types"],
                        "last_data": await self._get_last_data_point(device_id)
                    }
                    patient_devices.append(device_info)
            
            return {
                "patient_id": patient_id,
                "devices": patient_devices,
                "total_devices": len(patient_devices)
            }
            
        except Exception as e:
            logger.error(f"Failed to get patient devices: {e}")
            return {"error": str(e)}
    
    async def set_device_alerts(
        self,
        device_id: str,
        data_type: str,
        threshold_min: Optional[float] = None,
        threshold_max: Optional[float] = None,
        alert_handler: Optional[Callable] = None
    ) -> Dict[str, Any]:
        """Set up alerts for device data"""
        
        try:
            if device_id not in self.device_configs:
                raise ValueError(f"Device {device_id} not found")
            
            config = self.device_configs[device_id]
            config.threshold_min = threshold_min
            config.threshold_max = threshold_max
            
            # Store alert handler
            alert_key = f"{device_id}:{data_type}"
            if alert_handler:
                self.alert_handlers[alert_key] = alert_handler
            
            return {
                "device_id": device_id,
                "data_type": data_type,
                "threshold_min": threshold_min,
                "threshold_max": threshold_max,
                "alerts_enabled": True
            }
            
        except Exception as e:
            logger.error(f"Failed to set device alerts: {e}")
            return {"error": str(e)}
    
    async def process_device_data(self, device_data: DeviceData) -> Dict[str, Any]:
        """Process incoming device data"""
        
        try:
            # Validate data quality
            if device_data.quality < 0.5:
                logger.warning(f"Low quality data from device {device_data.device_id}")
            
            # Store data
            if device_data.device_id in self.data_streams:
                self.data_streams[device_data.device_id].append(device_data)
                
                # Keep only recent data (last 24 hours)
                cutoff_time = datetime.now() - timedelta(hours=24)
                self.data_streams[device_data.device_id] = [
                    d for d in self.data_streams[device_data.device_id]
                    if d.timestamp > cutoff_time
                ]
            
            # Check alerts
            await self._check_alerts(device_data)
            
            # Analyze trends
            trends = await self._analyze_data_trends(device_data)
            
            # Generate insights
            insights = await self._generate_insights(device_data, trends)
            
            return {
                "processed": True,
                "data_quality": device_data.quality,
                "trends": trends,
                "insights": insights,
                "alerts_triggered": await self._get_triggered_alerts(device_data)
            }
            
        except Exception as e:
            logger.error(f"Failed to process device data: {e}")
            return {"error": str(e)}
    
    async def get_health_summary(
        self,
        patient_id: str,
        time_range_hours: int = 24
    ) -> Dict[str, Any]:
        """Get health summary from all patient devices"""
        
        try:
            patient_devices = await self.get_patient_devices(patient_id)
            
            health_summary = {
                "patient_id": patient_id,
                "time_range_hours": time_range_hours,
                "devices_active": 0,
                "vital_signs": {},
                "activity_summary": {},
                "alerts": [],
                "recommendations": []
            }
            
            for device_info in patient_devices["devices"]:
                if device_info["enabled"]:
                    health_summary["devices_active"] += 1
                    
                    # Get device data
                    device_data = await self.get_device_data(
                        device_info["device_id"],
                        start_time=datetime.now() - timedelta(hours=time_range_hours)
                    )
                    
                    if "error" not in device_data:
                        # Process vital signs
                        await self._process_vital_signs(device_data, health_summary)
                        
                        # Process activity data
                        await self._process_activity_data(device_data, health_summary)
            
            # Generate recommendations
            health_summary["recommendations"] = await self._generate_health_recommendations(
                health_summary
            )
            
            return health_summary
            
        except Exception as e:
            logger.error(f"Failed to get health summary: {e}")
            return {"error": str(e)}
    
    async def _connect_bluetooth_device(self, device_id: str, connection_params: Dict[str, Any]):
        """Connect to Bluetooth device"""
        # Simplified Bluetooth connection
        logger.info(f"Connecting to Bluetooth device {device_id}")
        self.devices[device_id] = {"protocol": "bluetooth", "connected": True}
    
    async def _connect_wifi_device(self, device_id: str, connection_params: Dict[str, Any]):
        """Connect to WiFi device"""
        # Simplified WiFi connection
        logger.info(f"Connecting to WiFi device {device_id}")
        self.devices[device_id] = {"protocol": "wifi", "connected": True}
    
    async def _connect_mqtt_device(self, device_id: str, connection_params: Dict[str, Any]):
        """Connect to MQTT device"""
        # Simplified MQTT connection
        logger.info(f"Connecting to MQTT device {device_id}")
        self.devices[device_id] = {"protocol": "mqtt", "connected": True}
    
    async def _disconnect_device_protocol(self, device_id: str):
        """Disconnect device based on protocol"""
        if device_id in self.devices:
            protocol = self.devices[device_id]["protocol"]
            logger.info(f"Disconnecting {protocol} device {device_id}")
            del self.devices[device_id]
    
    async def _start_data_collection(self, device_id: str):
        """Start data collection for device"""
        config = self.device_configs[device_id]
        logger.info(f"Started data collection for device {device_id} at {config.sampling_rate}s intervals")
    
    async def _stop_data_collection(self, device_id: str):
        """Stop data collection for device"""
        logger.info(f"Stopped data collection for device {device_id}")
    
    async def _get_last_data_point(self, device_id: str) -> Optional[Dict[str, Any]]:
        """Get the last data point from device"""
        if device_id in self.data_streams and self.data_streams[device_id]:
            last_data = self.data_streams[device_id][-1]
            return {
                "timestamp": last_data.timestamp.isoformat(),
                "data_type": last_data.data_type,
                "value": last_data.value,
                "unit": last_data.unit
            }
        return None
    
    async def _check_alerts(self, device_data: DeviceData):
        """Check if data triggers any alerts"""
        device_id = device_data.device_id
        data_type = device_data.data_type
        
        if device_id not in self.device_configs:
            return
        
        config = self.device_configs[device_id]
        
        # Check thresholds
        if config.threshold_min is not None and device_data.value < config.threshold_min:
            await self._trigger_alert(device_data, "below_minimum", config.threshold_min)
        
        if config.threshold_max is not None and device_data.value > config.threshold_max:
            await self._trigger_alert(device_data, "above_maximum", config.threshold_max)
    
    async def _trigger_alert(self, device_data: DeviceData, alert_type: str, threshold: float):
        """Trigger an alert"""
        alert = {
            "device_id": device_data.device_id,
            "patient_id": device_data.patient_id,
            "alert_type": alert_type,
            "data_type": device_data.data_type,
            "value": device_data.value,
            "threshold": threshold,
            "timestamp": device_data.timestamp.isoformat(),
            "severity": "high" if abs(device_data.value - threshold) > threshold * 0.2 else "medium"
        }
        
        logger.warning(f"Alert triggered: {alert}")
        
        # Call alert handler if exists
        alert_key = f"{device_data.device_id}:{device_data.data_type}"
        if alert_key in self.alert_handlers:
            await self.alert_handlers[alert_key](alert)
    
    async def _analyze_data_trends(self, device_data: DeviceData) -> Dict[str, Any]:
        """Analyze data trends"""
        device_id = device_data.device_id
        
        if device_id not in self.data_streams:
            return {}
        
        # Get recent data for trend analysis
        recent_data = [
            d for d in self.data_streams[device_id]
            if d.data_type == device_data.data_type
            and d.timestamp > datetime.now() - timedelta(hours=6)
        ]
        
        if len(recent_data) < 3:
            return {}
        
        values = [d.value for d in recent_data]
        
        # Calculate trend
        if len(values) >= 2:
            trend = (values[-1] - values[0]) / len(values)
            trend_direction = "increasing" if trend > 0 else "decreasing" if trend < 0 else "stable"
        else:
            trend = 0
            trend_direction = "stable"
        
        return {
            "trend": trend,
            "trend_direction": trend_direction,
            "data_points": len(recent_data),
            "time_range_hours": 6
        }
    
    async def _generate_insights(self, device_data: DeviceData, trends: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate insights from device data"""
        insights = []
        
        # Example insights based on device type and data
        if device_data.device_type == "smartwatch" and device_data.data_type == "heart_rate":
            if device_data.value > 100:
                insights.append({
                    "type": "elevated_heart_rate",
                    "severity": "medium",
                    "description": "Heart rate is elevated above normal range",
                    "recommendation": "Consider stress management or consult healthcare provider"
                })
        
        elif device_data.device_type == "glucose_monitor" and device_data.data_type == "glucose_level":
            if device_data.value > 180:
                insights.append({
                    "type": "high_glucose",
                    "severity": "high",
                    "description": "Glucose level is high",
                    "recommendation": "Check insulin levels and diet"
                })
        
        return insights
    
    async def _get_triggered_alerts(self, device_data: DeviceData) -> List[Dict[str, Any]]:
        """Get alerts triggered by device data"""
        # This would return actual triggered alerts
        return []
    
    async def _process_vital_signs(self, device_data: Dict[str, Any], health_summary: Dict[str, Any]):
        """Process vital signs data"""
        vital_signs = ["heart_rate", "blood_pressure", "temperature", "oxygen_saturation"]
        
        for data_point in device_data.get("data", []):
            if data_point["data_type"] in vital_signs:
                if data_point["data_type"] not in health_summary["vital_signs"]:
                    health_summary["vital_signs"][data_point["data_type"]] = []
                
                health_summary["vital_signs"][data_point["data_type"]].append({
                    "value": data_point["value"],
                    "unit": data_point["unit"],
                    "timestamp": data_point["timestamp"]
                })
    
    async def _process_activity_data(self, device_data: Dict[str, Any], health_summary: Dict[str, Any]):
        """Process activity data"""
        activity_types = ["steps", "calories", "distance", "active_minutes"]
        
        for data_point in device_data.get("data", []):
            if data_point["data_type"] in activity_types:
                if data_point["data_type"] not in health_summary["activity_summary"]:
                    health_summary["activity_summary"][data_point["data_type"]] = 0
                
                health_summary["activity_summary"][data_point["data_type"]] += data_point["value"]
    
    async def _generate_health_recommendations(self, health_summary: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate health recommendations based on device data"""
        recommendations = []
        
        # Example recommendations
        if "steps" in health_summary["activity_summary"]:
            steps = health_summary["activity_summary"]["steps"]
            if steps < 5000:
                recommendations.append({
                    "type": "activity",
                    "priority": "medium",
                    "recommendation": "Increase daily step count to at least 10,000 steps",
                    "reason": f"Current step count: {steps}"
                })
        
        if "heart_rate" in health_summary["vital_signs"]:
            heart_rates = health_summary["vital_signs"]["heart_rate"]
            if heart_rates:
                avg_hr = sum(h["value"] for h in heart_rates) / len(heart_rates)
                if avg_hr > 100:
                    recommendations.append({
                        "type": "vital_signs",
                        "priority": "high",
                        "recommendation": "Monitor heart rate and consider stress reduction",
                        "reason": f"Average heart rate: {avg_hr:.1f} bpm"
                    })
        
        return recommendations 