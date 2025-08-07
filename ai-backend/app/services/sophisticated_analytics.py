"""
Sophisticated Analytics Service - Advanced ML and Statistical Analysis
Provides cutting-edge analytics with deep learning, time series forecasting, and advanced statistical models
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
import pickle
from pathlib import Path
import warnings
warnings.filterwarnings('ignore')

# Advanced ML imports
try:
    from sklearn.ensemble import IsolationForest, RandomForestRegressor, GradientBoostingRegressor
    from sklearn.cluster import DBSCAN, KMeans
    from sklearn.preprocessing import StandardScaler, RobustScaler, MinMaxScaler
    from sklearn.decomposition import PCA, FastICA
    from sklearn.manifold import TSNE
    from sklearn.metrics import silhouette_score, calinski_harabasz_score
    from sklearn.model_selection import train_test_split, GridSearchCV
    from sklearn.linear_model import Ridge, Lasso, ElasticNet
    from sklearn.svm import SVR
    from sklearn.neural_network import MLPRegressor
    from sklearn.pipeline import Pipeline
    from sklearn.feature_selection import SelectKBest, f_regression
    SKLEARN_AVAILABLE = True
except ImportError:
    SKLEARN_AVAILABLE = False

try:
    import tensorflow as tf
    from tensorflow import keras
    from tensorflow.keras import layers, models, callbacks
    from tensorflow.keras.optimizers import Adam, RMSprop
    TENSORFLOW_AVAILABLE = True
except ImportError:
    TENSORFLOW_AVAILABLE = False

try:
    from statsmodels.tsa.arima.model import ARIMA
    from statsmodels.tsa.seasonal import seasonal_decompose
    from statsmodels.tsa.holtwinters import ExponentialSmoothing
    from statsmodels.stats.diagnostic import acorr_ljungbox
    from statsmodels.tsa.stattools import adfuller, kpss
    STATSMODELS_AVAILABLE = True
except ImportError:
    STATSMODELS_AVAILABLE = False

try:
    from scipy import stats
    from scipy.signal import find_peaks, savgol_filter
    from scipy.cluster.hierarchy import dendrogram, linkage, fcluster
    from scipy.spatial.distance import pdist, squareform
    SCIPY_AVAILABLE = True
except ImportError:
    SCIPY_AVAILABLE = False

logger = structlog.get_logger()

class ModelType(Enum):
    LINEAR_REGRESSION = "linear_regression"
    RANDOM_FOREST = "random_forest"
    GRADIENT_BOOSTING = "gradient_boosting"
    NEURAL_NETWORK = "neural_network"
    LSTM = "lstm"
    ARIMA = "arima"
    EXPONENTIAL_SMOOTHING = "exponential_smoothing"
    ENSEMBLE = "ensemble"

class AnalysisType(Enum):
    TIME_SERIES = "time_series"
    ANOMALY_DETECTION = "anomaly_detection"
    CLUSTERING = "clustering"
    CLASSIFICATION = "classification"
    REGRESSION = "regression"
    FORECASTING = "forecasting"
    PATTERN_RECOGNITION = "pattern_recognition"

@dataclass
class ModelPerformance:
    model_type: str
    mae: float
    mse: float
    rmse: float
    r2_score: float
    mape: float
    training_time: float
    prediction_time: float
    feature_importance: Dict[str, float] = None

@dataclass
class ForecastResult:
    predictions: List[float]
    confidence_intervals: List[Tuple[float, float]]
    model_performance: ModelPerformance
    forecast_horizon: int
    seasonality_detected: bool
    trend_component: List[float] = None
    seasonal_component: List[float] = None

@dataclass
class AnomalyResult:
    anomalies: List[Dict[str, Any]]
    anomaly_scores: List[float]
    threshold: float
    detection_method: str
    contamination_rate: float
    feature_contributions: Dict[str, List[float]] = None

@dataclass
class ClusteringResult:
    cluster_labels: List[int]
    cluster_centers: List[List[float]]
    silhouette_score: float
    calinski_harabasz_score: float
    n_clusters: int
    cluster_characteristics: Dict[int, Dict[str, Any]] = None

class SophisticatedAnalytics:
    def __init__(self, model_cache_dir: str = "models/cache"):
        self.model_cache_dir = Path(model_cache_dir)
        self.model_cache_dir.mkdir(parents=True, exist_ok=True)
        
        # Model registry
        self.trained_models: Dict[str, Any] = {}
        self.model_performance: Dict[str, ModelPerformance] = {}
        
        # Feature engineering components
        self.scalers: Dict[str, Any] = {}
        self.feature_selectors: Dict[str, Any] = {}
        
        # Time series components
        self.seasonal_decompositions: Dict[str, Any] = {}
        self.trend_models: Dict[str, Any] = {}
        
        # Advanced analytics configuration
        self.config = {
            'ensemble_models': ['random_forest', 'gradient_boosting', 'neural_network'],
            'time_series_models': ['arima', 'exponential_smoothing', 'lstm'],
            'anomaly_methods': ['isolation_forest', 'local_outlier_factor', 'one_class_svm'],
            'clustering_algorithms': ['kmeans', 'dbscan', 'hierarchical'],
            'forecast_horizon_days': [1, 7, 30],
            'confidence_levels': [0.8, 0.9, 0.95, 0.99],
            'cross_validation_folds': 5,
            'hyperparameter_tuning': True,
            'feature_selection': True,
            'automatic_model_selection': True
        }
        
        # Initialize models
        self._initialize_models()

    def _initialize_models(self):
        """Initialize and configure ML models"""
        try:
            if SKLEARN_AVAILABLE:
                # Regression models
                self.regression_models = {
                    'linear': Ridge(alpha=1.0),
                    'lasso': Lasso(alpha=1.0),
                    'elastic_net': ElasticNet(alpha=1.0, l1_ratio=0.5),
                    'random_forest': RandomForestRegressor(
                        n_estimators=100,
                        max_depth=10,
                        random_state=42,
                        n_jobs=-1
                    ),
                    'gradient_boosting': GradientBoostingRegressor(
                        n_estimators=100,
                        max_depth=6,
                        learning_rate=0.1,
                        random_state=42
                    ),
                    'svr': SVR(kernel='rbf', C=1.0, gamma='scale'),
                    'mlp': MLPRegressor(
                        hidden_layer_sizes=(100, 50),
                        max_iter=500,
                        random_state=42
                    )
                }
                
                # Anomaly detection models
                self.anomaly_models = {
                    'isolation_forest': IsolationForest(
                        contamination=0.1,
                        random_state=42,
                        n_jobs=-1
                    ),
                    'one_class_svm': OneClassSVM(nu=0.1),
                    'local_outlier_factor': LocalOutlierFactor(
                        n_neighbors=20,
                        contamination=0.1
                    )
                }
                
                # Clustering models
                self.clustering_models = {
                    'kmeans': KMeans(n_clusters=3, random_state=42, n_init=10),
                    'dbscan': DBSCAN(eps=0.5, min_samples=5),
                }
            
            if TENSORFLOW_AVAILABLE:
                # Deep learning models will be created dynamically
                self.dl_models = {}
                
            logger.info("Sophisticated analytics models initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize analytics models: {str(e)}")

    async def advanced_time_series_analysis(
        self,
        data: pd.DataFrame,
        target_column: str,
        forecast_horizon: int = 30,
        include_external_factors: bool = True
    ) -> Dict[str, Any]:
        """Advanced time series analysis with multiple forecasting methods"""
        try:
            results = {
                'decomposition': None,
                'stationarity_tests': {},
                'forecasts': {},
                'model_comparison': {},
                'recommendations': []
            }
            
            # Ensure data is properly indexed by time
            if 'timestamp' in data.columns:
                data = data.set_index('timestamp')
            data.index = pd.to_datetime(data.index)
            
            # Time series decomposition
            if len(data) >= 24:  # Need sufficient data for decomposition
                decomposition = await self._perform_seasonal_decomposition(
                    data[target_column]
                )
                results['decomposition'] = decomposition
            
            # Stationarity tests
            results['stationarity_tests'] = await self._perform_stationarity_tests(
                data[target_column]
            )
            
            # Multiple forecasting approaches
            forecasting_methods = ['arima', 'exponential_smoothing']
            if TENSORFLOW_AVAILABLE:
                forecasting_methods.append('lstm')
            
            for method in forecasting_methods:
                try:
                    forecast = await self._forecast_with_method(
                        data[target_column],
                        method,
                        forecast_horizon,
                        include_external_factors
                    )
                    results['forecasts'][method] = forecast
                except Exception as e:
                    logger.warning(f"Forecasting with {method} failed: {str(e)}")
            
            # Model comparison and ensemble
            if len(results['forecasts']) > 1:
                results['model_comparison'] = await self._compare_forecast_models(
                    results['forecasts']
                )
                results['ensemble_forecast'] = await self._create_ensemble_forecast(
                    results['forecasts']
                )
            
            # Generate recommendations
            results['recommendations'] = await self._generate_time_series_recommendations(
                results
            )
            
            return results
            
        except Exception as e:
            logger.error(f"Advanced time series analysis failed: {str(e)}")
            return {'error': str(e)}

    async def _perform_seasonal_decomposition(
        self,
        series: pd.Series
    ) -> Dict[str, Any]:
        """Perform seasonal decomposition of time series"""
        try:
            if not STATSMODELS_AVAILABLE:
                return {'error': 'Statsmodels not available'}
            
            # Try different seasonal periods
            seasonal_periods = [24, 168, 720]  # hourly, weekly, monthly
            best_decomposition = None
            best_score = float('inf')
            
            for period in seasonal_periods:
                if len(series) >= 2 * period:
                    try:
                        decomp = seasonal_decompose(
                            series,
                            model='additive',
                            period=period,
                            extrapolate_trend='freq'
                        )
                        
                        # Score decomposition quality
                        residual_variance = np.var(decomp.resid.dropna())
                        if residual_variance < best_score:
                            best_score = residual_variance
                            best_decomposition = {
                                'trend': decomp.trend.tolist(),
                                'seasonal': decomp.seasonal.tolist(),
                                'residual': decomp.resid.tolist(),
                                'period': period,
                                'residual_variance': residual_variance
                            }
                    except Exception as e:
                        continue
            
            return best_decomposition or {'error': 'Decomposition failed'}
            
        except Exception as e:
            logger.error(f"Seasonal decomposition failed: {str(e)}")
            return {'error': str(e)}

    async def _perform_stationarity_tests(
        self,
        series: pd.Series
    ) -> Dict[str, Any]:
        """Perform stationarity tests on time series"""
        try:
            if not STATSMODELS_AVAILABLE:
                return {'error': 'Statsmodels not available'}
            
            tests = {}
            
            # Augmented Dickey-Fuller test
            try:
                adf_result = adfuller(series.dropna())
                tests['adf'] = {
                    'statistic': adf_result[0],
                    'p_value': adf_result[1],
                    'critical_values': adf_result[4],
                    'is_stationary': adf_result[1] < 0.05
                }
            except Exception as e:
                tests['adf'] = {'error': str(e)}
            
            # KPSS test
            try:
                kpss_result = kpss(series.dropna())
                tests['kpss'] = {
                    'statistic': kpss_result[0],
                    'p_value': kpss_result[1],
                    'critical_values': kpss_result[3],
                    'is_stationary': kpss_result[1] > 0.05
                }
            except Exception as e:
                tests['kpss'] = {'error': str(e)}
            
            return tests
            
        except Exception as e:
            logger.error(f"Stationarity tests failed: {str(e)}")
            return {'error': str(e)}

    async def _forecast_with_method(
        self,
        series: pd.Series,
        method: str,
        horizon: int,
        include_external_factors: bool = True
    ) -> ForecastResult:
        """Forecast using specific method"""
        try:
            if method == 'arima':
                return await self._arima_forecast(series, horizon)
            elif method == 'exponential_smoothing':
                return await self._exponential_smoothing_forecast(series, horizon)
            elif method == 'lstm' and TENSORFLOW_AVAILABLE:
                return await self._lstm_forecast(series, horizon)
            else:
                raise ValueError(f"Unknown forecasting method: {method}")
                
        except Exception as e:
            logger.error(f"Forecasting with {method} failed: {str(e)}")
            raise

    async def _arima_forecast(
        self,
        series: pd.Series,
        horizon: int
    ) -> ForecastResult:
        """ARIMA forecasting"""
        try:
            if not STATSMODELS_AVAILABLE:
                raise ValueError("Statsmodels not available")
            
            # Auto ARIMA parameter selection
            best_aic = float('inf')
            best_model = None
            best_params = None
            
            # Grid search for ARIMA parameters
            p_values = range(0, 4)
            d_values = range(0, 3)
            q_values = range(0, 4)
            
            for p in p_values:
                for d in d_values:
                    for q in q_values:
                        try:
                            model = ARIMA(series, order=(p, d, q))
                            fitted_model = model.fit()
                            
                            if fitted_model.aic < best_aic:
                                best_aic = fitted_model.aic
                                best_model = fitted_model
                                best_params = (p, d, q)
                        except:
                            continue
            
            if best_model is None:
                raise ValueError("Could not fit ARIMA model")
            
            # Generate forecast
            forecast = best_model.forecast(steps=horizon)
            conf_int = best_model.get_forecast(steps=horizon).conf_int()
            
            # Calculate performance metrics
            in_sample_pred = best_model.fittedvalues
            mae = np.mean(np.abs(series - in_sample_pred))
            mse = np.mean((series - in_sample_pred) ** 2)
            rmse = np.sqrt(mse)
            
            performance = ModelPerformance(
                model_type='arima',
                mae=mae,
                mse=mse,
                rmse=rmse,
                r2_score=1 - (mse / np.var(series)),
                mape=np.mean(np.abs((series - in_sample_pred) / series)) * 100,
                training_time=0.0,  # Would track actual time
                prediction_time=0.0
            )
            
            return ForecastResult(
                predictions=forecast.tolist(),
                confidence_intervals=[(row[0], row[1]) for row in conf_int.values],
                model_performance=performance,
                forecast_horizon=horizon,
                seasonality_detected=False,  # Would detect from model
                trend_component=None
            )
            
        except Exception as e:
            logger.error(f"ARIMA forecast failed: {str(e)}")
            raise

    async def _exponential_smoothing_forecast(
        self,
        series: pd.Series,
        horizon: int
    ) -> ForecastResult:
        """Exponential smoothing forecast"""
        try:
            if not STATSMODELS_AVAILABLE:
                raise ValueError("Statsmodels not available")
            
            # Try different exponential smoothing configurations
            models_to_try = [
                {'trend': None, 'seasonal': None},
                {'trend': 'add', 'seasonal': None},
                {'trend': 'add', 'seasonal': 'add', 'seasonal_periods': 24},
                {'trend': 'mul', 'seasonal': 'mul', 'seasonal_periods': 24}
            ]
            
            best_aic = float('inf')
            best_model = None
            
            for config in models_to_try:
                try:
                    if len(series) >= config.get('seasonal_periods', 1) * 2:
                        model = ExponentialSmoothing(series, **config)
                        fitted_model = model.fit()
                        
                        if fitted_model.aic < best_aic:
                            best_aic = fitted_model.aic
                            best_model = fitted_model
                except:
                    continue
            
            if best_model is None:
                # Fallback to simple exponential smoothing
                model = ExponentialSmoothing(series)
                best_model = model.fit()
            
            # Generate forecast
            forecast = best_model.forecast(horizon)
            
            # Calculate performance metrics
            in_sample_pred = best_model.fittedvalues
            mae = np.mean(np.abs(series - in_sample_pred))
            mse = np.mean((series - in_sample_pred) ** 2)
            rmse = np.sqrt(mse)
            
            performance = ModelPerformance(
                model_type='exponential_smoothing',
                mae=mae,
                mse=mse,
                rmse=rmse,
                r2_score=1 - (mse / np.var(series)),
                mape=np.mean(np.abs((series - in_sample_pred) / series)) * 100,
                training_time=0.0,
                prediction_time=0.0
            )
            
            return ForecastResult(
                predictions=forecast.tolist(),
                confidence_intervals=[(p * 0.9, p * 1.1) for p in forecast],  # Simple CI
                model_performance=performance,
                forecast_horizon=horizon,
                seasonality_detected=hasattr(best_model, 'seasonal')
            )
            
        except Exception as e:
            logger.error(f"Exponential smoothing forecast failed: {str(e)}")
            raise

    async def _lstm_forecast(
        self,
        series: pd.Series,
        horizon: int
    ) -> ForecastResult:
        """LSTM deep learning forecast"""
        try:
            if not TENSORFLOW_AVAILABLE:
                raise ValueError("TensorFlow not available")
            
            # Prepare data for LSTM
            scaler = MinMaxScaler()
            scaled_data = scaler.fit_transform(series.values.reshape(-1, 1))
            
            # Create sequences
            sequence_length = min(60, len(series) // 4)
            X, y = [], []
            
            for i in range(sequence_length, len(scaled_data)):
                X.append(scaled_data[i-sequence_length:i, 0])
                y.append(scaled_data[i, 0])
            
            X, y = np.array(X), np.array(y)
            X = X.reshape((X.shape[0], X.shape[1], 1))
            
            # Split data
            train_size = int(len(X) * 0.8)
            X_train, X_test = X[:train_size], X[train_size:]
            y_train, y_test = y[:train_size], y[train_size:]
            
            # Build LSTM model
            model = keras.Sequential([
                layers.LSTM(50, return_sequences=True, input_shape=(sequence_length, 1)),
                layers.Dropout(0.2),
                layers.LSTM(50, return_sequences=False),
                layers.Dropout(0.2),
                layers.Dense(25),
                layers.Dense(1)
            ])
            
            model.compile(optimizer='adam', loss='mean_squared_error')
            
            # Train model
            early_stopping = callbacks.EarlyStopping(
                monitor='val_loss',
                patience=10,
                restore_best_weights=True
            )
            
            model.fit(
                X_train, y_train,
                batch_size=32,
                epochs=50,
                validation_data=(X_test, y_test),
                callbacks=[early_stopping],
                verbose=0
            )
            
            # Generate forecast
            last_sequence = scaled_data[-sequence_length:].reshape(1, sequence_length, 1)
            predictions = []
            
            for _ in range(horizon):
                pred = model.predict(last_sequence, verbose=0)
                predictions.append(pred[0, 0])
                
                # Update sequence for next prediction
                last_sequence = np.roll(last_sequence, -1, axis=1)
                last_sequence[0, -1, 0] = pred[0, 0]
            
            # Inverse transform predictions
            predictions = scaler.inverse_transform(
                np.array(predictions).reshape(-1, 1)
            ).flatten()
            
            # Calculate performance metrics
            test_pred = model.predict(X_test, verbose=0)
            test_pred = scaler.inverse_transform(test_pred)
            y_test_orig = scaler.inverse_transform(y_test.reshape(-1, 1))
            
            mae = np.mean(np.abs(y_test_orig - test_pred))
            mse = np.mean((y_test_orig - test_pred) ** 2)
            rmse = np.sqrt(mse)
            
            performance = ModelPerformance(
                model_type='lstm',
                mae=mae,
                mse=mse,
                rmse=rmse,
                r2_score=1 - (mse / np.var(y_test_orig)),
                mape=np.mean(np.abs((y_test_orig - test_pred) / y_test_orig)) * 100,
                training_time=0.0,
                prediction_time=0.0
            )
            
            return ForecastResult(
                predictions=predictions.tolist(),
                confidence_intervals=[(p * 0.85, p * 1.15) for p in predictions],  # Simple CI
                model_performance=performance,
                forecast_horizon=horizon,
                seasonality_detected=False
            )
            
        except Exception as e:
            logger.error(f"LSTM forecast failed: {str(e)}")
            raise

    async def advanced_anomaly_detection(
        self,
        data: pd.DataFrame,
        target_columns: List[str],
        contamination: float = 0.1,
        methods: List[str] = None
    ) -> Dict[str, AnomalyResult]:
        """Advanced multi-method anomaly detection"""
        try:
            if methods is None:
                methods = ['isolation_forest', 'local_outlier_factor', 'statistical']
            
            results = {}
            
            # Prepare data
            feature_data = data[target_columns].fillna(data[target_columns].mean())
            scaler = RobustScaler()
            scaled_data = scaler.fit_transform(feature_data)
            
            for method in methods:
                try:
                    if method == 'isolation_forest':
                        result = await self._isolation_forest_detection(
                            scaled_data, contamination
                        )
                    elif method == 'local_outlier_factor':
                        result = await self._lof_detection(scaled_data, contamination)
                    elif method == 'statistical':
                        result = await self._statistical_anomaly_detection(
                            feature_data.values
                        )
                    elif method == 'autoencoder' and TENSORFLOW_AVAILABLE:
                        result = await self._autoencoder_anomaly_detection(
                            scaled_data, contamination
                        )
                    else:
                        continue
                    
                    results[method] = result
                    
                except Exception as e:
                    logger.warning(f"Anomaly detection with {method} failed: {str(e)}")
            
            # Ensemble anomaly detection if multiple methods
            if len(results) > 1:
                results['ensemble'] = await self._ensemble_anomaly_detection(results)
            
            return results
            
        except Exception as e:
            logger.error(f"Advanced anomaly detection failed: {str(e)}")
            return {'error': str(e)}

    async def _isolation_forest_detection(
        self,
        data: np.ndarray,
        contamination: float
    ) -> AnomalyResult:
        """Isolation Forest anomaly detection"""
        try:
            if not SKLEARN_AVAILABLE:
                raise ValueError("Scikit-learn not available")
            
            model = IsolationForest(
                contamination=contamination,
                random_state=42,
                n_jobs=-1
            )
            
            anomaly_labels = model.fit_predict(data)
            anomaly_scores = model.decision_function(data)
            
            anomalies = []
            for i, (label, score) in enumerate(zip(anomaly_labels, anomaly_scores)):
                if label == -1:  # Anomaly
                    anomalies.append({
                        'index': i,
                        'score': float(score),
                        'severity': 'high' if score < -0.5 else 'medium'
                    })
            
            return AnomalyResult(
                anomalies=anomalies,
                anomaly_scores=anomaly_scores.tolist(),
                threshold=-0.1,
                detection_method='isolation_forest',
                contamination_rate=contamination
            )
            
        except Exception as e:
            logger.error(f"Isolation Forest detection failed: {str(e)}")
            raise

    async def advanced_clustering_analysis(
        self,
        data: pd.DataFrame,
        features: List[str],
        methods: List[str] = None,
        optimal_clusters: bool = True
    ) -> Dict[str, ClusteringResult]:
        """Advanced clustering analysis with multiple algorithms"""
        try:
            if methods is None:
                methods = ['kmeans', 'dbscan', 'hierarchical']
            
            results = {}
            
            # Prepare data
            feature_data = data[features].fillna(data[features].mean())
            scaler = StandardScaler()
            scaled_data = scaler.fit_transform(feature_data)
            
            for method in methods:
                try:
                    if method == 'kmeans':
                        result = await self._kmeans_clustering(
                            scaled_data, optimal_clusters
                        )
                    elif method == 'dbscan':
                        result = await self._dbscan_clustering(scaled_data)
                    elif method == 'hierarchical':
                        result = await self._hierarchical_clustering(
                            scaled_data, optimal_clusters
                        )
                    elif method == 'gaussian_mixture':
                        result = await self._gaussian_mixture_clustering(
                            scaled_data, optimal_clusters
                        )
                    else:
                        continue
                    
                    # Add cluster characteristics
                    result.cluster_characteristics = await self._analyze_cluster_characteristics(
                        feature_data, result.cluster_labels, features
                    )
                    
                    results[method] = result
                    
                except Exception as e:
                    logger.warning(f"Clustering with {method} failed: {str(e)}")
            
            return results
            
        except Exception as e:
            logger.error(f"Advanced clustering analysis failed: {str(e)}")
            return {'error': str(e)}

    async def _kmeans_clustering(
        self,
        data: np.ndarray,
        optimal_clusters: bool = True
    ) -> ClusteringResult:
        """K-means clustering with optimal cluster selection"""
        try:
            if not SKLEARN_AVAILABLE:
                raise ValueError("Scikit-learn not available")
            
            if optimal_clusters:
                # Find optimal number of clusters using elbow method and silhouette score
                max_clusters = min(10, len(data) // 2)
                silhouette_scores = []
                inertias = []
                
                for k in range(2, max_clusters + 1):
                    kmeans = KMeans(n_clusters=k, random_state=42, n_init=10)
                    labels = kmeans.fit_predict(data)
                    
                    silhouette_avg = silhouette_score(data, labels)
                    silhouette_scores.append(silhouette_avg)
                    inertias.append(kmeans.inertia_)
                
                # Select optimal k based on silhouette score
                optimal_k = np.argmax(silhouette_scores) + 2
            else:
                optimal_k = 3
            
            # Final clustering with optimal k
            kmeans = KMeans(n_clusters=optimal_k, random_state=42, n_init=10)
            labels = kmeans.fit_predict(data)
            
            silhouette_avg = silhouette_score(data, labels)
            calinski_harabasz = calinski_harabasz_score(data, labels)
            
            return ClusteringResult(
                cluster_labels=labels.tolist(),
                cluster_centers=kmeans.cluster_centers_.tolist(),
                silhouette_score=silhouette_avg,
                calinski_harabasz_score=calinski_harabasz,
                n_clusters=optimal_k
            )
            
        except Exception as e:
            logger.error(f"K-means clustering failed: {str(e)}")
            raise

    async def pattern_recognition_analysis(
        self,
        data: pd.DataFrame,
        target_column: str,
        pattern_types: List[str] = None
    ) -> Dict[str, Any]:
        """Advanced pattern recognition in time series and multivariate data"""
        try:
            if pattern_types is None:
                pattern_types = ['peaks', 'trends', 'cycles', 'correlations', 'regime_changes']
            
            results = {}
            
            for pattern_type in pattern_types:
                try:
                    if pattern_type == 'peaks':
                        results['peaks'] = await self._detect_peaks_and_valleys(
                            data[target_column]
                        )
                    elif pattern_type == 'trends':
                        results['trends'] = await self._detect_trend_changes(
                            data[target_column]
                        )
                    elif pattern_type == 'cycles':
                        results['cycles'] = await self._detect_cycles(
                            data[target_column]
                        )
                    elif pattern_type == 'correlations':
                        results['correlations'] = await self._detect_correlation_patterns(
                            data
                        )
                    elif pattern_type == 'regime_changes':
                        results['regime_changes'] = await self._detect_regime_changes(
                            data[target_column]
                        )
                except Exception as e:
                    logger.warning(f"Pattern recognition for {pattern_type} failed: {str(e)}")
            
            return results
            
        except Exception as e:
            logger.error(f"Pattern recognition analysis failed: {str(e)}")
            return {'error': str(e)}

    async def _detect_peaks_and_valleys(self, series: pd.Series) -> Dict[str, Any]:
        """Detect peaks and valleys in time series"""
        try:
            if not SCIPY_AVAILABLE:
                return {'error': 'SciPy not available'}
            
            # Smooth the data
            smoothed = savgol_filter(series.values, 
                                   window_length=min(51, len(series)//4 * 2 + 1), 
                                   polyorder=3)
            
            # Find peaks
            peaks, peak_properties = find_peaks(
                smoothed,
                height=np.percentile(smoothed, 75),
                distance=len(smoothed)//20
            )
            
            # Find valleys (peaks in inverted series)
            valleys, valley_properties = find_peaks(
                -smoothed,
                height=-np.percentile(smoothed, 25),
                distance=len(smoothed)//20
            )
            
            return {
                'peaks': {
                    'indices': peaks.tolist(),
                    'values': smoothed[peaks].tolist(),
                    'timestamps': series.index[peaks].tolist() if hasattr(series.index, 'tolist') else peaks.tolist(),
                    'properties': {k: v.tolist() if hasattr(v, 'tolist') else v 
                                 for k, v in peak_properties.items()}
                },
                'valleys': {
                    'indices': valleys.tolist(),
                    'values': smoothed[valleys].tolist(),
                    'timestamps': series.index[valleys].tolist() if hasattr(series.index, 'tolist') else valleys.tolist(),
                    'properties': {k: v.tolist() if hasattr(v, 'tolist') else v 
                                 for k, v in valley_properties.items()}
                },
                'peak_valley_ratio': len(peaks) / max(len(valleys), 1),
                'volatility': np.std(np.diff(smoothed))
            }
            
        except Exception as e:
            logger.error(f"Peak and valley detection failed: {str(e)}")
            return {'error': str(e)}

    async def ensemble_model_prediction(
        self,
        data: pd.DataFrame,
        target_column: str,
        feature_columns: List[str],
        models: List[str] = None
    ) -> Dict[str, Any]:
        """Ensemble model prediction with multiple algorithms"""
        try:
            if models is None:
                models = ['random_forest', 'gradient_boosting', 'neural_network', 'svr']
            
            if not SKLEARN_AVAILABLE:
                return {'error': 'Scikit-learn not available'}
            
            # Prepare data
            X = data[feature_columns].fillna(data[feature_columns].mean())
            y = data[target_column].fillna(data[target_column].mean())
            
            # Split data
            X_train, X_test, y_train, y_test = train_test_split(
                X, y, test_size=0.2, random_state=42
            )
            
            # Scale features
            scaler = StandardScaler()
            X_train_scaled = scaler.fit_transform(X_train)
            X_test_scaled = scaler.transform(X_test)
            
            model_results = {}
            predictions = {}
            
            # Train individual models
            for model_name in models:
                try:
                    if model_name in self.regression_models:
                        model = self.regression_models[model_name]
                        
                        # Hyperparameter tuning for key models
                        if self.config['hyperparameter_tuning'] and model_name in ['random_forest', 'gradient_boosting']:
                            model = await self._tune_hyperparameters(
                                model, X_train_scaled, y_train
                            )
                        
                        # Train model
                        model.fit(X_train_scaled, y_train)
                        
                        # Predictions
                        train_pred = model.predict(X_train_scaled)
                        test_pred = model.predict(X_test_scaled)
                        
                        # Performance metrics
                        performance = self._calculate_regression_metrics(
                            y_train, train_pred, y_test, test_pred
                        )
                        performance.model_type = model_name
                        
                        # Feature importance (if available)
                        if hasattr(model, 'feature_importances_'):
                            performance.feature_importance = dict(
                                zip(feature_columns, model.feature_importances_)
                            )
                        elif hasattr(model, 'coef_'):
                            performance.feature_importance = dict(
                                zip(feature_columns, np.abs(model.coef_))
                            )
                        
                        model_results[model_name] = performance
                        predictions[model_name] = test_pred
                        
                except Exception as e:
                    logger.warning(f"Model {model_name} failed: {str(e)}")
            
            # Create ensemble prediction
            if len(predictions) > 1:
                ensemble_pred = np.mean(list(predictions.values()), axis=0)
                ensemble_performance = self._calculate_regression_metrics(
                    y_train, np.mean([model.predict(X_train_scaled) 
                                    for model in self.regression_models.values() 
                                    if model_name in model_results], axis=0),
                    y_test, ensemble_pred
                )
                ensemble_performance.model_type = 'ensemble'
                model_results['ensemble'] = ensemble_performance
                predictions['ensemble'] = ensemble_pred
            
            return {
                'model_performances': {k: asdict(v) for k, v in model_results.items()},
                'predictions': {k: v.tolist() for k, v in predictions.items()},
                'feature_importance_summary': await self._summarize_feature_importance(model_results),
                'best_model': max(model_results.items(), key=lambda x: x[1].r2_score)[0],
                'ensemble_weights': await self._calculate_ensemble_weights(model_results)
            }
            
        except Exception as e:
            logger.error(f"Ensemble model prediction failed: {str(e)}")
            return {'error': str(e)}

    def _calculate_regression_metrics(
        self,
        y_train: np.ndarray,
        train_pred: np.ndarray,
        y_test: np.ndarray,
        test_pred: np.ndarray
    ) -> ModelPerformance:
        """Calculate comprehensive regression metrics"""
        mae = np.mean(np.abs(y_test - test_pred))
        mse = np.mean((y_test - test_pred) ** 2)
        rmse = np.sqrt(mse)
        r2 = 1 - (mse / np.var(y_test))
        mape = np.mean(np.abs((y_test - test_pred) / np.maximum(np.abs(y_test), 1e-8))) * 100
        
        return ModelPerformance(
            model_type='',
            mae=mae,
            mse=mse,
            rmse=rmse,
            r2_score=r2,
            mape=mape,
            training_time=0.0,
            prediction_time=0.0
        )

    async def get_analytics_insights(self) -> Dict[str, Any]:
        """Get comprehensive analytics insights and recommendations"""
        try:
            insights = {
                'model_performance_summary': {},
                'data_quality_assessment': {},
                'feature_importance_analysis': {},
                'prediction_confidence': {},
                'recommendations': [],
                'next_steps': []
            }
            
            # Summarize model performances
            if self.model_performance:
                insights['model_performance_summary'] = {
                    'best_performing_models': sorted(
                        [(k, v.r2_score) for k, v in self.model_performance.items()],
                        key=lambda x: x[1],
                        reverse=True
                    )[:3],
                    'average_accuracy': np.mean([v.r2_score for v in self.model_performance.values()]),
                    'model_diversity': len(self.model_performance)
                }
            
            # Generate recommendations
            insights['recommendations'] = [
                "Consider ensemble methods for improved accuracy",
                "Regular model retraining recommended for time series data",
                "Feature engineering could improve model performance",
                "Anomaly detection should be run regularly for data quality",
                "Consider deep learning models for complex patterns"
            ]
            
            return insights
            
        except Exception as e:
            logger.error(f"Analytics insights generation failed: {str(e)}")
            return {'error': str(e)}

    async def save_model(self, model_name: str, model: Any, metadata: Dict[str, Any]):
        """Save trained model to cache"""
        try:
            model_path = self.model_cache_dir / f"{model_name}.pkl"
            metadata_path = self.model_cache_dir / f"{model_name}_metadata.json"
            
            # Save model
            with open(model_path, 'wb') as f:
                pickle.dump(model, f)
            
            # Save metadata
            with open(metadata_path, 'w') as f:
                json.dump(metadata, f, default=str)
            
            logger.info(f"Model {model_name} saved successfully")
            
        except Exception as e:
            logger.error(f"Failed to save model {model_name}: {str(e)}")

    async def load_model(self, model_name: str) -> Tuple[Any, Dict[str, Any]]:
        """Load trained model from cache"""
        try:
            model_path = self.model_cache_dir / f"{model_name}.pkl"
            metadata_path = self.model_cache_dir / f"{model_name}_metadata.json"
            
            if not model_path.exists():
                raise FileNotFoundError(f"Model {model_name} not found")
            
            # Load model
            with open(model_path, 'rb') as f:
                model = pickle.load(f)
            
            # Load metadata
            metadata = {}
            if metadata_path.exists():
                with open(metadata_path, 'r') as f:
                    metadata = json.load(f)
            
            return model, metadata
            
        except Exception as e:
            logger.error(f"Failed to load model {model_name}: {str(e)}")
            raise 