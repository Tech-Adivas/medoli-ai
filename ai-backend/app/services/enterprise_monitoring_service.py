"""
Enterprise Monitoring and Observability Service
Comprehensive monitoring, metrics, alerting, and performance tracking
"""

import asyncio
import json
import time
import psutil
import threading
from typing import Dict, List, Any, Optional, Callable
from dataclasses import dataclass, asdict
from datetime import datetime, timedelta
import structlog
from pydantic import BaseModel
import numpy as np
from collections import defaultdict, deque
import sqlite3
from contextlib import asynccontextmanager
import aiohttp
import asyncio
from prometheus_client import Counter, Histogram, Gauge, Summary, generate_latest

logger = structlog.get_logger()

@dataclass
class MetricPoint:
    timestamp: datetime
    value: float
    labels: Dict[str, str]
    metric_type: str

@dataclass
class Alert:
    id: str
    severity: str  # "info", "warning", "error", "critical"
    message: str
    timestamp: datetime
    source: str
    metadata: Dict[str, Any]
    resolved: bool = False
    resolved_at: Optional[datetime] = None

@dataclass
class PerformanceMetrics:
    cpu_usage: float
    memory_usage: float
    disk_usage: float
    network_io: Dict[str, float]
    response_time: float
    throughput: float
    error_rate: float
    timestamp: datetime

class EnterpriseMonitoringService:
    """Enterprise-grade monitoring and observability service"""
    
    def __init__(self):
        # Metrics storage
        self.metrics_db = "monitoring_metrics.db"
        self.metrics_buffer = deque(maxlen=10000)
        self.metrics_lock = threading.Lock()
        
        # Alerts
        self.alerts = []
        self.alert_handlers = {}
        self.alert_thresholds = {
            "cpu_usage": 80.0,
            "memory_usage": 85.0,
            "disk_usage": 90.0,
            "response_time": 5.0,
            "error_rate": 5.0
        }
        
        # Performance tracking
        self.performance_history = deque(maxlen=1000)
        self.request_times = deque(maxlen=10000)
        self.error_counts = defaultdict(int)
        
        # Service health
        self.service_health = {}
        self.health_check_interval = 30  # seconds
        
        # Prometheus metrics
        self.prometheus_metrics = self._initialize_prometheus_metrics()
        
        # Monitoring tasks
        self.monitoring_tasks = []
        self.is_running = False
        
        # Initialize database
        self._initialize_database()
        
        logger.info("Enterprise Monitoring Service initialized")
    
    async def start_monitoring(self):
        """Start all monitoring tasks"""
        if self.is_running:
            return
        
        self.is_running = True
        
        # Start monitoring tasks
        self.monitoring_tasks = [
            asyncio.create_task(self._system_monitoring_loop()),
            asyncio.create_task(self._performance_monitoring_loop()),
            asyncio.create_task(self._alert_checking_loop()),
            asyncio.create_task(self._health_check_loop())
        ]
        
        logger.info("Enterprise monitoring started")
    
    async def stop_monitoring(self):
        """Stop all monitoring tasks"""
        self.is_running = False
        
        for task in self.monitoring_tasks:
            task.cancel()
        
        await asyncio.gather(*self.monitoring_tasks, return_exceptions=True)
        logger.info("Enterprise monitoring stopped")
    
    def record_metric(self, 
                     metric_name: str, 
                     value: float, 
                     labels: Optional[Dict[str, str]] = None,
                     metric_type: str = "gauge"):
        """Record a metric point"""
        
        metric_point = MetricPoint(
            timestamp=datetime.now(),
            value=value,
            labels=labels or {},
            metric_type=metric_type
        )
        
        with self.metrics_lock:
            self.metrics_buffer.append(metric_point)
        
        # Update Prometheus metrics
        self._update_prometheus_metric(metric_name, value, labels, metric_type)
    
    def record_request_time(self, service: str, endpoint: str, duration: float):
        """Record request timing"""
        self.record_metric(
            "request_duration_seconds",
            duration,
            {"service": service, "endpoint": endpoint},
            "histogram"
        )
        
        self.request_times.append({
            "service": service,
            "endpoint": endpoint,
            "duration": duration,
            "timestamp": datetime.now()
        })
    
    def record_error(self, service: str, error_type: str, error_message: str):
        """Record an error"""
        self.error_counts[f"{service}_{error_type}"] += 1
        
        self.record_metric(
            "errors_total",
            1.0,
            {"service": service, "error_type": error_type},
            "counter"
        )
        
        # Check if we should create an alert
        error_count = self.error_counts[f"{service}_{error_type}"]
        if error_count > 10:  # Alert after 10 errors
            self.create_alert(
                severity="warning",
                message=f"High error rate for {service}: {error_type}",
                source="error_monitoring",
                metadata={
                    "service": service,
                    "error_type": error_type,
                    "error_count": error_count,
                    "last_error": error_message
                }
            )
    
    def create_alert(self, 
                    severity: str, 
                    message: str, 
                    source: str, 
                    metadata: Optional[Dict[str, Any]] = None):
        """Create a new alert"""
        
        alert = Alert(
            id=f"alert_{int(time.time())}_{len(self.alerts)}",
            severity=severity,
            message=message,
            timestamp=datetime.now(),
            source=source,
            metadata=metadata or {}
        )
        
        self.alerts.append(alert)
        
        # Call alert handlers
        if severity in self.alert_handlers:
            for handler in self.alert_handlers[severity]:
                try:
                    handler(alert)
                except Exception as e:
                    logger.error(f"Alert handler failed: {e}")
        
        logger.warning(f"Alert created: {severity} - {message}")
    
    def resolve_alert(self, alert_id: str):
        """Resolve an alert"""
        for alert in self.alerts:
            if alert.id == alert_id and not alert.resolved:
                alert.resolved = True
                alert.resolved_at = datetime.now()
                logger.info(f"Alert resolved: {alert_id}")
                break
    
    def register_alert_handler(self, severity: str, handler: Callable[[Alert], None]):
        """Register an alert handler"""
        if severity not in self.alert_handlers:
            self.alert_handlers[severity] = []
        self.alert_handlers[severity].append(handler)
    
    def get_metrics(self, 
                   metric_name: Optional[str] = None,
                   start_time: Optional[datetime] = None,
                   end_time: Optional[datetime] = None) -> List[MetricPoint]:
        """Get metrics with optional filtering"""
        
        with self.metrics_lock:
            metrics = list(self.metrics_buffer)
        
        # Apply filters
        if metric_name:
            metrics = [m for m in metrics if m.metric_name == metric_name]
        
        if start_time:
            metrics = [m for m in metrics if m.timestamp >= start_time]
        
        if end_time:
            metrics = [m for m in metrics if m.timestamp <= end_time]
        
        return metrics
    
    def get_performance_summary(self, hours: int = 24) -> Dict[str, Any]:
        """Get performance summary for the last N hours"""
        
        cutoff_time = datetime.now() - timedelta(hours=hours)
        
        # Filter recent performance data
        recent_performance = [
            p for p in self.performance_history 
            if p.timestamp >= cutoff_time
        ]
        
        if not recent_performance:
            return {}
        
        # Calculate statistics
        cpu_usage = [p.cpu_usage for p in recent_performance]
        memory_usage = [p.memory_usage for p in recent_performance]
        response_times = [p.response_time for p in recent_performance]
        error_rates = [p.error_rate for p in recent_performance]
        
        return {
            "period_hours": hours,
            "data_points": len(recent_performance),
            "cpu_usage": {
                "average": np.mean(cpu_usage),
                "max": np.max(cpu_usage),
                "min": np.min(cpu_usage),
                "p95": np.percentile(cpu_usage, 95)
            },
            "memory_usage": {
                "average": np.mean(memory_usage),
                "max": np.max(memory_usage),
                "min": np.min(memory_usage),
                "p95": np.percentile(memory_usage, 95)
            },
            "response_time": {
                "average": np.mean(response_times),
                "max": np.max(response_times),
                "min": np.min(response_times),
                "p95": np.percentile(response_times, 95)
            },
            "error_rate": {
                "average": np.mean(error_rates),
                "max": np.max(error_rates),
                "min": np.min(error_rates)
            }
        }
    
    def get_active_alerts(self) -> List[Alert]:
        """Get all active (unresolved) alerts"""
        return [alert for alert in self.alerts if not alert.resolved]
    
    def get_service_health(self) -> Dict[str, str]:
        """Get health status of all services"""
        return self.service_health.copy()
    
    def get_prometheus_metrics(self) -> str:
        """Get Prometheus-formatted metrics"""
        return generate_latest()
    
    async def _system_monitoring_loop(self):
        """Monitor system resources"""
        while self.is_running:
            try:
                # CPU usage
                cpu_percent = psutil.cpu_percent(interval=1)
                self.record_metric("system_cpu_usage", cpu_percent, {"type": "system"})
                
                # Memory usage
                memory = psutil.virtual_memory()
                memory_percent = memory.percent
                self.record_metric("system_memory_usage", memory_percent, {"type": "system"})
                
                # Disk usage
                disk = psutil.disk_usage('/')
                disk_percent = (disk.used / disk.total) * 100
                self.record_metric("system_disk_usage", disk_percent, {"type": "system"})
                
                # Network I/O
                network = psutil.net_io_counters()
                self.record_metric("system_network_bytes_sent", network.bytes_sent, {"type": "system"})
                self.record_metric("system_network_bytes_recv", network.bytes_recv, {"type": "system"})
                
                # Check thresholds and create alerts
                if cpu_percent > self.alert_thresholds["cpu_usage"]:
                    self.create_alert(
                        severity="warning",
                        message=f"High CPU usage: {cpu_percent}%",
                        source="system_monitoring",
                        metadata={"cpu_usage": cpu_percent}
                    )
                
                if memory_percent > self.alert_thresholds["memory_usage"]:
                    self.create_alert(
                        severity="warning",
                        message=f"High memory usage: {memory_percent}%",
                        source="system_monitoring",
                        metadata={"memory_usage": memory_percent}
                    )
                
                if disk_percent > self.alert_thresholds["disk_usage"]:
                    self.create_alert(
                        severity="critical",
                        message=f"High disk usage: {disk_percent}%",
                        source="system_monitoring",
                        metadata={"disk_usage": disk_percent}
                    )
                
                await asyncio.sleep(30)  # Check every 30 seconds
                
            except Exception as e:
                logger.error(f"System monitoring error: {e}")
                await asyncio.sleep(60)
    
    async def _performance_monitoring_loop(self):
        """Monitor application performance"""
        while self.is_running:
            try:
                # Calculate average response time
                if self.request_times:
                    recent_requests = [
                        r for r in self.request_times 
                        if r["timestamp"] >= datetime.now() - timedelta(minutes=5)
                    ]
                    
                    if recent_requests:
                        avg_response_time = np.mean([r["duration"] for r in recent_requests])
                        
                        if avg_response_time > self.alert_thresholds["response_time"]:
                            self.create_alert(
                                severity="warning",
                                message=f"High response time: {avg_response_time:.2f}s",
                                source="performance_monitoring",
                                metadata={"avg_response_time": avg_response_time}
                            )
                
                # Calculate error rate
                total_errors = sum(self.error_counts.values())
                if total_errors > 0:
                    error_rate = (total_errors / len(self.request_times)) * 100 if self.request_times else 0
                    
                    if error_rate > self.alert_thresholds["error_rate"]:
                        self.create_alert(
                            severity="error",
                            message=f"High error rate: {error_rate:.2f}%",
                            source="performance_monitoring",
                            metadata={"error_rate": error_rate}
                        )
                
                # Store performance metrics
                performance_metrics = PerformanceMetrics(
                    cpu_usage=psutil.cpu_percent(),
                    memory_usage=psutil.virtual_memory().percent,
                    disk_usage=(psutil.disk_usage('/').used / psutil.disk_usage('/').total) * 100,
                    network_io={
                        "bytes_sent": psutil.net_io_counters().bytes_sent,
                        "bytes_recv": psutil.net_io_counters().bytes_recv
                    },
                    response_time=avg_response_time if self.request_times else 0.0,
                    throughput=len(recent_requests) if self.request_times else 0.0,
                    error_rate=error_rate if total_errors > 0 else 0.0,
                    timestamp=datetime.now()
                )
                
                self.performance_history.append(performance_metrics)
                
                await asyncio.sleep(60)  # Check every minute
                
            except Exception as e:
                logger.error(f"Performance monitoring error: {e}")
                await asyncio.sleep(60)
    
    async def _alert_checking_loop(self):
        """Check for alert conditions"""
        while self.is_running:
            try:
                # Check for stale alerts (older than 24 hours)
                stale_cutoff = datetime.now() - timedelta(hours=24)
                for alert in self.alerts:
                    if not alert.resolved and alert.timestamp < stale_cutoff:
                        alert.severity = "critical"
                        alert.message += " (STALE ALERT)"
                
                # Clean up old resolved alerts (older than 7 days)
                cleanup_cutoff = datetime.now() - timedelta(days=7)
                self.alerts = [
                    alert for alert in self.alerts
                    if not (alert.resolved and alert.resolved_at and alert.resolved_at < cleanup_cutoff)
                ]
                
                await asyncio.sleep(300)  # Check every 5 minutes
                
            except Exception as e:
                logger.error(f"Alert checking error: {e}")
                await asyncio.sleep(300)
    
    async def _health_check_loop(self):
        """Check health of various services"""
        while self.is_running:
            try:
                # Check database connectivity
                try:
                    conn = sqlite3.connect(self.metrics_db)
                    conn.close()
                    self.service_health["database"] = "healthy"
                except Exception as e:
                    self.service_health["database"] = "unhealthy"
                    self.create_alert(
                        severity="error",
                        message=f"Database connectivity issue: {e}",
                        source="health_check",
                        metadata={"service": "database"}
                    )
                
                # Check external services (if configured)
                await self._check_external_services()
                
                await asyncio.sleep(self.health_check_interval)
                
            except Exception as e:
                logger.error(f"Health check error: {e}")
                await asyncio.sleep(self.health_check_interval)
    
    async def _check_external_services(self):
        """Check health of external services"""
        # This would check external APIs, databases, etc.
        # For now, just a placeholder
        pass
    
    def _initialize_database(self):
        """Initialize metrics database"""
        try:
            conn = sqlite3.connect(self.metrics_db)
            cursor = conn.cursor()
            
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS metrics (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    metric_name TEXT NOT NULL,
                    value REAL NOT NULL,
                    labels TEXT,
                    metric_type TEXT NOT NULL,
                    timestamp DATETIME NOT NULL
                )
            ''')
            
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS alerts (
                    id TEXT PRIMARY KEY,
                    severity TEXT NOT NULL,
                    message TEXT NOT NULL,
                    timestamp DATETIME NOT NULL,
                    source TEXT NOT NULL,
                    metadata TEXT,
                    resolved BOOLEAN DEFAULT FALSE,
                    resolved_at DATETIME
                )
            ''')
            
            conn.commit()
            conn.close()
            
        except Exception as e:
            logger.error(f"Failed to initialize monitoring database: {e}")
    
    def _initialize_prometheus_metrics(self) -> Dict[str, Any]:
        """Initialize Prometheus metrics"""
        metrics = {}
        try:
            metrics["request_duration_seconds"] = Histogram(
                "request_duration_seconds",
                "Request duration in seconds",
                ["service", "endpoint"]
            )
            metrics["requests_total"] = Counter(
                "requests_total",
                "Total number of requests",
                ["service", "endpoint", "status"]
            )
            metrics["errors_total"] = Counter(
                "errors_total",
                "Total number of errors",
                ["service", "error_type"]
            )
            metrics["system_cpu_usage"] = Gauge(
                "system_cpu_usage",
                "System CPU usage percentage"
            )
            metrics["system_memory_usage"] = Gauge(
                "system_memory_usage",
                "System memory usage percentage"
            )
            metrics["system_disk_usage"] = Gauge(
                "system_disk_usage",
                "System disk usage percentage"
            )
            metrics["active_alerts"] = Gauge(
                "active_alerts",
                "Number of active alerts",
                ["severity"]
            )
        except ValueError as e:
            # Metrics already registered, use existing ones
            logger.warning(f"Prometheus metrics already registered: {e}")
            # Return empty dict to avoid errors
            return {}
        
        return metrics
    
    def _update_prometheus_metric(self, 
                                metric_name: str, 
                                value: float, 
                                labels: Optional[Dict[str, str]], 
                                metric_type: str):
        """Update Prometheus metric"""
        try:
            if metric_name in self.prometheus_metrics:
                metric = self.prometheus_metrics[metric_name]
                
                if metric_type == "counter":
                    metric.inc(value)
                elif metric_type == "gauge":
                    metric.set(value)
                elif metric_type == "histogram":
                    metric.observe(value)
                elif metric_type == "summary":
                    metric.observe(value)
            
            # Update active alerts gauge
            active_alerts = self.get_active_alerts()
            for severity in ["info", "warning", "error", "critical"]:
                count = len([a for a in active_alerts if a.severity == severity])
                self.prometheus_metrics["active_alerts"].labels(severity=severity).set(count)
                
        except Exception as e:
            logger.error(f"Failed to update Prometheus metric: {e}")

# Global instance
enterprise_monitoring_service = EnterpriseMonitoringService() 