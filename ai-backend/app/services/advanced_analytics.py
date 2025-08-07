"""
Advanced Analytics Service - Predictive Insights and Trend Analysis
Provides comprehensive analytics, machine learning insights, and system optimization
"""

from typing import Dict, List, Optional, Union, Any, Tuple
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from dataclasses import dataclass, asdict
from enum import Enum
import structlog
from collections import defaultdict, deque
import json
import asyncio

# Machine Learning imports
try:
    from sklearn.cluster import KMeans, DBSCAN
    from sklearn.preprocessing import StandardScaler, MinMaxScaler
    from sklearn.ensemble import IsolationForest, RandomForestRegressor
    from sklearn.metrics import silhouette_score
    from sklearn.decomposition import PCA
    from sklearn.linear_model import LinearRegression
    from sklearn.model_selection import train_test_split
    SKLEARN_AVAILABLE = True
except ImportError:
    SKLEARN_AVAILABLE = False
    print("Warning: scikit-learn not available. Some analytics features will be limited.")

try:
    import tensorflow as tf
    from tensorflow import keras
    TENSORFLOW_AVAILABLE = True
except ImportError:
    TENSORFLOW_AVAILABLE = False
    print("Warning: TensorFlow not available. Deep learning features will be limited.")

logger = structlog.get_logger()

class AnalyticsMetric(Enum):
    RESPONSE_TIME = "response_time"
    SUCCESS_RATE = "success_rate"
    ERROR_RATE = "error_rate"
    COST_PER_REQUEST = "cost_per_request"
    ACCURACY = "accuracy"
    THROUGHPUT = "throughput"
    USER_SATISFACTION = "user_satisfaction"

class TrendDirection(Enum):
    INCREASING = "increasing"
    DECREASING = "decreasing"
    STABLE = "stable"
    VOLATILE = "volatile"

class AnomalyType(Enum):
    OUTLIER = "outlier"
    DRIFT = "drift"
    SPIKE = "spike"
    DROP = "drop"

@dataclass
class TrendAnalysis:
    metric: str
    direction: TrendDirection
    strength: float  # 0-1, where 1 is very strong trend
    confidence: float  # 0-1, confidence in the trend
    change_rate: float  # percentage change per time unit
    seasonal_pattern: Optional[Dict[str, float]] = None
    forecast: Optional[List[float]] = None

@dataclass
class AnomalyDetection:
    timestamp: datetime
    metric: str
    value: float
    expected_value: float
    anomaly_score: float
    anomaly_type: AnomalyType
    severity: str  # low, medium, high, critical

@dataclass
class PredictiveInsight:
    provider: str
    prediction_type: str
    prediction: Dict[str, Any]
    confidence: float
    time_horizon: str
    recommendations: List[str]

class AdvancedAnalytics:
    def __init__(self):
        self.scaler = StandardScaler() if SKLEARN_AVAILABLE else None
        self.anomaly_detector = IsolationForest(contamination=0.1) if SKLEARN_AVAILABLE else None
        self.metrics_history: Dict[str, deque] = defaultdict(lambda: deque(maxlen=1000))
        self.trend_models: Dict[str, Any] = {}
        self.prediction_models: Dict[str, Any] = {}
        
        # Analytics configuration
        self.config = {
            'anomaly_threshold': 0.05,
            'trend_window': 24,  # hours
            'prediction_horizon': 7,  # days
            'min_data_points': 10
        }
        
        # Initialize models
        if SKLEARN_AVAILABLE:
            self._initialize_models()

    def _initialize_models(self):
        """Initialize machine learning models"""
        try:
            # Anomaly detection model
            self.anomaly_detector = IsolationForest(
                contamination=self.config['anomaly_threshold'],
                random_state=42
            )
            
            # Trend analysis models for different metrics
            for metric in AnalyticsMetric:
                self.trend_models[metric.value] = {
                    'linear': LinearRegression(),
                    'forest': RandomForestRegressor(n_estimators=100, random_state=42)
                }
            
            logger.info("Analytics models initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize analytics models: {str(e)}")

    async def analyze_provider_performance(
        self,
        provider_metrics: Dict[str, List[Dict]],
        time_window: str = '24h'
    ) -> Dict[str, Any]:
        """Comprehensive provider performance analysis"""
        try:
            # Convert to DataFrame for analysis
            df = self._prepare_dataframe(provider_metrics)
            
            if df.empty:
                return {'error': 'No data available for analysis'}
            
            analysis_results = {
                'performance_trends': await self._analyze_trends(df),
                'anomaly_detection': await self._detect_anomalies(df),
                'provider_correlations': self._analyze_correlations(df),
                'cost_efficiency': self._analyze_cost_efficiency(df),
                'quality_metrics': self._analyze_quality_metrics(df),
                'predictive_insights': await self._generate_predictive_insights(df),
                'optimization_recommendations': await self._generate_optimization_recommendations(df),
                'comparative_analysis': self._comparative_provider_analysis(df)
            }
            
            return analysis_results
            
        except Exception as e:
            logger.error(f"Provider performance analysis failed: {str(e)}")
            return {'error': str(e)}

    def _prepare_dataframe(self, provider_metrics: Dict[str, List[Dict]]) -> pd.DataFrame:
        """Prepare and clean data for analysis"""
        try:
            all_data = []
            
            for provider, metrics_list in provider_metrics.items():
                for metric in metrics_list:
                    metric['provider'] = provider
                    metric['timestamp'] = pd.to_datetime(metric.get('timestamp', datetime.utcnow()))
                    all_data.append(metric)
            
            df = pd.DataFrame(all_data)
            
            if df.empty:
                return df
            
            # Clean and validate data
            df = df.dropna(subset=['timestamp'])
            df = df.sort_values('timestamp')
            
            # Add time-based features
            df['hour'] = df['timestamp'].dt.hour
            df['day_of_week'] = df['timestamp'].dt.dayofweek
            df['is_weekend'] = df['day_of_week'].isin([5, 6])
            
            return df
            
        except Exception as e:
            logger.error(f"DataFrame preparation failed: {str(e)}")
            return pd.DataFrame()

    async def _analyze_trends(self, df: pd.DataFrame) -> Dict[str, TrendAnalysis]:
        """Analyze performance trends using time series analysis"""
        trends = {}
        
        try:
            numeric_columns = df.select_dtypes(include=[np.number]).columns
            
            for column in numeric_columns:
                if column in ['hour', 'day_of_week', 'is_weekend']:
                    continue
                
                trend_analysis = await self._analyze_metric_trend(df, column)
                if trend_analysis:
                    trends[column] = trend_analysis
            
            return trends
            
        except Exception as e:
            logger.error(f"Trend analysis failed: {str(e)}")
            return {}

    async def _analyze_metric_trend(
        self,
        df: pd.DataFrame,
        metric: str
    ) -> Optional[TrendAnalysis]:
        """Analyze trend for a specific metric"""
        try:
            if metric not in df.columns or df[metric].empty:
                return None
            
            # Prepare time series data
            time_series = df.groupby('timestamp')[metric].mean().sort_index()
            
            if len(time_series) < self.config['min_data_points']:
                return None
            
            # Calculate rolling averages
            rolling_mean = time_series.rolling(window=min(24, len(time_series)//2)).mean()
            
            # Determine trend direction and strength
            recent_values = rolling_mean.tail(10).values
            if len(recent_values) < 2:
                return None
            
            # Linear regression for trend
            X = np.arange(len(recent_values)).reshape(-1, 1)
            y = recent_values
            
            if SKLEARN_AVAILABLE:
                model = LinearRegression()
                model.fit(X, y)
                slope = model.coef_[0]
                r_squared = model.score(X, y)
            else:
                # Simple slope calculation
                slope = (recent_values[-1] - recent_values[0]) / len(recent_values)
                r_squared = 0.5  # Default confidence
            
            # Determine trend characteristics
            if abs(slope) < 0.01:
                direction = TrendDirection.STABLE
            elif slope > 0:
                direction = TrendDirection.INCREASING
            else:
                direction = TrendDirection.DECREASING
            
            # Check for volatility
            volatility = np.std(recent_values) / np.mean(recent_values) if np.mean(recent_values) != 0 else 0
            if volatility > 0.2:
                direction = TrendDirection.VOLATILE
            
            # Calculate change rate
            if len(time_series) > 1:
                change_rate = ((time_series.iloc[-1] - time_series.iloc[0]) / time_series.iloc[0]) * 100
            else:
                change_rate = 0.0
            
            # Detect seasonal patterns
            seasonal_pattern = self._detect_seasonal_pattern(time_series)
            
            # Generate forecast
            forecast = await self._generate_metric_forecast(time_series, metric)
            
            return TrendAnalysis(
                metric=metric,
                direction=direction,
                strength=min(abs(slope) * 100, 1.0),
                confidence=r_squared,
                change_rate=change_rate,
                seasonal_pattern=seasonal_pattern,
                forecast=forecast
            )
            
        except Exception as e:
            logger.error(f"Metric trend analysis failed for {metric}: {str(e)}")
            return None

    def _detect_seasonal_pattern(self, time_series: pd.Series) -> Dict[str, float]:
        """Detect seasonal patterns in time series"""
        try:
            if len(time_series) < 24:  # Need at least 24 points for hourly patterns
                return {}
            
            # Convert to hourly data if possible
            hourly_data = time_series.groupby(time_series.index.hour).mean()
            
            # Calculate pattern strength
            pattern_strength = np.std(hourly_data) / np.mean(hourly_data) if np.mean(hourly_data) != 0 else 0
            
            return {
                'has_pattern': pattern_strength > 0.1,
                'strength': float(pattern_strength),
                'peak_hour': int(hourly_data.idxmax()),
                'low_hour': int(hourly_data.idxmin())
            }
            
        except Exception as e:
            logger.error(f"Seasonal pattern detection failed: {str(e)}")
            return {}

    async def _generate_metric_forecast(
        self,
        time_series: pd.Series,
        metric: str
    ) -> List[float]:
        """Generate forecast for metric"""
        try:
            if not SKLEARN_AVAILABLE or len(time_series) < 10:
                return []
            
            # Prepare data for forecasting
            values = time_series.values
            X = np.arange(len(values)).reshape(-1, 1)
            y = values
            
            # Use Random Forest for forecasting
            model = RandomForestRegressor(n_estimators=50, random_state=42)
            model.fit(X, y)
            
            # Generate forecast for next 24 hours
            future_X = np.arange(len(values), len(values) + 24).reshape(-1, 1)
            forecast = model.predict(future_X)
            
            return forecast.tolist()
            
        except Exception as e:
            logger.error(f"Metric forecasting failed for {metric}: {str(e)}")
            return []

    async def _detect_anomalies(self, df: pd.DataFrame) -> List[AnomalyDetection]:
        """Detect anomalies in provider metrics"""
        anomalies = []
        
        try:
            if not SKLEARN_AVAILABLE or df.empty:
                return anomalies
            
            numeric_columns = df.select_dtypes(include=[np.number]).columns
            
            for provider in df['provider'].unique():
                provider_data = df[df['provider'] == provider]
                
                for column in numeric_columns:
                    if column in ['hour', 'day_of_week', 'is_weekend'] or column not in provider_data.columns:
                        continue
                    
                    provider_anomalies = await self._detect_metric_anomalies(
                        provider_data,
                        column,
                        provider
                    )
                    anomalies.extend(provider_anomalies)
            
            return sorted(anomalies, key=lambda x: x.timestamp, reverse=True)
            
        except Exception as e:
            logger.error(f"Anomaly detection failed: {str(e)}")
            return []

    async def _detect_metric_anomalies(
        self,
        data: pd.DataFrame,
        metric: str,
        provider: str
    ) -> List[AnomalyDetection]:
        """Detect anomalies for a specific metric and provider"""
        anomalies = []
        
        try:
            if metric not in data.columns or data[metric].empty:
                return anomalies
            
            values = data[metric].values
            timestamps = data['timestamp'].values
            
            if len(values) < 5:
                return anomalies
            
            # Statistical anomaly detection
            mean_val = np.mean(values)
            std_val = np.std(values)
            
            # Z-score based detection
            z_scores = np.abs((values - mean_val) / std_val) if std_val > 0 else np.zeros_like(values)
            
            # Isolation Forest for more sophisticated detection
            if len(values) > 10:
                detector = IsolationForest(contamination=0.1, random_state=42)
                anomaly_scores = detector.fit_predict(values.reshape(-1, 1))
                outlier_scores = detector.decision_function(values.reshape(-1, 1))
            else:
                anomaly_scores = np.ones_like(values)
                outlier_scores = np.zeros_like(values)
            
            for i, (timestamp, value, z_score, anomaly_score, outlier_score) in enumerate(
                zip(timestamps, values, z_scores, anomaly_scores, outlier_scores)
            ):
                is_anomaly = False
                anomaly_type = None
                severity = "low"
                
                # Check for statistical outliers
                if z_score > 3:
                    is_anomaly = True
                    anomaly_type = AnomalyType.OUTLIER
                    severity = "high" if z_score > 4 else "medium"
                
                # Check for ML-detected anomalies
                elif anomaly_score == -1:
                    is_anomaly = True
                    anomaly_type = AnomalyType.OUTLIER
                    severity = "critical" if outlier_score < -0.5 else "medium"
                
                # Check for spikes/drops
                if i > 0:
                    prev_value = values[i-1]
                    change_ratio = abs(value - prev_value) / prev_value if prev_value != 0 else 0
                    
                    if change_ratio > 0.5:  # 50% change
                        is_anomaly = True
                        anomaly_type = AnomalyType.SPIKE if value > prev_value else AnomalyType.DROP
                        severity = "critical" if change_ratio > 1.0 else "high"
                
                if is_anomaly:
                    anomalies.append(AnomalyDetection(
                        timestamp=pd.to_datetime(timestamp),
                        metric=metric,
                        value=float(value),
                        expected_value=float(mean_val),
                        anomaly_score=float(abs(outlier_score)),
                        anomaly_type=anomaly_type,
                        severity=severity
                    ))
            
            return anomalies
            
        except Exception as e:
            logger.error(f"Metric anomaly detection failed: {str(e)}")
            return []

    def _analyze_correlations(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Analyze correlations between different metrics"""
        try:
            if df.empty:
                return {}
            
            numeric_columns = df.select_dtypes(include=[np.number]).columns
            correlation_matrix = df[numeric_columns].corr()
            
            # Find strong correlations
            strong_correlations = []
            for i in range(len(correlation_matrix.columns)):
                for j in range(i+1, len(correlation_matrix.columns)):
                    corr_value = correlation_matrix.iloc[i, j]
                    if abs(corr_value) > 0.7:  # Strong correlation
                        strong_correlations.append({
                            'metric1': correlation_matrix.columns[i],
                            'metric2': correlation_matrix.columns[j],
                            'correlation': float(corr_value),
                            'strength': 'strong' if abs(corr_value) > 0.8 else 'moderate'
                        })
            
            return {
                'correlation_matrix': correlation_matrix.to_dict(),
                'strong_correlations': strong_correlations,
                'insights': self._generate_correlation_insights(strong_correlations)
            }
            
        except Exception as e:
            logger.error(f"Correlation analysis failed: {str(e)}")
            return {}

    def _generate_correlation_insights(self, correlations: List[Dict]) -> List[str]:
        """Generate insights from correlation analysis"""
        insights = []
        
        for corr in correlations:
            if corr['correlation'] > 0.7:
                insights.append(
                    f"Strong positive correlation between {corr['metric1']} and {corr['metric2']} "
                    f"({corr['correlation']:.2f}). Improving one may improve the other."
                )
            elif corr['correlation'] < -0.7:
                insights.append(
                    f"Strong negative correlation between {corr['metric1']} and {corr['metric2']} "
                    f"({corr['correlation']:.2f}). There's a trade-off between these metrics."
                )
        
        return insights

    def _analyze_cost_efficiency(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Analyze cost efficiency across providers"""
        try:
            if 'cost_per_request' not in df.columns or 'provider' not in df.columns:
                return {}
            
            cost_analysis = {}
            
            for provider in df['provider'].unique():
                provider_data = df[df['provider'] == provider]
                
                if 'cost_per_request' in provider_data.columns:
                    avg_cost = provider_data['cost_per_request'].mean()
                    cost_trend = self._calculate_simple_trend(provider_data['cost_per_request'])
                    
                    # Calculate cost efficiency score
                    success_rate = provider_data.get('success_rate', pd.Series([1.0])).mean()
                    response_time = provider_data.get('response_time', pd.Series([1000])).mean()
                    
                    # Efficiency = (Success Rate / Cost) * (1 / Response Time)
                    efficiency_score = (success_rate / max(avg_cost, 0.001)) * (1000 / max(response_time, 100))
                    
                    cost_analysis[provider] = {
                        'average_cost': float(avg_cost),
                        'cost_trend': cost_trend,
                        'efficiency_score': float(efficiency_score),
                        'cost_per_success': float(avg_cost / max(success_rate, 0.01))
                    }
            
            # Rank providers by efficiency
            if cost_analysis:
                ranked_providers = sorted(
                    cost_analysis.items(),
                    key=lambda x: x[1]['efficiency_score'],
                    reverse=True
                )
                
                return {
                    'provider_analysis': cost_analysis,
                    'efficiency_ranking': [{'provider': p, **data} for p, data in ranked_providers],
                    'most_efficient': ranked_providers[0][0] if ranked_providers else None,
                    'least_efficient': ranked_providers[-1][0] if ranked_providers else None
                }
            
            return cost_analysis
            
        except Exception as e:
            logger.error(f"Cost efficiency analysis failed: {str(e)}")
            return {}

    def _calculate_simple_trend(self, series: pd.Series) -> str:
        """Calculate simple trend direction"""
        if len(series) < 2:
            return "stable"
        
        first_half = series.iloc[:len(series)//2].mean()
        second_half = series.iloc[len(series)//2:].mean()
        
        change = (second_half - first_half) / first_half if first_half != 0 else 0
        
        if change > 0.05:
            return "increasing"
        elif change < -0.05:
            return "decreasing"
        else:
            return "stable"

    def _analyze_quality_metrics(self, df: pd.DataFrame) -> Dict[str, float]:
        """Analyze quality metrics for each provider"""
        quality_metrics = {}
        
        try:
            for provider in df['provider'].unique():
                provider_data = df[df['provider'] == provider]
                
                # Calculate composite quality score
                success_rate = provider_data.get('success_rate', pd.Series([0.8])).mean()
                response_time = provider_data.get('response_time', pd.Series([2000])).mean()
                error_rate = provider_data.get('error_rate', pd.Series([0.1])).mean()
                accuracy = provider_data.get('accuracy', pd.Series([0.85])).mean()
                
                quality_score = self._calculate_quality_score(
                    success_rate, response_time, error_rate, accuracy
                )
                
                quality_metrics[provider] = float(quality_score)
            
            return quality_metrics
            
        except Exception as e:
            logger.error(f"Quality metrics analysis failed: {str(e)}")
            return {}

    def _calculate_quality_score(
        self,
        success_rate: float,
        response_time: float,
        error_rate: float,
        accuracy: float
    ) -> float:
        """Calculate composite quality score"""
        # Normalize metrics (0-1 scale)
        success_norm = min(success_rate, 1.0)
        response_norm = max(0, 1.0 - (response_time / 5000))  # 5s max
        error_norm = max(0, 1.0 - (error_rate * 10))  # 10% max error
        accuracy_norm = min(accuracy, 1.0)
        
        # Weighted average
        weights = [0.3, 0.2, 0.2, 0.3]  # success, response, error, accuracy
        quality_score = (
            weights[0] * success_norm +
            weights[1] * response_norm +
            weights[2] * error_norm +
            weights[3] * accuracy_norm
        )
        
        return quality_score

    async def _generate_predictive_insights(self, df: pd.DataFrame) -> List[PredictiveInsight]:
        """Generate predictive insights using machine learning"""
        insights = []
        
        try:
            if not SKLEARN_AVAILABLE or df.empty:
                return insights
            
            for provider in df['provider'].unique():
                provider_data = df[df['provider'] == provider]
                
                if len(provider_data) < 20:  # Need sufficient data
                    continue
                
                # Predict future performance
                performance_forecast = await self._forecast_provider_performance(provider_data)
                
                # Assess risk factors
                risk_assessment = self._assess_provider_risk(provider_data)
                
                # Generate recommendations
                recommendations = self._generate_provider_recommendations(
                    provider_data,
                    performance_forecast,
                    risk_assessment
                )
                
                insight = PredictiveInsight(
                    provider=provider,
                    prediction_type="performance_forecast",
                    prediction={
                        'performance_forecast': performance_forecast,
                        'risk_assessment': risk_assessment
                    },
                    confidence=0.75,  # Default confidence
                    time_horizon="7_days",
                    recommendations=recommendations
                )
                
                insights.append(insight)
            
            return insights
            
        except Exception as e:
            logger.error(f"Predictive insights generation failed: {str(e)}")
            return []

    async def _forecast_provider_performance(self, provider_data: pd.DataFrame) -> Dict[str, Any]:
        """Forecast provider performance metrics"""
        try:
            forecasts = {}
            
            metrics_to_forecast = ['success_rate', 'response_time', 'error_rate']
            
            for metric in metrics_to_forecast:
                if metric in provider_data.columns:
                    values = provider_data[metric].values
                    
                    if len(values) >= 10:
                        # Simple trend-based forecast
                        recent_trend = np.mean(np.diff(values[-10:]))
                        current_value = values[-1]
                        
                        # Forecast next 7 days (assuming daily data)
                        forecast = [current_value + (i * recent_trend) for i in range(1, 8)]
                        
                        forecasts[metric] = {
                            'current_value': float(current_value),
                            'trend': float(recent_trend),
                            'forecast': [float(f) for f in forecast],
                            'confidence': 0.7
                        }
            
            return forecasts
            
        except Exception as e:
            logger.error(f"Performance forecasting failed: {str(e)}")
            return {}

    def _assess_provider_risk(self, provider_data: pd.DataFrame) -> Dict[str, Any]:
        """Assess risk factors for provider"""
        try:
            risk_factors = {}
            
            # Volatility risk
            if 'response_time' in provider_data.columns:
                response_times = provider_data['response_time'].values
                volatility = np.std(response_times) / np.mean(response_times) if np.mean(response_times) > 0 else 0
                risk_factors['volatility_risk'] = {
                    'score': min(volatility * 10, 1.0),  # Scale to 0-1
                    'level': 'high' if volatility > 0.3 else 'medium' if volatility > 0.1 else 'low'
                }
            
            # Error rate risk
            if 'error_rate' in provider_data.columns:
                error_rate = provider_data['error_rate'].mean()
                risk_factors['error_risk'] = {
                    'score': min(error_rate * 10, 1.0),
                    'level': 'high' if error_rate > 0.1 else 'medium' if error_rate > 0.05 else 'low'
                }
            
            # Cost escalation risk
            if 'cost_per_request' in provider_data.columns:
                costs = provider_data['cost_per_request'].values
                if len(costs) > 1:
                    cost_trend = (costs[-1] - costs[0]) / costs[0] if costs[0] > 0 else 0
                    risk_factors['cost_risk'] = {
                        'score': max(0, cost_trend),
                        'level': 'high' if cost_trend > 0.2 else 'medium' if cost_trend > 0.1 else 'low'
                    }
            
            # Overall risk score
            risk_scores = [factor['score'] for factor in risk_factors.values()]
            overall_risk = np.mean(risk_scores) if risk_scores else 0
            
            risk_factors['overall_risk'] = {
                'score': float(overall_risk),
                'level': 'high' if overall_risk > 0.7 else 'medium' if overall_risk > 0.3 else 'low'
            }
            
            return risk_factors
            
        except Exception as e:
            logger.error(f"Risk assessment failed: {str(e)}")
            return {}

    def _generate_provider_recommendations(
        self,
        provider_data: pd.DataFrame,
        forecast: Dict[str, Any],
        risk_assessment: Dict[str, Any]
    ) -> List[str]:
        """Generate optimization recommendations for provider"""
        recommendations = []
        
        try:
            # Response time recommendations
            if 'response_time' in forecast:
                forecast_data = forecast['response_time']
                if forecast_data['trend'] > 100:  # Increasing response time
                    recommendations.append(
                        "Response times are trending upward. Consider reducing load or optimizing requests."
                    )
            
            # Error rate recommendations
            if 'error_rate' in forecast:
                forecast_data = forecast['error_rate']
                if forecast_data['current_value'] > 0.05:
                    recommendations.append(
                        "Error rate is above 5%. Implement additional error handling and monitoring."
                    )
            
            # Risk-based recommendations
            overall_risk = risk_assessment.get('overall_risk', {})
            if overall_risk.get('level') == 'high':
                recommendations.append(
                    "High risk detected. Consider implementing circuit breakers and fallback mechanisms."
                )
            
            # Cost recommendations
            cost_risk = risk_assessment.get('cost_risk', {})
            if cost_risk.get('level') == 'high':
                recommendations.append(
                    "Cost escalation detected. Review pricing model and optimize usage patterns."
                )
            
            return recommendations
            
        except Exception as e:
            logger.error(f"Recommendation generation failed: {str(e)}")
            return []

    async def _generate_optimization_recommendations(self, df: pd.DataFrame) -> List[Dict[str, Any]]:
        """Generate system-wide optimization recommendations"""
        recommendations = []
        
        try:
            # Analyze overall system performance
            avg_response_time = df.get('response_time', pd.Series([1000])).mean()
            avg_error_rate = df.get('error_rate', pd.Series([0.05])).mean()
            avg_cost = df.get('cost_per_request', pd.Series([0.01])).mean()
            
            # Response time optimization
            if avg_response_time > 2000:
                recommendations.append({
                    'type': 'performance',
                    'priority': 'high',
                    'title': 'Optimize Response Times',
                    'description': f'Average response time is {avg_response_time:.0f}ms. Consider load balancing and caching.',
                    'impact': 'high',
                    'effort': 'medium'
                })
            
            # Error rate optimization
            if avg_error_rate > 0.05:
                recommendations.append({
                    'type': 'reliability',
                    'priority': 'high',
                    'title': 'Reduce Error Rates',
                    'description': f'Error rate is {avg_error_rate:.1%}. Implement better error handling.',
                    'impact': 'high',
                    'effort': 'medium'
                })
            
            # Cost optimization
            if avg_cost > 0.05:
                recommendations.append({
                    'type': 'cost',
                    'priority': 'medium',
                    'title': 'Optimize Costs',
                    'description': f'Average cost per request is ${avg_cost:.3f}. Review provider selection.',
                    'impact': 'medium',
                    'effort': 'low'
                })
            
            return recommendations
            
        except Exception as e:
            logger.error(f"Optimization recommendations failed: {str(e)}")
            return []

    def _comparative_provider_analysis(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Comparative analysis across providers"""
        try:
            comparison = {}
            
            metrics = ['success_rate', 'response_time', 'error_rate', 'cost_per_request']
            
            for metric in metrics:
                if metric in df.columns:
                    provider_stats = df.groupby('provider')[metric].agg(['mean', 'std', 'min', 'max'])
                    comparison[metric] = provider_stats.to_dict()
            
            # Best and worst performers
            if 'success_rate' in comparison:
                success_rates = {
                    provider: stats['mean'] 
                    for provider, stats in comparison['success_rate'].items()
                }
                comparison['best_success_rate'] = max(success_rates.items(), key=lambda x: x[1])
                comparison['worst_success_rate'] = min(success_rates.items(), key=lambda x: x[1])
            
            return comparison
            
        except Exception as e:
            logger.error(f"Comparative analysis failed: {str(e)}")
            return {}

    async def get_real_time_insights(self) -> Dict[str, Any]:
        """Get real-time analytics insights"""
        try:
            # This would typically pull from recent data
            insights = {
                'current_status': 'healthy',
                'active_alerts': 0,
                'performance_trend': 'stable',
                'cost_trend': 'stable',
                'recommendations_count': 0,
                'last_updated': datetime.utcnow().isoformat()
            }
            
            return insights
            
        except Exception as e:
            logger.error(f"Real-time insights failed: {str(e)}")
            return {'error': str(e)}

    def get_analytics_summary(self) -> Dict[str, Any]:
        """Get summary of analytics capabilities and status"""
        return {
            'sklearn_available': SKLEARN_AVAILABLE,
            'tensorflow_available': TENSORFLOW_AVAILABLE,
            'models_initialized': len(self.trend_models) > 0,
            'metrics_tracked': len(self.metrics_history),
            'config': self.config,
            'capabilities': {
                'trend_analysis': True,
                'anomaly_detection': SKLEARN_AVAILABLE,
                'predictive_insights': SKLEARN_AVAILABLE,
                'correlation_analysis': True,
                'cost_optimization': True,
                'real_time_monitoring': True
            }
        } 