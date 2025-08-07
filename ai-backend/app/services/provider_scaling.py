"""
Provider Scaling Service - Automated Provider Scaling and Load Balancing
Dynamically adjusts provider usage based on performance metrics and system load
"""

from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, asdict
from enum import Enum
import asyncio
import time
from datetime import datetime, timedelta
import structlog
from collections import defaultdict, deque
import json
import math
import numpy as np

logger = structlog.get_logger()

class ScalingAction(Enum):
    SCALE_UP = "scale_up"
    SCALE_DOWN = "scale_down"
    MAINTAIN = "maintain"
    OPTIMIZE = "optimize"
    DISABLE = "disable"
    ENABLE = "enable"

class ScalingTrigger(Enum):
    HIGH_RESPONSE_TIME = "high_response_time"
    HIGH_ERROR_RATE = "high_error_rate"
    HIGH_LOAD = "high_load"
    LOW_SUCCESS_RATE = "low_success_rate"
    COST_THRESHOLD = "cost_threshold"
    CIRCUIT_BREAKER = "circuit_breaker"
    MANUAL = "manual"

@dataclass
class ScalingDecision:
    provider: str
    action: ScalingAction
    trigger: ScalingTrigger
    current_weight: float
    new_weight: float
    reason: str
    confidence: float
    timestamp: datetime
    metadata: Dict[str, Any] = None

@dataclass
class ProviderMetrics:
    provider: str
    response_time: float
    success_rate: float
    error_rate: float
    cost_per_request: float
    throughput: float
    queue_length: int
    active_requests: int
    circuit_breaker_state: str
    last_updated: datetime

@dataclass
class ScalingThresholds:
    max_response_time: float = 2000  # ms
    min_success_rate: float = 0.95   # 95%
    max_error_rate: float = 0.05     # 5%
    max_cost_per_request: float = 0.10  # $0.10
    max_queue_length: int = 100
    max_concurrent_requests: int = 50

class ProviderScaling:
    def __init__(self, provider_manager=None, analytics_service=None):
        self.provider_manager = provider_manager
        self.analytics_service = analytics_service
        
        # Scaling configuration
        self.thresholds = ScalingThresholds()
        self.scaling_config = {
            'min_weight': 0.1,
            'max_weight': 1.0,
            'weight_adjustment_factor': 0.2,
            'scaling_cooldown': 300,  # 5 minutes
            'emergency_scaling_threshold': 0.8,
            'auto_scaling_enabled': True
        }
        
        # Provider state tracking
        self.provider_weights: Dict[str, float] = {}
        self.provider_metrics: Dict[str, ProviderMetrics] = {}
        self.scaling_history: deque = deque(maxlen=1000)
        self.last_scaling_action: Dict[str, datetime] = {}
        
        # Load balancing
        self.load_balancer_config = {
            'algorithm': 'weighted_round_robin',  # weighted_round_robin, least_connections, response_time
            'health_check_interval': 30,  # seconds
            'unhealthy_threshold': 3,
            'healthy_threshold': 2
        }
        
        # Performance tracking
        self.performance_history: Dict[str, deque] = defaultdict(lambda: deque(maxlen=100))
        self.scaling_stats = {
            'total_scaling_actions': 0,
            'successful_scaling_actions': 0,
            'failed_scaling_actions': 0,
            'average_response_improvement': 0.0,
            'cost_savings': 0.0
        }

    async def monitor_and_scale(self, current_metrics: Dict[str, Any]) -> List[ScalingDecision]:
        """Monitor provider performance and make scaling decisions"""
        scaling_decisions = []
        
        try:
            # Update provider metrics
            await self._update_provider_metrics(current_metrics)
            
            # Analyze each provider
            for provider, metrics in self.provider_metrics.items():
                decision = await self._evaluate_scaling_decision(provider, metrics)
                
                if decision and decision.action != ScalingAction.MAINTAIN:
                    # Check cooldown period
                    if self._is_cooldown_active(provider):
                        logger.info(f"Scaling cooldown active for {provider}")
                        continue
                    
                    # Apply scaling decision
                    success = await self._apply_scaling_decision(decision)
                    
                    if success:
                        scaling_decisions.append(decision)
                        self.scaling_history.append(decision)
                        self.last_scaling_action[provider] = datetime.utcnow()
                        self.scaling_stats['successful_scaling_actions'] += 1
                        
                        logger.info(f"Scaling decision applied", 
                                  provider=provider,
                                  action=decision.action.value,
                                  reason=decision.reason)
                    else:
                        self.scaling_stats['failed_scaling_actions'] += 1
                        logger.error(f"Failed to apply scaling decision for {provider}")
            
            # Global load balancing optimization
            await self._optimize_global_load_balancing()
            
            return scaling_decisions
            
        except Exception as e:
            logger.error(f"Scaling monitoring failed: {str(e)}")
            return []

    async def _update_provider_metrics(self, current_metrics: Dict[str, Any]):
        """Update provider metrics from current data"""
        try:
            for provider, metrics_data in current_metrics.items():
                self.provider_metrics[provider] = ProviderMetrics(
                    provider=provider,
                    response_time=metrics_data.get('response_time', 1000),
                    success_rate=metrics_data.get('success_rate', 0.95),
                    error_rate=metrics_data.get('error_rate', 0.05),
                    cost_per_request=metrics_data.get('cost_per_request', 0.01),
                    throughput=metrics_data.get('throughput', 10),
                    queue_length=metrics_data.get('queue_length', 0),
                    active_requests=metrics_data.get('active_requests', 0),
                    circuit_breaker_state=metrics_data.get('circuit_breaker_state', 'closed'),
                    last_updated=datetime.utcnow()
                )
                
                # Update performance history
                self.performance_history[provider].append({
                    'timestamp': time.time(),
                    'response_time': metrics_data.get('response_time', 1000),
                    'success_rate': metrics_data.get('success_rate', 0.95),
                    'error_rate': metrics_data.get('error_rate', 0.05)
                })
            
        except Exception as e:
            logger.error(f"Failed to update provider metrics: {str(e)}")

    async def _evaluate_scaling_decision(
        self,
        provider: str,
        metrics: ProviderMetrics
    ) -> Optional[ScalingDecision]:
        """Evaluate whether scaling is needed for a provider"""
        try:
            current_weight = self.provider_weights.get(provider, 0.8)
            triggers = []
            scaling_action = ScalingAction.MAINTAIN
            new_weight = current_weight
            reason = "No scaling needed"
            
            # Check response time
            if metrics.response_time > self.thresholds.max_response_time:
                triggers.append(ScalingTrigger.HIGH_RESPONSE_TIME)
                severity = min((metrics.response_time / self.thresholds.max_response_time), 3.0)
                if severity > 2.0:
                    scaling_action = ScalingAction.SCALE_DOWN
                    new_weight = max(current_weight * 0.5, self.scaling_config['min_weight'])
                    reason = f"High response time: {metrics.response_time:.0f}ms"
            
            # Check success rate
            if metrics.success_rate < self.thresholds.min_success_rate:
                triggers.append(ScalingTrigger.LOW_SUCCESS_RATE)
                scaling_action = ScalingAction.SCALE_DOWN
                reduction_factor = metrics.success_rate / self.thresholds.min_success_rate
                new_weight = max(current_weight * reduction_factor, self.scaling_config['min_weight'])
                reason = f"Low success rate: {metrics.success_rate:.1%}"
            
            # Check error rate
            if metrics.error_rate > self.thresholds.max_error_rate:
                triggers.append(ScalingTrigger.HIGH_ERROR_RATE)
                scaling_action = ScalingAction.SCALE_DOWN
                penalty_factor = 1.0 - (metrics.error_rate - self.thresholds.max_error_rate)
                new_weight = max(current_weight * penalty_factor, self.scaling_config['min_weight'])
                reason = f"High error rate: {metrics.error_rate:.1%}"
            
            # Check cost threshold
            if metrics.cost_per_request > self.thresholds.max_cost_per_request:
                triggers.append(ScalingTrigger.COST_THRESHOLD)
                if scaling_action == ScalingAction.MAINTAIN:
                    scaling_action = ScalingAction.OPTIMIZE
                    reason = f"High cost: ${metrics.cost_per_request:.3f} per request"
            
            # Check queue length
            if metrics.queue_length > self.thresholds.max_queue_length:
                triggers.append(ScalingTrigger.HIGH_LOAD)
                if scaling_action == ScalingAction.MAINTAIN:
                    scaling_action = ScalingAction.SCALE_UP
                    new_weight = min(current_weight * 1.2, self.scaling_config['max_weight'])
                    reason = f"High queue length: {metrics.queue_length}"
            
            # Check circuit breaker state
            if metrics.circuit_breaker_state == 'open':
                triggers.append(ScalingTrigger.CIRCUIT_BREAKER)
                scaling_action = ScalingAction.DISABLE
                new_weight = 0.0
                reason = "Circuit breaker is open"
            
            # Positive scaling opportunities
            if (scaling_action == ScalingAction.MAINTAIN and
                metrics.response_time < self.thresholds.max_response_time * 0.5 and
                metrics.success_rate > 0.98 and
                metrics.error_rate < 0.01):
                
                # Check if we can scale up this high-performing provider
                if current_weight < self.scaling_config['max_weight']:
                    scaling_action = ScalingAction.SCALE_UP
                    new_weight = min(current_weight * 1.1, self.scaling_config['max_weight'])
                    reason = "Excellent performance - scaling up"
            
            # Calculate confidence based on data quality and consistency
            confidence = self._calculate_decision_confidence(provider, triggers)
            
            if scaling_action != ScalingAction.MAINTAIN:
                return ScalingDecision(
                    provider=provider,
                    action=scaling_action,
                    trigger=triggers[0] if triggers else ScalingTrigger.MANUAL,
                    current_weight=current_weight,
                    new_weight=new_weight,
                    reason=reason,
                    confidence=confidence,
                    timestamp=datetime.utcnow(),
                    metadata={
                        'triggers': [t.value for t in triggers],
                        'metrics': asdict(metrics)
                    }
                )
            
            return None
            
        except Exception as e:
            logger.error(f"Scaling decision evaluation failed for {provider}: {str(e)}")
            return None

    def _calculate_decision_confidence(
        self,
        provider: str,
        triggers: List[ScalingTrigger]
    ) -> float:
        """Calculate confidence in scaling decision"""
        try:
            base_confidence = 0.7
            
            # More triggers = higher confidence
            trigger_bonus = len(triggers) * 0.1
            
            # Historical data quality
            history = self.performance_history.get(provider, deque())
            data_quality_bonus = min(len(history) / 50, 0.2)  # Up to 0.2 bonus for 50+ data points
            
            # Consistency bonus (if metrics are consistently bad/good)
            if len(history) >= 5:
                recent_metrics = list(history)[-5:]
                response_times = [m['response_time'] for m in recent_metrics]
                consistency = 1.0 - (np.std(response_times) / np.mean(response_times)) if np.mean(response_times) > 0 else 0
                consistency_bonus = consistency * 0.1
            else:
                consistency_bonus = 0
            
            total_confidence = min(base_confidence + trigger_bonus + data_quality_bonus + consistency_bonus, 1.0)
            return total_confidence
            
        except Exception as e:
            logger.error(f"Confidence calculation failed: {str(e)}")
            return 0.5

    def _is_cooldown_active(self, provider: str) -> bool:
        """Check if scaling cooldown is active for provider"""
        if provider not in self.last_scaling_action:
            return False
        
        last_action = self.last_scaling_action[provider]
        cooldown_period = timedelta(seconds=self.scaling_config['scaling_cooldown'])
        
        return datetime.utcnow() - last_action < cooldown_period

    async def _apply_scaling_decision(self, decision: ScalingDecision) -> bool:
        """Apply the scaling decision"""
        try:
            provider = decision.provider
            
            # Update provider weight
            if decision.action in [ScalingAction.SCALE_UP, ScalingAction.SCALE_DOWN, ScalingAction.OPTIMIZE]:
                self.provider_weights[provider] = decision.new_weight
                
                # Update provider manager if available
                if self.provider_manager and hasattr(self.provider_manager, 'providers'):
                    if provider in self.provider_manager.providers:
                        self.provider_manager.providers[provider]['weight'] = decision.new_weight
            
            elif decision.action == ScalingAction.DISABLE:
                self.provider_weights[provider] = 0.0
                if self.provider_manager and hasattr(self.provider_manager, 'providers'):
                    if provider in self.provider_manager.providers:
                        self.provider_manager.providers[provider]['weight'] = 0.0
            
            elif decision.action == ScalingAction.ENABLE:
                self.provider_weights[provider] = 0.5  # Conservative re-enable
                if self.provider_manager and hasattr(self.provider_manager, 'providers'):
                    if provider in self.provider_manager.providers:
                        self.provider_manager.providers[provider]['weight'] = 0.5
            
            # Log the action
            self.scaling_stats['total_scaling_actions'] += 1
            
            # Trigger rebalancing if needed
            await self._rebalance_load()
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to apply scaling decision: {str(e)}")
            return False

    async def _optimize_global_load_balancing(self):
        """Optimize global load balancing across all providers"""
        try:
            if not self.provider_weights:
                return
            
            # Calculate total effective capacity
            total_capacity = 0
            provider_capacities = {}
            
            for provider, weight in self.provider_weights.items():
                if provider in self.provider_metrics:
                    metrics = self.provider_metrics[provider]
                    
                    # Calculate effective capacity based on performance
                    capacity_score = (
                        metrics.success_rate * 
                        (1000 / max(metrics.response_time, 100)) *  # Inverse of response time
                        (1 - metrics.error_rate) *
                        weight
                    )
                    
                    provider_capacities[provider] = capacity_score
                    total_capacity += capacity_score
            
            # Redistribute weights based on capacity
            if total_capacity > 0:
                for provider in self.provider_weights:
                    if provider in provider_capacities:
                        optimal_weight = provider_capacities[provider] / total_capacity
                        current_weight = self.provider_weights[provider]
                        
                        # Gradual adjustment to avoid sudden changes
                        adjustment_factor = 0.1
                        new_weight = current_weight + (optimal_weight - current_weight) * adjustment_factor
                        new_weight = max(self.scaling_config['min_weight'], 
                                       min(new_weight, self.scaling_config['max_weight']))
                        
                        self.provider_weights[provider] = new_weight
            
        except Exception as e:
            logger.error(f"Global load balancing optimization failed: {str(e)}")

    async def _rebalance_load(self):
        """Rebalance load across providers"""
        try:
            # Normalize weights to ensure they sum to a reasonable total
            total_weight = sum(self.provider_weights.values())
            
            if total_weight > 0:
                # Ensure minimum viable providers
                active_providers = sum(1 for w in self.provider_weights.values() if w > 0.1)
                
                if active_providers < 2:
                    # Emergency: enable backup providers
                    await self._enable_backup_providers()
                
                # Update provider manager weights
                if self.provider_manager and hasattr(self.provider_manager, 'providers'):
                    for provider, weight in self.provider_weights.items():
                        if provider in self.provider_manager.providers:
                            self.provider_manager.providers[provider]['weight'] = weight
            
        except Exception as e:
            logger.error(f"Load rebalancing failed: {str(e)}")

    async def _enable_backup_providers(self):
        """Enable backup providers in emergency situations"""
        try:
            logger.warning("Enabling backup providers due to insufficient active providers")
            
            # Find providers with zero weight but good historical performance
            for provider in self.provider_weights:
                if self.provider_weights[provider] == 0:
                    # Check if this provider has good historical performance
                    history = self.performance_history.get(provider, deque())
                    
                    if len(history) > 5:
                        recent_success_rate = np.mean([h['success_rate'] for h in list(history)[-5:]])
                        
                        if recent_success_rate > 0.8:
                            # Re-enable with conservative weight
                            self.provider_weights[provider] = 0.3
                            logger.info(f"Re-enabled backup provider {provider}")
                            break
            
        except Exception as e:
            logger.error(f"Backup provider enablement failed: {str(e)}")

    async def manual_scaling_action(
        self,
        provider: str,
        action: ScalingAction,
        new_weight: Optional[float] = None
    ) -> bool:
        """Manually trigger a scaling action"""
        try:
            current_weight = self.provider_weights.get(provider, 0.5)
            
            if new_weight is None:
                if action == ScalingAction.SCALE_UP:
                    new_weight = min(current_weight * 1.5, self.scaling_config['max_weight'])
                elif action == ScalingAction.SCALE_DOWN:
                    new_weight = max(current_weight * 0.5, self.scaling_config['min_weight'])
                elif action == ScalingAction.DISABLE:
                    new_weight = 0.0
                elif action == ScalingAction.ENABLE:
                    new_weight = 0.5
                else:
                    new_weight = current_weight
            
            decision = ScalingDecision(
                provider=provider,
                action=action,
                trigger=ScalingTrigger.MANUAL,
                current_weight=current_weight,
                new_weight=new_weight,
                reason="Manual scaling action",
                confidence=1.0,
                timestamp=datetime.utcnow()
            )
            
            success = await self._apply_scaling_decision(decision)
            
            if success:
                self.scaling_history.append(decision)
                logger.info(f"Manual scaling action applied", 
                          provider=provider,
                          action=action.value,
                          new_weight=new_weight)
            
            return success
            
        except Exception as e:
            logger.error(f"Manual scaling action failed: {str(e)}")
            return False

    def get_scaling_status(self) -> Dict[str, Any]:
        """Get current scaling status and statistics"""
        try:
            active_providers = {
                provider: weight 
                for provider, weight in self.provider_weights.items() 
                if weight > 0.1
            }
            
            recent_actions = list(self.scaling_history)[-10:] if self.scaling_history else []
            
            return {
                'provider_weights': dict(self.provider_weights),
                'active_providers': active_providers,
                'scaling_stats': self.scaling_stats,
                'recent_scaling_actions': [
                    {
                        'provider': action.provider,
                        'action': action.action.value,
                        'reason': action.reason,
                        'timestamp': action.timestamp.isoformat(),
                        'confidence': action.confidence
                    }
                    for action in recent_actions
                ],
                'thresholds': asdict(self.thresholds),
                'config': self.scaling_config,
                'load_balancer_config': self.load_balancer_config
            }
            
        except Exception as e:
            logger.error(f"Failed to get scaling status: {str(e)}")
            return {'error': str(e)}

    def get_provider_recommendations(self) -> List[Dict[str, Any]]:
        """Get recommendations for provider optimization"""
        recommendations = []
        
        try:
            for provider, metrics in self.provider_metrics.items():
                weight = self.provider_weights.get(provider, 0.5)
                
                # Performance recommendations
                if metrics.response_time > self.thresholds.max_response_time:
                    recommendations.append({
                        'provider': provider,
                        'type': 'performance',
                        'severity': 'high' if metrics.response_time > self.thresholds.max_response_time * 2 else 'medium',
                        'issue': 'High response time',
                        'current_value': f"{metrics.response_time:.0f}ms",
                        'threshold': f"{self.thresholds.max_response_time:.0f}ms",
                        'recommendation': 'Consider reducing load or optimizing requests'
                    })
                
                # Reliability recommendations
                if metrics.success_rate < self.thresholds.min_success_rate:
                    recommendations.append({
                        'provider': provider,
                        'type': 'reliability',
                        'severity': 'high',
                        'issue': 'Low success rate',
                        'current_value': f"{metrics.success_rate:.1%}",
                        'threshold': f"{self.thresholds.min_success_rate:.1%}",
                        'recommendation': 'Investigate and fix reliability issues'
                    })
                
                # Cost recommendations
                if metrics.cost_per_request > self.thresholds.max_cost_per_request:
                    recommendations.append({
                        'provider': provider,
                        'type': 'cost',
                        'severity': 'medium',
                        'issue': 'High cost per request',
                        'current_value': f"${metrics.cost_per_request:.3f}",
                        'threshold': f"${self.thresholds.max_cost_per_request:.3f}",
                        'recommendation': 'Review pricing model and usage patterns'
                    })
                
                # Scaling recommendations
                if weight < 0.2 and metrics.response_time < 1000 and metrics.success_rate > 0.95:
                    recommendations.append({
                        'provider': provider,
                        'type': 'scaling',
                        'severity': 'low',
                        'issue': 'Underutilized high-performing provider',
                        'current_value': f"Weight: {weight:.2f}",
                        'recommendation': 'Consider increasing load allocation'
                    })
            
            return recommendations
            
        except Exception as e:
            logger.error(f"Failed to generate recommendations: {str(e)}")
            return []

    async def update_thresholds(self, new_thresholds: Dict[str, Any]) -> bool:
        """Update scaling thresholds"""
        try:
            for key, value in new_thresholds.items():
                if hasattr(self.thresholds, key):
                    setattr(self.thresholds, key, value)
                    logger.info(f"Updated threshold {key} to {value}")
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to update thresholds: {str(e)}")
            return False

    async def get_performance_forecast(self, provider: str, hours: int = 24) -> Dict[str, Any]:
        """Get performance forecast for a provider"""
        try:
            history = self.performance_history.get(provider, deque())
            
            if len(history) < 10:
                return {'error': 'Insufficient data for forecasting'}
            
            # Simple trend-based forecasting
            recent_data = list(history)[-20:]  # Last 20 data points
            
            response_times = [d['response_time'] for d in recent_data]
            success_rates = [d['success_rate'] for d in recent_data]
            
            # Calculate trends
            response_time_trend = (response_times[-1] - response_times[0]) / len(response_times)
            success_rate_trend = (success_rates[-1] - success_rates[0]) / len(success_rates)
            
            # Forecast next 24 hours
            forecast = {
                'provider': provider,
                'forecast_hours': hours,
                'response_time': {
                    'current': response_times[-1],
                    'trend': response_time_trend,
                    'forecast': response_times[-1] + (response_time_trend * hours)
                },
                'success_rate': {
                    'current': success_rates[-1],
                    'trend': success_rate_trend,
                    'forecast': max(0, min(1, success_rates[-1] + (success_rate_trend * hours)))
                },
                'confidence': min(len(history) / 50, 1.0)  # More data = higher confidence
            }
            
            return forecast
            
        except Exception as e:
            logger.error(f"Performance forecasting failed for {provider}: {str(e)}")
            return {'error': str(e)} 