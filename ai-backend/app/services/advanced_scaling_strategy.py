"""
Advanced Scaling Strategy - Intelligent Provider Scaling and Load Balancing
Implements sophisticated scaling algorithms with predictive capabilities and multi-dimensional optimization
"""

from typing import Dict, List, Optional, Any, Tuple, Callable
from dataclasses import dataclass, asdict, field
from enum import Enum
import asyncio
import time
import numpy as np
from datetime import datetime, timedelta
import structlog
from collections import defaultdict, deque
import json
import math
from abc import ABC, abstractmethod

# ML imports for predictive scaling
try:
    from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
    from sklearn.linear_model import LinearRegression
    from sklearn.preprocessing import StandardScaler
    from sklearn.metrics import mean_squared_error, r2_score
    SKLEARN_AVAILABLE = True
except ImportError:
    SKLEARN_AVAILABLE = False

logger = structlog.get_logger()

class ScalingStrategy(Enum):
    REACTIVE = "reactive"
    PREDICTIVE = "predictive"
    HYBRID = "hybrid"
    REINFORCEMENT_LEARNING = "reinforcement_learning"

class LoadBalancingAlgorithm(Enum):
    ROUND_ROBIN = "round_robin"
    WEIGHTED_ROUND_ROBIN = "weighted_round_robin"
    LEAST_CONNECTIONS = "least_connections"
    RESPONSE_TIME_BASED = "response_time_based"
    ADAPTIVE_WEIGHTED = "adaptive_weighted"
    MACHINE_LEARNING = "machine_learning"

class OptimizationObjective(Enum):
    MINIMIZE_COST = "minimize_cost"
    MAXIMIZE_PERFORMANCE = "maximize_performance"
    BALANCE_COST_PERFORMANCE = "balance_cost_performance"
    MINIMIZE_LATENCY = "minimize_latency"
    MAXIMIZE_THROUGHPUT = "maximize_throughput"
    CUSTOM = "custom"

@dataclass
class ScalingParameters:
    min_weight: float = 0.1
    max_weight: float = 1.0
    weight_adjustment_rate: float = 0.1
    scaling_cooldown: int = 300  # seconds
    prediction_horizon: int = 3600  # seconds
    confidence_threshold: float = 0.7
    emergency_threshold: float = 0.9
    cost_sensitivity: float = 0.3
    performance_sensitivity: float = 0.7

@dataclass
class ProviderState:
    provider: str
    current_weight: float
    target_weight: float
    performance_score: float
    cost_score: float
    health_score: float
    load_factor: float
    prediction_confidence: float
    last_scaled: datetime
    scaling_trend: str  # "up", "down", "stable"
    metadata: Dict[str, Any] = field(default_factory=dict)

@dataclass
class ScalingDecision:
    provider: str
    action: str
    current_weight: float
    new_weight: float
    confidence: float
    reasoning: List[str]
    expected_impact: Dict[str, float]
    risk_assessment: Dict[str, float]
    timestamp: datetime

@dataclass
class LoadBalancingState:
    algorithm: LoadBalancingAlgorithm
    provider_weights: Dict[str, float]
    connection_counts: Dict[str, int]
    response_times: Dict[str, deque]
    success_rates: Dict[str, float]
    last_updated: datetime

class PredictiveModel(ABC):
    """Abstract base class for predictive models"""
    
    @abstractmethod
    async def train(self, data: Dict[str, Any]) -> bool:
        pass
    
    @abstractmethod
    async def predict(self, features: Dict[str, Any]) -> Dict[str, float]:
        pass
    
    @abstractmethod
    def get_feature_importance(self) -> Dict[str, float]:
        pass

class MLPredictiveModel(PredictiveModel):
    """Machine Learning based predictive model"""
    
    def __init__(self):
        self.models: Dict[str, Any] = {}
        self.scalers: Dict[str, StandardScaler] = {}
        self.feature_names: List[str] = []
        self.is_trained = False
        
    async def train(self, data: Dict[str, Any]) -> bool:
        """Train predictive models for each provider"""
        try:
            if not SKLEARN_AVAILABLE:
                logger.warning("Scikit-learn not available for ML predictive model")
                return False
            
            # Prepare training data
            providers = data.get('providers', {})
            
            for provider_name, provider_data in providers.items():
                if len(provider_data) < 10:  # Need minimum data
                    continue
                
                # Extract features and targets
                features, targets = self._prepare_training_data(provider_data)
                
                if len(features) == 0:
                    continue
                
                # Scale features
                scaler = StandardScaler()
                scaled_features = scaler.fit_transform(features)
                self.scalers[provider_name] = scaler
                
                # Train ensemble of models
                models = {
                    'random_forest': RandomForestRegressor(n_estimators=50, random_state=42),
                    'gradient_boosting': GradientBoostingRegressor(n_estimators=50, random_state=42),
                    'linear': LinearRegression()
                }
                
                trained_models = {}
                for model_name, model in models.items():
                    try:
                        model.fit(scaled_features, targets)
                        trained_models[model_name] = model
                    except Exception as e:
                        logger.warning(f"Failed to train {model_name} for {provider_name}: {str(e)}")
                
                if trained_models:
                    self.models[provider_name] = trained_models
            
            self.is_trained = len(self.models) > 0
            return self.is_trained
            
        except Exception as e:
            logger.error(f"ML model training failed: {str(e)}")
            return False
    
    def _prepare_training_data(self, provider_data: List[Dict]) -> Tuple[np.ndarray, np.ndarray]:
        """Prepare training data from provider history"""
        features = []
        targets = []
        
        for i in range(len(provider_data) - 1):
            current = provider_data[i]
            next_point = provider_data[i + 1]
            
            # Feature vector
            feature_vector = [
                current.get('response_time', 1000),
                current.get('success_rate', 0.95),
                current.get('error_rate', 0.05),
                current.get('cost_per_request', 0.01),
                current.get('active_requests', 0),
                current.get('queue_length', 0),
                current.get('hour_of_day', 12),
                current.get('day_of_week', 1),
                current.get('load_factor', 0.5)
            ]
            
            # Target (future performance score)
            target = self._calculate_performance_score(next_point)
            
            features.append(feature_vector)
            targets.append(target)
        
        self.feature_names = [
            'response_time', 'success_rate', 'error_rate', 'cost_per_request',
            'active_requests', 'queue_length', 'hour_of_day', 'day_of_week', 'load_factor'
        ]
        
        return np.array(features), np.array(targets)
    
    def _calculate_performance_score(self, data: Dict[str, Any]) -> float:
        """Calculate performance score from metrics"""
        success_rate = data.get('success_rate', 0.95)
        response_time = data.get('response_time', 1000)
        error_rate = data.get('error_rate', 0.05)
        
        # Normalize and combine metrics
        success_score = success_rate
        speed_score = max(0, 1 - (response_time / 5000))  # 5s max
        error_score = max(0, 1 - (error_rate * 10))  # 10% max
        
        return (success_score * 0.4 + speed_score * 0.4 + error_score * 0.2)
    
    async def predict(self, features: Dict[str, Any]) -> Dict[str, float]:
        """Predict future performance for providers"""
        predictions = {}
        
        try:
            if not self.is_trained:
                return predictions
            
            for provider_name, models in self.models.items():
                if provider_name not in self.scalers:
                    continue
                
                # Prepare feature vector
                feature_vector = np.array([[
                    features.get('response_time', 1000),
                    features.get('success_rate', 0.95),
                    features.get('error_rate', 0.05),
                    features.get('cost_per_request', 0.01),
                    features.get('active_requests', 0),
                    features.get('queue_length', 0),
                    features.get('hour_of_day', 12),
                    features.get('day_of_week', 1),
                    features.get('load_factor', 0.5)
                ]])
                
                # Scale features
                scaled_features = self.scalers[provider_name].transform(feature_vector)
                
                # Get predictions from ensemble
                model_predictions = []
                for model_name, model in models.items():
                    try:
                        pred = model.predict(scaled_features)[0]
                        model_predictions.append(pred)
                    except Exception as e:
                        logger.warning(f"Prediction failed for {model_name}: {str(e)}")
                
                if model_predictions:
                    # Ensemble prediction (average)
                    predictions[provider_name] = float(np.mean(model_predictions))
            
            return predictions
            
        except Exception as e:
            logger.error(f"ML prediction failed: {str(e)}")
            return predictions
    
    def get_feature_importance(self) -> Dict[str, float]:
        """Get feature importance across all models"""
        importance_sum = defaultdict(float)
        model_count = 0
        
        for provider_models in self.models.values():
            for model_name, model in provider_models.items():
                if hasattr(model, 'feature_importances_'):
                    for i, importance in enumerate(model.feature_importances_):
                        if i < len(self.feature_names):
                            importance_sum[self.feature_names[i]] += importance
                    model_count += 1
        
        # Average importance across models
        if model_count > 0:
            return {feature: importance / model_count 
                   for feature, importance in importance_sum.items()}
        
        return {}

class AdvancedScalingStrategy:
    def __init__(self, provider_manager=None, analytics_service=None):
        self.provider_manager = provider_manager
        self.analytics_service = analytics_service
        
        # Configuration
        self.parameters = ScalingParameters()
        self.strategy = ScalingStrategy.HYBRID
        self.optimization_objective = OptimizationObjective.BALANCE_COST_PERFORMANCE
        
        # State tracking
        self.provider_states: Dict[str, ProviderState] = {}
        self.scaling_history: deque = deque(maxlen=1000)
        self.performance_history: Dict[str, deque] = defaultdict(lambda: deque(maxlen=100))
        
        # Load balancing
        self.load_balancer = LoadBalancingState(
            algorithm=LoadBalancingAlgorithm.ADAPTIVE_WEIGHTED,
            provider_weights={},
            connection_counts=defaultdict(int),
            response_times=defaultdict(lambda: deque(maxlen=50)),
            success_rates={},
            last_updated=datetime.utcnow()
        )
        
        # Predictive models
        self.predictive_model = MLPredictiveModel()
        self.prediction_cache: Dict[str, Tuple[Dict[str, float], datetime]] = {}
        
        # Multi-dimensional optimization
        self.optimization_weights = {
            'performance': 0.4,
            'cost': 0.3,
            'reliability': 0.2,
            'latency': 0.1
        }
        
        # Advanced features
        self.auto_scaling_enabled = True
        self.predictive_scaling_enabled = True
        self.ml_load_balancing_enabled = True
        self.multi_objective_optimization = True

    async def advanced_scaling_decision(
        self,
        provider_metrics: Dict[str, Any],
        system_load: Dict[str, Any],
        future_predictions: Optional[Dict[str, Any]] = None
    ) -> List[ScalingDecision]:
        """Make advanced scaling decisions using multiple strategies"""
        try:
            scaling_decisions = []
            
            # Update provider states
            await self._update_provider_states(provider_metrics)
            
            # Get predictions if not provided
            if future_predictions is None and self.predictive_scaling_enabled:
                future_predictions = await self._get_performance_predictions(provider_metrics)
            
            # Multi-strategy decision making
            strategies_to_use = []
            
            if self.strategy == ScalingStrategy.REACTIVE:
                strategies_to_use = ['reactive']
            elif self.strategy == ScalingStrategy.PREDICTIVE:
                strategies_to_use = ['predictive']
            elif self.strategy == ScalingStrategy.HYBRID:
                strategies_to_use = ['reactive', 'predictive']
            elif self.strategy == ScalingStrategy.REINFORCEMENT_LEARNING:
                strategies_to_use = ['reinforcement_learning']
            
            # Collect decisions from each strategy
            all_decisions = {}
            
            for strategy in strategies_to_use:
                try:
                    if strategy == 'reactive':
                        decisions = await self._reactive_scaling_decisions(provider_metrics)
                    elif strategy == 'predictive':
                        decisions = await self._predictive_scaling_decisions(
                            provider_metrics, future_predictions
                        )
                    elif strategy == 'reinforcement_learning':
                        decisions = await self._rl_scaling_decisions(provider_metrics)
                    
                    all_decisions[strategy] = decisions
                    
                except Exception as e:
                    logger.warning(f"Strategy {strategy} failed: {str(e)}")
            
            # Combine and optimize decisions
            if all_decisions:
                scaling_decisions = await self._combine_scaling_decisions(all_decisions)
            
            # Multi-objective optimization
            if self.multi_objective_optimization and scaling_decisions:
                scaling_decisions = await self._multi_objective_optimization(
                    scaling_decisions, provider_metrics
                )
            
            # Validate and filter decisions
            scaling_decisions = await self._validate_scaling_decisions(scaling_decisions)
            
            return scaling_decisions
            
        except Exception as e:
            logger.error(f"Advanced scaling decision failed: {str(e)}")
            return []

    async def _update_provider_states(self, metrics: Dict[str, Any]):
        """Update provider states with current metrics"""
        try:
            current_time = datetime.utcnow()
            
            for provider, provider_metrics in metrics.items():
                # Calculate scores
                performance_score = self._calculate_performance_score(provider_metrics)
                cost_score = self._calculate_cost_score(provider_metrics)
                health_score = self._calculate_health_score(provider_metrics)
                load_factor = self._calculate_load_factor(provider_metrics)
                
                # Update or create provider state
                if provider in self.provider_states:
                    state = self.provider_states[provider]
                    state.performance_score = performance_score
                    state.cost_score = cost_score
                    state.health_score = health_score
                    state.load_factor = load_factor
                else:
                    self.provider_states[provider] = ProviderState(
                        provider=provider,
                        current_weight=provider_metrics.get('weight', 0.5),
                        target_weight=provider_metrics.get('weight', 0.5),
                        performance_score=performance_score,
                        cost_score=cost_score,
                        health_score=health_score,
                        load_factor=load_factor,
                        prediction_confidence=0.5,
                        last_scaled=current_time,
                        scaling_trend="stable"
                    )
                
                # Update performance history
                self.performance_history[provider].append({
                    'timestamp': current_time,
                    'performance_score': performance_score,
                    'cost_score': cost_score,
                    'health_score': health_score,
                    'load_factor': load_factor,
                    'metrics': provider_metrics
                })
            
        except Exception as e:
            logger.error(f"Provider state update failed: {str(e)}")

    async def _get_performance_predictions(
        self,
        current_metrics: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Get performance predictions for providers"""
        try:
            # Check cache first
            cache_key = "performance_predictions"
            if cache_key in self.prediction_cache:
                predictions, timestamp = self.prediction_cache[cache_key]
                if (datetime.utcnow() - timestamp).seconds < 300:  # 5 minutes cache
                    return predictions
            
            # Prepare prediction features
            prediction_features = {
                'hour_of_day': datetime.utcnow().hour,
                'day_of_week': datetime.utcnow().weekday(),
                **current_metrics
            }
            
            # Get ML predictions
            predictions = await self.predictive_model.predict(prediction_features)
            
            # Cache predictions
            self.prediction_cache[cache_key] = (predictions, datetime.utcnow())
            
            return predictions
            
        except Exception as e:
            logger.error(f"Performance prediction failed: {str(e)}")
            return {}

    async def _reactive_scaling_decisions(
        self,
        metrics: Dict[str, Any]
    ) -> List[ScalingDecision]:
        """Make reactive scaling decisions based on current metrics"""
        decisions = []
        
        try:
            for provider, provider_metrics in metrics.items():
                state = self.provider_states.get(provider)
                if not state:
                    continue
                
                decision = await self._evaluate_reactive_scaling(provider, state, provider_metrics)
                if decision:
                    decisions.append(decision)
            
            return decisions
            
        except Exception as e:
            logger.error(f"Reactive scaling decisions failed: {str(e)}")
            return []

    async def _predictive_scaling_decisions(
        self,
        current_metrics: Dict[str, Any],
        predictions: Dict[str, Any]
    ) -> List[ScalingDecision]:
        """Make predictive scaling decisions based on forecasts"""
        decisions = []
        
        try:
            for provider in current_metrics:
                if provider not in predictions:
                    continue
                
                predicted_performance = predictions[provider]
                current_state = self.provider_states.get(provider)
                
                if not current_state:
                    continue
                
                decision = await self._evaluate_predictive_scaling(
                    provider, current_state, predicted_performance
                )
                if decision:
                    decisions.append(decision)
            
            return decisions
            
        except Exception as e:
            logger.error(f"Predictive scaling decisions failed: {str(e)}")
            return []

    async def _evaluate_reactive_scaling(
        self,
        provider: str,
        state: ProviderState,
        metrics: Dict[str, Any]
    ) -> Optional[ScalingDecision]:
        """Evaluate reactive scaling for a provider"""
        try:
            reasoning = []
            new_weight = state.current_weight
            action = "maintain"
            
            # Performance-based scaling
            if state.performance_score < 0.7:
                new_weight *= 0.8
                action = "scale_down"
                reasoning.append(f"Low performance score: {state.performance_score:.2f}")
            elif state.performance_score > 0.9:
                new_weight *= 1.2
                action = "scale_up"
                reasoning.append(f"High performance score: {state.performance_score:.2f}")
            
            # Health-based scaling
            if state.health_score < 0.6:
                new_weight *= 0.7
                action = "scale_down"
                reasoning.append(f"Low health score: {state.health_score:.2f}")
            
            # Load-based scaling
            if state.load_factor > 0.8:
                new_weight *= 0.9
                action = "scale_down"
                reasoning.append(f"High load factor: {state.load_factor:.2f}")
            elif state.load_factor < 0.3:
                new_weight *= 1.1
                action = "scale_up"
                reasoning.append(f"Low load factor: {state.load_factor:.2f}")
            
            # Apply constraints
            new_weight = max(self.parameters.min_weight, 
                           min(new_weight, self.parameters.max_weight))
            
            if abs(new_weight - state.current_weight) < 0.05:
                return None  # Change too small
            
            # Calculate expected impact
            expected_impact = {
                'performance_change': (new_weight - state.current_weight) * 0.1,
                'cost_change': (new_weight - state.current_weight) * state.cost_score * 0.1,
                'load_redistribution': (new_weight - state.current_weight) * 0.2
            }
            
            # Risk assessment
            risk_assessment = {
                'performance_risk': max(0, 0.7 - state.performance_score),
                'cost_risk': max(0, state.cost_score - 0.7),
                'change_magnitude_risk': abs(new_weight - state.current_weight) * 2
            }
            
            return ScalingDecision(
                provider=provider,
                action=action,
                current_weight=state.current_weight,
                new_weight=new_weight,
                confidence=0.8,
                reasoning=reasoning,
                expected_impact=expected_impact,
                risk_assessment=risk_assessment,
                timestamp=datetime.utcnow()
            )
            
        except Exception as e:
            logger.error(f"Reactive scaling evaluation failed for {provider}: {str(e)}")
            return None

    async def _multi_objective_optimization(
        self,
        decisions: List[ScalingDecision],
        metrics: Dict[str, Any]
    ) -> List[ScalingDecision]:
        """Optimize scaling decisions for multiple objectives"""
        try:
            if not decisions:
                return decisions
            
            optimized_decisions = []
            
            for decision in decisions:
                # Multi-objective score
                performance_impact = decision.expected_impact.get('performance_change', 0)
                cost_impact = decision.expected_impact.get('cost_change', 0)
                
                # Calculate multi-objective score
                if self.optimization_objective == OptimizationObjective.BALANCE_COST_PERFORMANCE:
                    score = (
                        self.optimization_weights['performance'] * performance_impact -
                        self.optimization_weights['cost'] * cost_impact
                    )
                elif self.optimization_objective == OptimizationObjective.MAXIMIZE_PERFORMANCE:
                    score = performance_impact
                elif self.optimization_objective == OptimizationObjective.MINIMIZE_COST:
                    score = -cost_impact
                else:
                    score = performance_impact - cost_impact
                
                # Only keep decisions with positive score
                if score > 0:
                    optimized_decisions.append(decision)
            
            return optimized_decisions
            
        except Exception as e:
            logger.error(f"Multi-objective optimization failed: {str(e)}")
            return decisions

    async def intelligent_load_balancing(
        self,
        request_context: Dict[str, Any]
    ) -> str:
        """Intelligent load balancing with multiple algorithms"""
        try:
            if self.load_balancer.algorithm == LoadBalancingAlgorithm.ADAPTIVE_WEIGHTED:
                return await self._adaptive_weighted_selection(request_context)
            elif self.load_balancer.algorithm == LoadBalancingAlgorithm.MACHINE_LEARNING:
                return await self._ml_based_selection(request_context)
            elif self.load_balancer.algorithm == LoadBalancingAlgorithm.RESPONSE_TIME_BASED:
                return await self._response_time_based_selection()
            elif self.load_balancer.algorithm == LoadBalancingAlgorithm.LEAST_CONNECTIONS:
                return await self._least_connections_selection()
            else:
                return await self._weighted_round_robin_selection()
                
        except Exception as e:
            logger.error(f"Intelligent load balancing failed: {str(e)}")
            return list(self.provider_states.keys())[0] if self.provider_states else ""

    async def _adaptive_weighted_selection(
        self,
        request_context: Dict[str, Any]
    ) -> str:
        """Adaptive weighted provider selection"""
        try:
            if not self.provider_states:
                return ""
            
            # Calculate adaptive weights
            adaptive_weights = {}
            
            for provider, state in self.provider_states.items():
                # Base weight from current configuration
                base_weight = state.current_weight
                
                # Adjust based on recent performance
                performance_factor = state.performance_score
                health_factor = state.health_score
                load_factor = 1.0 - state.load_factor  # Prefer less loaded
                
                # Context-based adjustments
                context_factor = 1.0
                if request_context.get('priority') == 'high':
                    context_factor = state.performance_score * 1.2
                elif request_context.get('cost_sensitive', False):
                    context_factor = state.cost_score
                
                # Combined adaptive weight
                adaptive_weight = (
                    base_weight * 
                    performance_factor * 
                    health_factor * 
                    load_factor * 
                    context_factor
                )
                
                adaptive_weights[provider] = adaptive_weight
            
            # Select provider based on adaptive weights
            if adaptive_weights:
                total_weight = sum(adaptive_weights.values())
                if total_weight > 0:
                    # Weighted random selection
                    rand_val = np.random.random() * total_weight
                    cumulative = 0
                    
                    for provider, weight in adaptive_weights.items():
                        cumulative += weight
                        if rand_val <= cumulative:
                            return provider
            
            # Fallback to highest weight
            return max(adaptive_weights.items(), key=lambda x: x[1])[0]
            
        except Exception as e:
            logger.error(f"Adaptive weighted selection failed: {str(e)}")
            return list(self.provider_states.keys())[0] if self.provider_states else ""

    async def get_scaling_recommendations(self) -> List[Dict[str, Any]]:
        """Get intelligent scaling recommendations"""
        try:
            recommendations = []
            
            for provider, state in self.provider_states.items():
                provider_recommendations = []
                
                # Performance recommendations
                if state.performance_score < 0.7:
                    provider_recommendations.append({
                        'type': 'performance',
                        'severity': 'high',
                        'message': f'Performance score {state.performance_score:.2f} is below optimal',
                        'suggestion': 'Consider reducing load or investigating performance issues'
                    })
                
                # Cost recommendations
                if state.cost_score > 0.8:
                    provider_recommendations.append({
                        'type': 'cost',
                        'severity': 'medium',
                        'message': f'Cost score {state.cost_score:.2f} is high',
                        'suggestion': 'Review pricing model and usage patterns'
                    })
                
                # Health recommendations
                if state.health_score < 0.6:
                    provider_recommendations.append({
                        'type': 'health',
                        'severity': 'critical',
                        'message': f'Health score {state.health_score:.2f} indicates issues',
                        'suggestion': 'Immediate investigation required'
                    })
                
                # Load recommendations
                if state.load_factor > 0.8:
                    provider_recommendations.append({
                        'type': 'load',
                        'severity': 'high',
                        'message': f'Load factor {state.load_factor:.2f} is very high',
                        'suggestion': 'Scale down or redistribute load'
                    })
                
                if provider_recommendations:
                    recommendations.append({
                        'provider': provider,
                        'recommendations': provider_recommendations,
                        'overall_score': (state.performance_score + state.health_score) / 2,
                        'priority': 'high' if any(r['severity'] == 'critical' for r in provider_recommendations) else 'medium'
                    })
            
            return sorted(recommendations, key=lambda x: x['overall_score'])
            
        except Exception as e:
            logger.error(f"Scaling recommendations failed: {str(e)}")
            return []

    async def optimize_system_configuration(self) -> Dict[str, Any]:
        """Optimize overall system configuration"""
        try:
            optimization_results = {
                'current_configuration': {},
                'recommended_configuration': {},
                'expected_improvements': {},
                'implementation_steps': []
            }
            
            # Current configuration
            optimization_results['current_configuration'] = {
                'provider_weights': {p: s.current_weight for p, s in self.provider_states.items()},
                'load_balancing_algorithm': self.load_balancer.algorithm.value,
                'scaling_strategy': self.strategy.value,
                'optimization_objective': self.optimization_objective.value
            }
            
            # Analyze current performance
            overall_performance = np.mean([s.performance_score for s in self.provider_states.values()])
            overall_cost = np.mean([s.cost_score for s in self.provider_states.values()])
            overall_health = np.mean([s.health_score for s in self.provider_states.values()])
            
            # Generate recommendations
            recommended_weights = await self._optimize_provider_weights()
            recommended_algorithm = await self._recommend_load_balancing_algorithm()
            
            optimization_results['recommended_configuration'] = {
                'provider_weights': recommended_weights,
                'load_balancing_algorithm': recommended_algorithm,
                'scaling_parameters': await self._optimize_scaling_parameters()
            }
            
            # Expected improvements
            optimization_results['expected_improvements'] = {
                'performance_improvement': 0.1,  # Estimated
                'cost_reduction': 0.05,
                'reliability_improvement': 0.08
            }
            
            # Implementation steps
            optimization_results['implementation_steps'] = [
                'Gradually adjust provider weights over 30 minutes',
                'Monitor system performance during transition',
                'Switch load balancing algorithm during low traffic period',
                'Update scaling parameters with new thresholds',
                'Validate improvements and rollback if necessary'
            ]
            
            return optimization_results
            
        except Exception as e:
            logger.error(f"System configuration optimization failed: {str(e)}")
            return {'error': str(e)}

    def _calculate_performance_score(self, metrics: Dict[str, Any]) -> float:
        """Calculate performance score from metrics"""
        success_rate = metrics.get('success_rate', 0.95)
        response_time = metrics.get('response_time', 1000)
        error_rate = metrics.get('error_rate', 0.05)
        
        # Normalize metrics
        success_score = success_rate
        speed_score = max(0, 1 - (response_time / 5000))  # 5s max
        error_score = max(0, 1 - (error_rate * 10))  # 10% max
        
        return (success_score * 0.4 + speed_score * 0.4 + error_score * 0.2)
    
    def _calculate_cost_score(self, metrics: Dict[str, Any]) -> float:
        """Calculate cost score (lower is better, but normalized to 0-1)"""
        cost_per_request = metrics.get('cost_per_request', 0.01)
        baseline_cost = 0.01  # Baseline cost
        
        # Normalize cost score (1.0 = baseline, higher = worse)
        cost_ratio = cost_per_request / baseline_cost
        return max(0, min(1, 2 - cost_ratio))  # Invert so lower cost = higher score
    
    def _calculate_health_score(self, metrics: Dict[str, Any]) -> float:
        """Calculate health score from various health indicators"""
        availability = metrics.get('availability', 0.99)
        circuit_breaker_state = metrics.get('circuit_breaker_state', 'closed')
        recent_errors = metrics.get('recent_error_count', 0)
        
        health_score = availability
        
        # Penalize circuit breaker issues
        if circuit_breaker_state == 'open':
            health_score *= 0.3
        elif circuit_breaker_state == 'half_open':
            health_score *= 0.7
        
        # Penalize recent errors
        error_penalty = min(0.5, recent_errors * 0.1)
        health_score *= (1 - error_penalty)
        
        return max(0, health_score)
    
    def _calculate_load_factor(self, metrics: Dict[str, Any]) -> float:
        """Calculate load factor (0-1, where 1 is fully loaded)"""
        active_requests = metrics.get('active_requests', 0)
        max_requests = metrics.get('max_concurrent_requests', 100)
        queue_length = metrics.get('queue_length', 0)
        
        request_factor = active_requests / max_requests if max_requests > 0 else 0
        queue_factor = min(1, queue_length / 50)  # 50 queue items = full load
        
        return min(1, request_factor + queue_factor * 0.5)

    async def get_system_performance_report(self) -> Dict[str, Any]:
        """Generate comprehensive system performance report"""
        try:
            report = {
                'summary': {},
                'provider_analysis': {},
                'scaling_analysis': {},
                'load_balancing_analysis': {},
                'recommendations': [],
                'trends': {},
                'alerts': []
            }
            
            # Summary statistics
            if self.provider_states:
                report['summary'] = {
                    'total_providers': len(self.provider_states),
                    'average_performance': np.mean([s.performance_score for s in self.provider_states.values()]),
                    'average_cost_score': np.mean([s.cost_score for s in self.provider_states.values()]),
                    'average_health_score': np.mean([s.health_score for s in self.provider_states.values()]),
                    'total_weight': sum([s.current_weight for s in self.provider_states.values()]),
                    'scaling_actions_today': len([d for d in self.scaling_history 
                                                if d.timestamp.date() == datetime.utcnow().date()])
                }
            
            # Provider analysis
            for provider, state in self.provider_states.items():
                report['provider_analysis'][provider] = {
                    'current_weight': state.current_weight,
                    'performance_score': state.performance_score,
                    'cost_score': state.cost_score,
                    'health_score': state.health_score,
                    'load_factor': state.load_factor,
                    'scaling_trend': state.scaling_trend,
                    'last_scaled': state.last_scaled.isoformat(),
                    'recommendation': 'optimal' if state.performance_score > 0.8 else 'needs_attention'
                }
            
            # Get recommendations
            report['recommendations'] = await self.get_scaling_recommendations()
            
            return report
            
        except Exception as e:
            logger.error(f"System performance report generation failed: {str(e)}")
            return {'error': str(e)}

    async def update_configuration(self, config: Dict[str, Any]) -> bool:
        """Update scaling configuration"""
        try:
            if 'scaling_strategy' in config:
                self.strategy = ScalingStrategy(config['scaling_strategy'])
            
            if 'optimization_objective' in config:
                self.optimization_objective = OptimizationObjective(config['optimization_objective'])
            
            if 'load_balancing_algorithm' in config:
                self.load_balancer.algorithm = LoadBalancingAlgorithm(config['load_balancing_algorithm'])
            
            if 'scaling_parameters' in config:
                params = config['scaling_parameters']
                for key, value in params.items():
                    if hasattr(self.parameters, key):
                        setattr(self.parameters, key, value)
            
            if 'optimization_weights' in config:
                self.optimization_weights.update(config['optimization_weights'])
            
            logger.info("Scaling configuration updated successfully")
            return True
            
        except Exception as e:
            logger.error(f"Configuration update failed: {str(e)}")
            return False 