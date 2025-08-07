"""
Federated Learning System for Healthcare AI
Implements privacy-preserving machine learning across healthcare institutions
"""

import asyncio
import hashlib
import json
import time
from typing import Dict, List, Optional, Any, Tuple, Union
from datetime import datetime, timedelta
from dataclasses import dataclass, field, asdict
from enum import Enum
import structlog
import numpy as np
from collections import defaultdict, deque
import pickle
import base64
from pathlib import Path

# ML and crypto imports
try:
    import tensorflow as tf
    from tensorflow import keras
    import torch
    import torch.nn as nn
    import torch.optim as optim
    from torch.utils.data import DataLoader, Dataset
    DEEP_LEARNING_AVAILABLE = True
except ImportError:
    DEEP_LEARNING_AVAILABLE = False

try:
    from sklearn.ensemble import RandomForestClassifier
    from sklearn.linear_model import LogisticRegression
    from sklearn.metrics import accuracy_score, f1_score, roc_auc_score
    from sklearn.preprocessing import StandardScaler
    SKLEARN_AVAILABLE = True
except ImportError:
    SKLEARN_AVAILABLE = False

try:
    from cryptography.fernet import Fernet
    from cryptography.hazmat.primitives import hashes, serialization
    from cryptography.hazmat.primitives.asymmetric import rsa, padding
    from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
    CRYPTO_AVAILABLE = True
except ImportError:
    CRYPTO_AVAILABLE = False

logger = structlog.get_logger()

class FederatedLearningAlgorithm(Enum):
    FEDERATED_AVERAGING = "federated_averaging"
    FEDERATED_SGD = "federated_sgd"
    FEDERATED_PROX = "federated_prox"
    SECURE_AGGREGATION = "secure_aggregation"
    DIFFERENTIAL_PRIVATE = "differential_private"

class ParticipantRole(Enum):
    COORDINATOR = "coordinator"
    PARTICIPANT = "participant"
    VALIDATOR = "validator"

class ModelType(Enum):
    NEURAL_NETWORK = "neural_network"
    RANDOM_FOREST = "random_forest"
    LOGISTIC_REGRESSION = "logistic_regression"
    CUSTOM = "custom"

@dataclass
class FederatedParticipant:
    """Federated learning participant information."""
    participant_id: str
    institution_name: str
    role: ParticipantRole
    public_key: Optional[str] = None
    data_samples: int = 0
    model_version: int = 0
    last_update: Optional[datetime] = None
    trust_score: float = 1.0
    contribution_score: float = 0.0
    is_active: bool = True
    metadata: Dict[str, Any] = field(default_factory=dict)

@dataclass
class ModelUpdate:
    """Model update from a participant."""
    update_id: str
    participant_id: str
    round_number: int
    model_weights: Dict[str, Any]
    gradient_norms: Dict[str, float]
    local_epochs: int
    local_samples: int
    validation_accuracy: float
    timestamp: datetime
    signature: Optional[str] = None
    encrypted: bool = False

@dataclass
class FederatedRound:
    """Information about a federated learning round."""
    round_number: int
    start_time: datetime
    end_time: Optional[datetime] = None
    participants: List[str] = field(default_factory=list)
    updates_received: int = 0
    global_accuracy: float = 0.0
    convergence_metric: float = 0.0
    status: str = "active"

@dataclass
class PrivacyParameters:
    """Differential privacy parameters."""
    epsilon: float = 1.0  # Privacy budget
    delta: float = 1e-5   # Privacy parameter
    noise_multiplier: float = 1.0
    max_grad_norm: float = 1.0
    secure_aggregation: bool = True

class SecureAggregation:
    """Secure aggregation for federated learning."""
    
    def __init__(self):
        self.encryption_keys = {}
        self.participant_shares = {}
        
    async def generate_keys(self, participants: List[str]) -> Dict[str, str]:
        """Generate encryption keys for secure aggregation."""
        if not CRYPTO_AVAILABLE:
            logger.warning("Cryptography not available, using mock keys")
            return {p: f"mock_key_{p}" for p in participants}
        
        keys = {}
        for participant in participants:
            # Generate RSA key pair for each participant
            private_key = rsa.generate_private_key(
                public_exponent=65537,
                key_size=2048
            )
            public_key = private_key.public_key()
            
            # Serialize public key
            public_pem = public_key.serialize(
                encoding=serialization.Encoding.PEM,
                format=serialization.PublicFormat.SubjectPublicKeyInfo
            )
            
            keys[participant] = public_pem.decode('utf-8')
            
        return keys
    
    async def encrypt_model_update(
        self, 
        model_weights: Dict[str, Any], 
        public_key: str
    ) -> Dict[str, Any]:
        """Encrypt model update using participant's public key."""
        if not CRYPTO_AVAILABLE:
            return model_weights  # Return unencrypted in mock mode
        
        try:
            # Serialize model weights
            weights_bytes = pickle.dumps(model_weights)
            
            # Load public key
            public_key_obj = serialization.load_pem_public_key(public_key.encode('utf-8'))
            
            # Encrypt using RSA
            encrypted_weights = public_key_obj.encrypt(
                weights_bytes,
                padding.OAEP(
                    mgf=padding.MGF1(algorithm=hashes.SHA256()),
                    algorithm=hashes.SHA256(),
                    label=None
                )
            )
            
            return {
                'encrypted_data': base64.b64encode(encrypted_weights).decode('utf-8'),
                'encryption_method': 'RSA-OAEP'
            }
            
        except Exception as e:
            logger.error(f"Encryption failed: {str(e)}")
            return model_weights
    
    async def aggregate_secure_updates(
        self, 
        encrypted_updates: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Securely aggregate encrypted model updates."""
        # This would implement actual secure aggregation protocol
        # For now, return a mock aggregated result
        return {
            'aggregated_weights': {},
            'participant_count': len(encrypted_updates),
            'aggregation_method': 'secure_sum'
        }

class DifferentialPrivacy:
    """Differential privacy mechanisms for federated learning."""
    
    def __init__(self, privacy_params: PrivacyParameters):
        self.privacy_params = privacy_params
        self.privacy_spent = 0.0
        
    def add_noise_to_gradients(
        self, 
        gradients: Dict[str, np.ndarray]
    ) -> Dict[str, np.ndarray]:
        """Add calibrated noise to gradients for differential privacy."""
        noisy_gradients = {}
        
        for layer_name, grad in gradients.items():
            # Clip gradients
            clipped_grad = self._clip_gradients(grad)
            
            # Add Gaussian noise
            noise_scale = self.privacy_params.noise_multiplier * self.privacy_params.max_grad_norm
            noise = np.random.normal(0, noise_scale, grad.shape)
            
            noisy_gradients[layer_name] = clipped_grad + noise
            
        # Update privacy budget
        self.privacy_spent += self._calculate_privacy_cost()
        
        return noisy_gradients
    
    def _clip_gradients(self, gradients: np.ndarray) -> np.ndarray:
        """Clip gradients to bound sensitivity."""
        grad_norm = np.linalg.norm(gradients)
        
        if grad_norm > self.privacy_params.max_grad_norm:
            return gradients * (self.privacy_params.max_grad_norm / grad_norm)
        
        return gradients
    
    def _calculate_privacy_cost(self) -> float:
        """Calculate privacy cost for this iteration."""
        # Simplified privacy accounting
        return self.privacy_params.epsilon / 1000  # Divide by expected iterations
    
    def get_remaining_privacy_budget(self) -> float:
        """Get remaining privacy budget."""
        return max(0, self.privacy_params.epsilon - self.privacy_spent)

class FederatedLearningCoordinator:
    """Coordinates federated learning across healthcare institutions."""
    
    def __init__(
        self, 
        algorithm: FederatedLearningAlgorithm = FederatedLearningAlgorithm.FEDERATED_AVERAGING,
        privacy_params: Optional[PrivacyParameters] = None
    ):
        self.algorithm = algorithm
        self.privacy_params = privacy_params or PrivacyParameters()
        
        # Participants and state
        self.participants: Dict[str, FederatedParticipant] = {}
        self.global_model = None
        self.current_round = 0
        self.rounds_history: List[FederatedRound] = []
        
        # Security components
        self.secure_aggregation = SecureAggregation()
        self.differential_privacy = DifferentialPrivacy(self.privacy_params)
        
        # Model updates and aggregation
        self.pending_updates: Dict[int, List[ModelUpdate]] = defaultdict(list)
        self.aggregated_models: Dict[int, Dict[str, Any]] = {}
        
        # Performance tracking
        self.performance_metrics = {
            'global_accuracy': [],
            'convergence_rate': [],
            'participant_contributions': defaultdict(list),
            'privacy_budget_used': 0.0
        }
        
        logger.info("Federated Learning Coordinator initialized", 
                   algorithm=algorithm.value,
                   privacy_enabled=privacy_params is not None)
    
    async def register_participant(
        self, 
        participant_id: str, 
        institution_name: str,
        role: ParticipantRole = ParticipantRole.PARTICIPANT,
        public_key: Optional[str] = None
    ) -> bool:
        """Register a new participant in the federated learning network."""
        try:
            if participant_id in self.participants:
                logger.warning(f"Participant {participant_id} already registered")
                return False
            
            participant = FederatedParticipant(
                participant_id=participant_id,
                institution_name=institution_name,
                role=role,
                public_key=public_key,
                last_update=datetime.utcnow()
            )
            
            self.participants[participant_id] = participant
            
            logger.info(f"Participant registered", 
                       participant_id=participant_id,
                       institution=institution_name,
                       role=role.value)
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to register participant: {str(e)}")
            return False
    
    async def initialize_global_model(
        self, 
        model_type: ModelType,
        model_config: Dict[str, Any]
    ) -> bool:
        """Initialize the global model for federated learning."""
        try:
            if model_type == ModelType.NEURAL_NETWORK and DEEP_LEARNING_AVAILABLE:
                self.global_model = await self._create_neural_network(model_config)
            elif model_type == ModelType.RANDOM_FOREST and SKLEARN_AVAILABLE:
                self.global_model = RandomForestClassifier(**model_config)
            elif model_type == ModelType.LOGISTIC_REGRESSION and SKLEARN_AVAILABLE:
                self.global_model = LogisticRegression(**model_config)
            else:
                raise ValueError(f"Unsupported model type: {model_type}")
            
            logger.info(f"Global model initialized", model_type=model_type.value)
            return True
            
        except Exception as e:
            logger.error(f"Failed to initialize global model: {str(e)}")
            return False
    
    async def _create_neural_network(self, config: Dict[str, Any]) -> tf.keras.Model:
        """Create neural network model for federated learning."""
        model = tf.keras.Sequential([
            tf.keras.layers.Dense(
                config.get('hidden_units', 128), 
                activation='relu',
                input_shape=(config.get('input_dim', 10),)
            ),
            tf.keras.layers.Dropout(config.get('dropout', 0.2)),
            tf.keras.layers.Dense(
                config.get('hidden_units', 64), 
                activation='relu'
            ),
            tf.keras.layers.Dropout(config.get('dropout', 0.2)),
            tf.keras.layers.Dense(
                config.get('output_dim', 1), 
                activation='sigmoid'
            )
        ])
        
        model.compile(
            optimizer=config.get('optimizer', 'adam'),
            loss=config.get('loss', 'binary_crossentropy'),
            metrics=['accuracy']
        )
        
        return model
    
    async def start_federated_round(
        self, 
        selected_participants: Optional[List[str]] = None
    ) -> int:
        """Start a new federated learning round."""
        try:
            self.current_round += 1
            
            # Select participants for this round
            if selected_participants is None:
                selected_participants = await self._select_participants()
            
            # Create round information
            round_info = FederatedRound(
                round_number=self.current_round,
                start_time=datetime.utcnow(),
                participants=selected_participants
            )
            
            self.rounds_history.append(round_info)
            
            # Send global model to selected participants
            await self._distribute_global_model(selected_participants)
            
            logger.info(f"Started federated round {self.current_round}",
                       participants=len(selected_participants))
            
            return self.current_round
            
        except Exception as e:
            logger.error(f"Failed to start federated round: {str(e)}")
            return -1
    
    async def _select_participants(self) -> List[str]:
        """Select participants for the current round."""
        # Select active participants with good trust scores
        eligible_participants = [
            p.participant_id for p in self.participants.values()
            if p.is_active and p.trust_score > 0.5
        ]
        
        # For now, select all eligible participants
        # In production, might implement more sophisticated selection
        return eligible_participants
    
    async def _distribute_global_model(self, participants: List[str]):
        """Distribute current global model to selected participants."""
        if self.global_model is None:
            logger.error("No global model to distribute")
            return
        
        # Get model weights
        if hasattr(self.global_model, 'get_weights'):
            model_weights = self.global_model.get_weights()
        else:
            # For sklearn models, use different approach
            model_weights = self._extract_sklearn_weights()
        
        # Send to each participant (in production, this would be actual network calls)
        for participant_id in participants:
            participant = self.participants.get(participant_id)
            if participant:
                participant.model_version = self.current_round
                logger.debug(f"Model distributed to {participant_id}")
    
    async def receive_model_update(self, update: ModelUpdate) -> bool:
        """Receive and validate model update from participant."""
        try:
            # Validate update
            if not await self._validate_model_update(update):
                logger.warning(f"Invalid model update from {update.participant_id}")
                return False
            
            # Store update for aggregation
            self.pending_updates[update.round_number].append(update)
            
            # Update participant information
            participant = self.participants.get(update.participant_id)
            if participant:
                participant.last_update = update.timestamp
                participant.data_samples = update.local_samples
                participant.contribution_score += 1.0
            
            logger.info(f"Received model update", 
                       participant_id=update.participant_id,
                       round_number=update.round_number)
            
            # Check if we have enough updates to aggregate
            await self._check_aggregation_ready(update.round_number)
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to receive model update: {str(e)}")
            return False
    
    async def _validate_model_update(self, update: ModelUpdate) -> bool:
        """Validate model update from participant."""
        # Check participant exists and is active
        participant = self.participants.get(update.participant_id)
        if not participant or not participant.is_active:
            return False
        
        # Check round number
        if update.round_number != self.current_round:
            return False
        
        # Check signature if available
        if update.signature and participant.public_key:
            # Would implement actual signature verification
            pass
        
        # Check for reasonable values
        if update.validation_accuracy < 0 or update.validation_accuracy > 1:
            return False
        
        return True
    
    async def _check_aggregation_ready(self, round_number: int):
        """Check if we have enough updates to perform aggregation."""
        updates = self.pending_updates[round_number]
        expected_participants = len(self.rounds_history[-1].participants) if self.rounds_history else 0
        
        # Aggregate when we have updates from most participants
        if len(updates) >= max(1, expected_participants * 0.8):
            await self._aggregate_model_updates(round_number)
    
    async def _aggregate_model_updates(self, round_number: int):
        """Aggregate model updates from participants."""
        try:
            updates = self.pending_updates[round_number]
            if not updates:
                return
            
            logger.info(f"Aggregating {len(updates)} model updates for round {round_number}")
            
            if self.algorithm == FederatedLearningAlgorithm.FEDERATED_AVERAGING:
                aggregated_weights = await self._federated_averaging(updates)
            elif self.algorithm == FederatedLearningAlgorithm.SECURE_AGGREGATION:
                aggregated_weights = await self._secure_aggregation(updates)
            elif self.algorithm == FederatedLearningAlgorithm.DIFFERENTIAL_PRIVATE:
                aggregated_weights = await self._differential_private_aggregation(updates)
            else:
                aggregated_weights = await self._federated_averaging(updates)  # Default
            
            # Update global model
            await self._update_global_model(aggregated_weights)
            
            # Evaluate global model
            global_accuracy = await self._evaluate_global_model()
            
            # Update round information
            if self.rounds_history:
                self.rounds_history[-1].end_time = datetime.utcnow()
                self.rounds_history[-1].updates_received = len(updates)
                self.rounds_history[-1].global_accuracy = global_accuracy
                self.rounds_history[-1].status = "completed"
            
            # Store aggregated model
            self.aggregated_models[round_number] = aggregated_weights
            
            # Update performance metrics
            self.performance_metrics['global_accuracy'].append(global_accuracy)
            
            logger.info(f"Model aggregation completed", 
                       round_number=round_number,
                       global_accuracy=global_accuracy)
            
        except Exception as e:
            logger.error(f"Model aggregation failed: {str(e)}")
    
    async def _federated_averaging(self, updates: List[ModelUpdate]) -> Dict[str, Any]:
        """Implement FedAvg algorithm."""
        if not updates:
            return {}
        
        # Calculate total samples for weighting
        total_samples = sum(update.local_samples for update in updates)
        
        # Initialize aggregated weights
        aggregated_weights = {}
        
        # Weight updates by number of local samples
        for i, update in enumerate(updates):
            weight = update.local_samples / total_samples
            
            for layer_name, layer_weights in update.model_weights.items():
                if layer_name not in aggregated_weights:
                    aggregated_weights[layer_name] = np.zeros_like(layer_weights)
                
                aggregated_weights[layer_name] += weight * np.array(layer_weights)
        
        return aggregated_weights
    
    async def _secure_aggregation(self, updates: List[ModelUpdate]) -> Dict[str, Any]:
        """Implement secure aggregation protocol."""
        # Extract encrypted updates
        encrypted_updates = [
            update.model_weights for update in updates 
            if update.encrypted
        ]
        
        # Perform secure aggregation
        result = await self.secure_aggregation.aggregate_secure_updates(encrypted_updates)
        
        return result.get('aggregated_weights', {})
    
    async def _differential_private_aggregation(self, updates: List[ModelUpdate]) -> Dict[str, Any]:
        """Implement differential private aggregation."""
        # First perform standard aggregation
        aggregated_weights = await self._federated_averaging(updates)
        
        # Add differential privacy noise
        if self.differential_privacy.get_remaining_privacy_budget() > 0:
            noisy_weights = self.differential_privacy.add_noise_to_gradients(aggregated_weights)
            return noisy_weights
        else:
            logger.warning("Privacy budget exhausted, using non-private aggregation")
            return aggregated_weights
    
    async def _update_global_model(self, aggregated_weights: Dict[str, Any]):
        """Update global model with aggregated weights."""
        if self.global_model is None:
            return
        
        try:
            if hasattr(self.global_model, 'set_weights'):
                # TensorFlow/Keras model
                weights_list = [aggregated_weights[f'layer_{i}'] for i in range(len(aggregated_weights))]
                self.global_model.set_weights(weights_list)
            else:
                # Sklearn model - would need different approach
                self._update_sklearn_model(aggregated_weights)
                
        except Exception as e:
            logger.error(f"Failed to update global model: {str(e)}")
    
    async def _evaluate_global_model(self) -> float:
        """Evaluate global model performance."""
        # This would typically evaluate on a held-out validation set
        # For now, return a mock accuracy
        return 0.85 + np.random.normal(0, 0.05)  # Mock accuracy with noise
    
    def _extract_sklearn_weights(self) -> Dict[str, Any]:
        """Extract weights from sklearn model."""
        if hasattr(self.global_model, 'coef_'):
            return {'coefficients': self.global_model.coef_.tolist()}
        return {}
    
    def _update_sklearn_model(self, weights: Dict[str, Any]):
        """Update sklearn model with new weights."""
        if 'coefficients' in weights and hasattr(self.global_model, 'coef_'):
            self.global_model.coef_ = np.array(weights['coefficients'])
    
    async def get_federated_learning_status(self) -> Dict[str, Any]:
        """Get current status of federated learning."""
        return {
            'current_round': self.current_round,
            'total_participants': len(self.participants),
            'active_participants': len([p for p in self.participants.values() if p.is_active]),
            'algorithm': self.algorithm.value,
            'privacy_budget_remaining': self.differential_privacy.get_remaining_privacy_budget(),
            'global_accuracy': self.performance_metrics['global_accuracy'][-1] if self.performance_metrics['global_accuracy'] else 0.0,
            'completed_rounds': len([r for r in self.rounds_history if r.status == 'completed']),
            'last_update': max([p.last_update for p in self.participants.values() if p.last_update], default=None)
        }
    
    async def export_global_model(self, filepath: str) -> bool:
        """Export the current global model."""
        try:
            if self.global_model is None:
                logger.error("No global model to export")
                return False
            
            # Save model based on type
            if hasattr(self.global_model, 'save'):
                # TensorFlow/Keras model
                self.global_model.save(filepath)
            else:
                # Sklearn model
                import joblib
                joblib.dump(self.global_model, filepath)
            
            logger.info(f"Global model exported to {filepath}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to export global model: {str(e)}")
            return False
    
    async def generate_federated_learning_report(self) -> Dict[str, Any]:
        """Generate comprehensive federated learning report."""
        return {
            'summary': await self.get_federated_learning_status(),
            'participants': {
                pid: {
                    'institution': p.institution_name,
                    'role': p.role.value,
                    'data_samples': p.data_samples,
                    'trust_score': p.trust_score,
                    'contribution_score': p.contribution_score,
                    'last_update': p.last_update.isoformat() if p.last_update else None
                }
                for pid, p in self.participants.items()
            },
            'rounds_history': [
                {
                    'round_number': r.round_number,
                    'start_time': r.start_time.isoformat(),
                    'end_time': r.end_time.isoformat() if r.end_time else None,
                    'participants': len(r.participants),
                    'updates_received': r.updates_received,
                    'global_accuracy': r.global_accuracy,
                    'status': r.status
                }
                for r in self.rounds_history
            ],
            'performance_metrics': {
                'accuracy_history': self.performance_metrics['global_accuracy'],
                'privacy_budget_used': self.differential_privacy.privacy_spent,
                'convergence_trend': 'improving' if len(self.performance_metrics['global_accuracy']) > 1 and 
                                   self.performance_metrics['global_accuracy'][-1] > self.performance_metrics['global_accuracy'][-2] else 'stable'
            }
        }

# Global federated learning coordinator
federated_coordinator = FederatedLearningCoordinator() 