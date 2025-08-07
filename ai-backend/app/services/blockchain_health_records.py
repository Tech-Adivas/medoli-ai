"""
Blockchain Health Records Service
Secure, decentralized health data storage with patient-controlled access and global interoperability
"""

from typing import Dict, List, Any, Optional, Tuple, Union
from datetime import datetime, timedelta
from enum import Enum
from dataclasses import dataclass, field
import asyncio
import logging
import json
import hashlib
import uuid
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
import base64
import os

logger = logging.getLogger(__name__)

class RecordType(Enum):
    """Types of health records"""
    MEDICAL_HISTORY = "medical_history"
    LABORATORY_RESULTS = "laboratory_results"
    IMAGING_STUDIES = "imaging_studies"
    PRESCRIPTIONS = "prescriptions"
    VACCINATION_RECORDS = "vaccination_records"
    SURGICAL_RECORDS = "surgical_records"
    EMERGENCY_RECORDS = "emergency_records"
    MENTAL_HEALTH = "mental_health"
    GENOMIC_DATA = "genomic_data"
    INSURANCE_CLAIMS = "insurance_claims"

class AccessLevel(Enum):
    """Access levels for health records"""
    OWNER = "owner"  # Patient has full control
    EMERGENCY = "emergency"  # Emergency access
    HEALTHCARE_PROVIDER = "healthcare_provider"
    SPECIALIST = "specialist"
    RESEARCHER = "researcher"  # Anonymized access
    INSURANCE = "insurance"
    FAMILY = "family"
    PUBLIC_HEALTH = "public_health"

class TransactionType(Enum):
    """Types of blockchain transactions"""
    CREATE_RECORD = "create_record"
    UPDATE_RECORD = "update_record"
    GRANT_ACCESS = "grant_access"
    REVOKE_ACCESS = "revoke_access"
    VIEW_RECORD = "view_record"
    SHARE_RECORD = "share_record"
    DELETE_RECORD = "delete_record"
    VERIFY_INTEGRITY = "verify_integrity"

@dataclass
class HealthRecord:
    """Individual health record on blockchain"""
    record_id: str
    patient_id: str
    record_type: RecordType
    data_hash: str
    encrypted_data: bytes
    metadata: Dict[str, Any]
    timestamp: datetime
    provider_id: str
    digital_signature: str
    version: int = 1
    
@dataclass
class AccessPermission:
    """Access permission for health records"""
    permission_id: str
    patient_id: str
    accessor_id: str  # Healthcare provider, researcher, etc.
    access_level: AccessLevel
    record_types: List[RecordType]
    granted_date: datetime
    expiry_date: Optional[datetime]
    granted_by: str
    purpose: str
    conditions: List[str] = field(default_factory=list)

@dataclass
class BlockchainTransaction:
    """Blockchain transaction record"""
    transaction_id: str
    transaction_type: TransactionType
    patient_id: str
    actor_id: str  # Who performed the transaction
    record_id: Optional[str]
    timestamp: datetime
    transaction_hash: str
    previous_hash: str
    digital_signature: str
    metadata: Dict[str, Any] = field(default_factory=dict)

@dataclass
class HealthPassport:
    """Digital health passport for travel/emergency"""
    passport_id: str
    patient_id: str
    vaccination_records: List[Dict[str, Any]]
    emergency_contacts: List[Dict[str, Any]]
    critical_medical_info: Dict[str, Any]
    allergies: List[str]
    medications: List[Dict[str, Any]]
    emergency_instructions: List[str]
    qr_code: str
    expiry_date: datetime
    issuing_authority: str

class BlockchainHealthRecords:
    """Blockchain-based health records management system"""
    
    def __init__(self):
        self.blockchain = []  # Simplified blockchain structure
        self.patient_records: Dict[str, List[HealthRecord]] = {}
        self.access_permissions: Dict[str, List[AccessPermission]] = {}
        self.pending_transactions: List[BlockchainTransaction] = []
        
        # Cryptographic setup
        self.encryption_keys: Dict[str, bytes] = {}
        self.digital_signatures: Dict[str, str] = {}
        
        # Network configuration
        self.network_nodes = self._initialize_network_nodes()
        self.consensus_mechanism = "proof_of_authority"
        
        # Compliance frameworks
        self.compliance_frameworks = self._initialize_compliance()
        
        # Smart contracts
        self.smart_contracts = self._initialize_smart_contracts()
    
    def _initialize_network_nodes(self) -> List[Dict[str, Any]]:
        """Initialize blockchain network nodes"""
        return [
            {
                "node_id": "hospital_node_1",
                "type": "healthcare_provider",
                "location": "US_East",
                "authority_level": "high",
                "public_key": self._generate_public_key()
            },
            {
                "node_id": "public_health_node",
                "type": "government",
                "location": "Global",
                "authority_level": "highest",
                "public_key": self._generate_public_key()
            },
            {
                "node_id": "research_node_1",
                "type": "research_institution",
                "location": "EU",
                "authority_level": "medium",
                "public_key": self._generate_public_key()
            }
        ]
    
    def _generate_public_key(self) -> str:
        """Generate public key for node"""
        return hashlib.sha256(os.urandom(32)).hexdigest()
    
    def _initialize_compliance(self) -> Dict[str, Dict[str, Any]]:
        """Initialize compliance frameworks"""
        return {
            "HIPAA": {
                "encryption_required": True,
                "access_logging": True,
                "patient_consent": True,
                "data_minimization": True,
                "breach_notification": True
            },
            "GDPR": {
                "right_to_erasure": True,
                "data_portability": True,
                "consent_withdrawal": True,
                "privacy_by_design": True,
                "data_protection_officer": True
            },
            "FDA_21CFR11": {
                "electronic_signature": True,
                "audit_trail": True,
                "system_validation": True,
                "access_controls": True
            }
        }
    
    def _initialize_smart_contracts(self) -> Dict[str, Dict[str, Any]]:
        """Initialize smart contracts for automated governance"""
        return {
            "access_control": {
                "contract_id": "access_ctrl_v1",
                "rules": [
                    "patient_always_has_full_access",
                    "emergency_access_limited_time",
                    "provider_access_requires_consent",
                    "research_access_anonymized_only"
                ],
                "automatic_execution": True
            },
            "data_retention": {
                "contract_id": "data_retention_v1",
                "rules": [
                    "patient_data_kept_indefinitely_unless_deleted",
                    "provider_copies_deleted_after_treatment",
                    "research_data_anonymized_after_study",
                    "emergency_access_logs_kept_7_years"
                ]
            },
            "consent_management": {
                "contract_id": "consent_mgmt_v1",
                "rules": [
                    "explicit_consent_required_for_sharing",
                    "consent_can_be_withdrawn_anytime",
                    "granular_consent_per_record_type",
                    "consent_version_tracking"
                ]
            }
        }
    
    async def create_patient_health_record(
        self,
        patient_id: str,
        record_type: RecordType,
        health_data: Dict[str, Any],
        provider_id: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> HealthRecord:
        """Create new health record on blockchain"""
        try:
            record_id = str(uuid.uuid4())
            
            # Encrypt sensitive health data
            encrypted_data = await self._encrypt_health_data(health_data, patient_id)
            
            # Generate data hash for integrity verification
            data_hash = self._generate_data_hash(health_data)
            
            # Create digital signature
            digital_signature = await self._create_digital_signature(
                record_id, patient_id, provider_id, data_hash
            )
            
            # Create health record
            health_record = HealthRecord(
                record_id=record_id,
                patient_id=patient_id,
                record_type=record_type,
                data_hash=data_hash,
                encrypted_data=encrypted_data,
                metadata=metadata or {},
                timestamp=datetime.utcnow(),
                provider_id=provider_id,
                digital_signature=digital_signature
            )
            
            # Add to patient records
            if patient_id not in self.patient_records:
                self.patient_records[patient_id] = []
            self.patient_records[patient_id].append(health_record)
            
            # Create blockchain transaction
            transaction = await self._create_blockchain_transaction(
                TransactionType.CREATE_RECORD,
                patient_id,
                provider_id,
                record_id,
                {"record_type": record_type.value}
            )
            
            # Add transaction to blockchain
            await self._add_transaction_to_blockchain(transaction)
            
            logger.info(f"Health record created on blockchain: {record_id}")
            return health_record
            
        except Exception as e:
            logger.error(f"Failed to create health record: {e}")
            raise
    
    async def _encrypt_health_data(self, health_data: Dict[str, Any], patient_id: str) -> bytes:
        """Encrypt health data with patient-specific key"""
        try:
            # Generate or retrieve patient encryption key
            encryption_key = await self._get_patient_encryption_key(patient_id)
            
            # Initialize Fernet cipher
            cipher_suite = Fernet(encryption_key)
            
            # Serialize and encrypt data
            serialized_data = json.dumps(health_data).encode()
            encrypted_data = cipher_suite.encrypt(serialized_data)
            
            return encrypted_data
            
        except Exception as e:
            logger.error(f"Data encryption failed: {e}")
            raise
    
    async def _get_patient_encryption_key(self, patient_id: str) -> bytes:
        """Get or generate patient-specific encryption key"""
        if patient_id not in self.encryption_keys:
            # Generate new key for patient
            self.encryption_keys[patient_id] = Fernet.generate_key()
        
        return self.encryption_keys[patient_id]
    
    def _generate_data_hash(self, data: Dict[str, Any]) -> str:
        """Generate hash for data integrity verification"""
        serialized_data = json.dumps(data, sort_keys=True)
        return hashlib.sha256(serialized_data.encode()).hexdigest()
    
    async def _create_digital_signature(
        self, 
        record_id: str, 
        patient_id: str, 
        provider_id: str, 
        data_hash: str
    ) -> str:
        """Create digital signature for record authenticity"""
        signature_data = f"{record_id}{patient_id}{provider_id}{data_hash}"
        signature_hash = hashlib.sha512(signature_data.encode()).hexdigest()
        
        # In production, this would use proper digital signature algorithms
        return signature_hash
    
    async def grant_record_access(
        self,
        patient_id: str,
        accessor_id: str,
        access_level: AccessLevel,
        record_types: List[RecordType],
        purpose: str,
        duration_days: Optional[int] = None,
        conditions: Optional[List[str]] = None
    ) -> AccessPermission:
        """Grant access to health records"""
        try:
            permission_id = str(uuid.uuid4())
            
            # Calculate expiry date
            expiry_date = None
            if duration_days:
                expiry_date = datetime.utcnow() + timedelta(days=duration_days)
            
            # Create access permission
            permission = AccessPermission(
                permission_id=permission_id,
                patient_id=patient_id,
                accessor_id=accessor_id,
                access_level=access_level,
                record_types=record_types,
                granted_date=datetime.utcnow(),
                expiry_date=expiry_date,
                granted_by=patient_id,  # Patient grants their own access
                purpose=purpose,
                conditions=conditions or []
            )
            
            # Add to access permissions
            if patient_id not in self.access_permissions:
                self.access_permissions[patient_id] = []
            self.access_permissions[patient_id].append(permission)
            
            # Create blockchain transaction
            transaction = await self._create_blockchain_transaction(
                TransactionType.GRANT_ACCESS,
                patient_id,
                patient_id,  # Patient is granting access
                None,
                {
                    "accessor_id": accessor_id,
                    "access_level": access_level.value,
                    "record_types": [rt.value for rt in record_types],
                    "purpose": purpose
                }
            )
            
            await self._add_transaction_to_blockchain(transaction)
            
            logger.info(f"Access granted: {permission_id} to {accessor_id}")
            return permission
            
        except Exception as e:
            logger.error(f"Failed to grant access: {e}")
            raise
    
    async def access_health_records(
        self,
        patient_id: str,
        accessor_id: str,
        record_types: Optional[List[RecordType]] = None
    ) -> List[Dict[str, Any]]:
        """Access health records with permission verification"""
        try:
            # Verify access permissions
            has_access = await self._verify_access_permission(
                patient_id, accessor_id, record_types or []
            )
            
            if not has_access:
                raise PermissionError(f"Access denied for {accessor_id} to patient {patient_id}")
            
            # Get patient records
            patient_records = self.patient_records.get(patient_id, [])
            
            # Filter by record types if specified
            if record_types:
                patient_records = [
                    record for record in patient_records 
                    if record.record_type in record_types
                ]
            
            # Decrypt and return records
            decrypted_records = []
            for record in patient_records:
                try:
                    decrypted_data = await self._decrypt_health_data(
                        record.encrypted_data, patient_id
                    )
                    
                    decrypted_records.append({
                        "record_id": record.record_id,
                        "record_type": record.record_type.value,
                        "data": decrypted_data,
                        "metadata": record.metadata,
                        "timestamp": record.timestamp.isoformat(),
                        "provider_id": record.provider_id,
                        "version": record.version
                    })
                    
                except Exception as e:
                    logger.error(f"Failed to decrypt record {record.record_id}: {e}")
                    continue
            
            # Log access transaction
            transaction = await self._create_blockchain_transaction(
                TransactionType.VIEW_RECORD,
                patient_id,
                accessor_id,
                None,
                {"records_accessed": len(decrypted_records)}
            )
            
            await self._add_transaction_to_blockchain(transaction)
            
            return decrypted_records
            
        except Exception as e:
            logger.error(f"Failed to access health records: {e}")
            raise
    
    async def _decrypt_health_data(self, encrypted_data: bytes, patient_id: str) -> Dict[str, Any]:
        """Decrypt health data"""
        try:
            encryption_key = await self._get_patient_encryption_key(patient_id)
            cipher_suite = Fernet(encryption_key)
            
            decrypted_data = cipher_suite.decrypt(encrypted_data)
            return json.loads(decrypted_data.decode())
            
        except Exception as e:
            logger.error(f"Data decryption failed: {e}")
            raise
    
    async def _verify_access_permission(
        self, 
        patient_id: str, 
        accessor_id: str, 
        record_types: List[RecordType]
    ) -> bool:
        """Verify if accessor has permission to access records"""
        try:
            # Get patient access permissions
            permissions = self.access_permissions.get(patient_id, [])
            
            # Check for valid permissions
            for permission in permissions:
                if (permission.accessor_id == accessor_id and
                    self._is_permission_valid(permission) and
                    self._covers_record_types(permission, record_types)):
                    return True
            
            # Check for emergency access
            if accessor_id.startswith("emergency_") and self._is_emergency_scenario():
                return True
            
            return False
            
        except Exception as e:
            logger.error(f"Permission verification failed: {e}")
            return False
    
    def _is_permission_valid(self, permission: AccessPermission) -> bool:
        """Check if permission is still valid"""
        if permission.expiry_date and datetime.utcnow() > permission.expiry_date:
            return False
        return True
    
    def _covers_record_types(
        self, 
        permission: AccessPermission, 
        requested_types: List[RecordType]
    ) -> bool:
        """Check if permission covers requested record types"""
        if not requested_types:  # If no specific types requested, permission covers all
            return True
        
        return all(record_type in permission.record_types for record_type in requested_types)
    
    def _is_emergency_scenario(self) -> bool:
        """Check if this is an emergency scenario (simplified)"""
        # In production, this would have sophisticated emergency detection
        return False
    
    async def create_health_passport(
        self,
        patient_id: str,
        include_vaccination: bool = True,
        include_allergies: bool = True,
        include_medications: bool = True,
        issuing_authority: str = "medoli_ai"
    ) -> HealthPassport:
        """Create digital health passport"""
        try:
            passport_id = str(uuid.uuid4())
            
            # Get patient records
            patient_records = self.patient_records.get(patient_id, [])
            
            # Extract vaccination records
            vaccination_records = []
            if include_vaccination:
                vacc_records = [
                    r for r in patient_records 
                    if r.record_type == RecordType.VACCINATION_RECORDS
                ]
                
                for record in vacc_records:
                    try:
                        decrypted_data = await self._decrypt_health_data(
                            record.encrypted_data, patient_id
                        )
                        vaccination_records.append({
                            "vaccine": decrypted_data.get("vaccine_name"),
                            "date": decrypted_data.get("administration_date"),
                            "lot_number": decrypted_data.get("lot_number"),
                            "provider": record.provider_id
                        })
                    except Exception as e:
                        logger.error(f"Failed to decrypt vaccination record: {e}")
            
            # Extract allergies
            allergies = []
            if include_allergies:
                allergy_records = [
                    r for r in patient_records 
                    if r.record_type == RecordType.MEDICAL_HISTORY
                ]
                for record in allergy_records:
                    try:
                        decrypted_data = await self._decrypt_health_data(
                            record.encrypted_data, patient_id
                        )
                        if "allergies" in decrypted_data:
                            allergies.extend(decrypted_data["allergies"])
                    except Exception as e:
                        logger.error(f"Failed to decrypt allergy data: {e}")
            
            # Extract current medications
            medications = []
            if include_medications:
                med_records = [
                    r for r in patient_records 
                    if r.record_type == RecordType.PRESCRIPTIONS
                ]
                for record in med_records:
                    try:
                        decrypted_data = await self._decrypt_health_data(
                            record.encrypted_data, patient_id
                        )
                        medications.append({
                            "medication": decrypted_data.get("medication_name"),
                            "dosage": decrypted_data.get("dosage"),
                            "frequency": decrypted_data.get("frequency"),
                            "prescriber": record.provider_id
                        })
                    except Exception as e:
                        logger.error(f"Failed to decrypt medication data: {e}")
            
            # Generate QR code content
            qr_content = await self._generate_passport_qr_content(
                passport_id, patient_id, vaccination_records, allergies, medications
            )
            
            # Create health passport
            passport = HealthPassport(
                passport_id=passport_id,
                patient_id=patient_id,
                vaccination_records=vaccination_records,
                emergency_contacts=await self._get_emergency_contacts(patient_id),
                critical_medical_info=await self._get_critical_medical_info(patient_id),
                allergies=list(set(allergies)),  # Remove duplicates
                medications=medications,
                emergency_instructions=await self._get_emergency_instructions(patient_id),
                qr_code=qr_content,
                expiry_date=datetime.utcnow() + timedelta(days=365),  # Valid for 1 year
                issuing_authority=issuing_authority
            )
            
            # Record passport creation on blockchain
            transaction = await self._create_blockchain_transaction(
                TransactionType.CREATE_RECORD,
                patient_id,
                issuing_authority,
                passport_id,
                {"passport_type": "health_passport"}
            )
            
            await self._add_transaction_to_blockchain(transaction)
            
            logger.info(f"Health passport created: {passport_id}")
            return passport
            
        except Exception as e:
            logger.error(f"Failed to create health passport: {e}")
            raise
    
    async def verify_record_integrity(
        self, 
        record_id: str, 
        patient_id: str
    ) -> Dict[str, Any]:
        """Verify integrity of health record using blockchain"""
        try:
            # Find the record
            patient_records = self.patient_records.get(patient_id, [])
            target_record = None
            
            for record in patient_records:
                if record.record_id == record_id:
                    target_record = record
                    break
            
            if not target_record:
                return {"verified": False, "error": "Record not found"}
            
            # Decrypt and hash current data
            decrypted_data = await self._decrypt_health_data(
                target_record.encrypted_data, patient_id
            )
            current_hash = self._generate_data_hash(decrypted_data)
            
            # Compare with stored hash
            hash_match = current_hash == target_record.data_hash
            
            # Verify digital signature
            signature_valid = await self._verify_digital_signature(
                target_record.record_id,
                target_record.patient_id,
                target_record.provider_id,
                target_record.data_hash,
                target_record.digital_signature
            )
            
            # Check blockchain transaction history
            blockchain_verified = await self._verify_blockchain_history(record_id)
            
            return {
                "verified": hash_match and signature_valid and blockchain_verified,
                "hash_match": hash_match,
                "signature_valid": signature_valid,
                "blockchain_verified": blockchain_verified,
                "verification_timestamp": datetime.utcnow().isoformat(),
                "record_created": target_record.timestamp.isoformat(),
                "provider_id": target_record.provider_id
            }
            
        except Exception as e:
            logger.error(f"Record integrity verification failed: {e}")
            return {"verified": False, "error": str(e)}
    
    async def _create_blockchain_transaction(
        self,
        transaction_type: TransactionType,
        patient_id: str,
        actor_id: str,
        record_id: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> BlockchainTransaction:
        """Create blockchain transaction"""
        
        transaction_id = str(uuid.uuid4())
        timestamp = datetime.utcnow()
        
        # Create transaction data for hashing
        transaction_data = {
            "transaction_id": transaction_id,
            "type": transaction_type.value,
            "patient_id": patient_id,
            "actor_id": actor_id,
            "record_id": record_id,
            "timestamp": timestamp.isoformat(),
            "metadata": metadata or {}
        }
        
        # Generate transaction hash
        transaction_hash = hashlib.sha256(
            json.dumps(transaction_data, sort_keys=True).encode()
        ).hexdigest()
        
        # Get previous hash (last transaction in blockchain)
        previous_hash = self.blockchain[-1].transaction_hash if self.blockchain else "0"
        
        # Create digital signature
        digital_signature = await self._create_transaction_signature(
            transaction_hash, actor_id
        )
        
        return BlockchainTransaction(
            transaction_id=transaction_id,
            transaction_type=transaction_type,
            patient_id=patient_id,
            actor_id=actor_id,
            record_id=record_id,
            timestamp=timestamp,
            transaction_hash=transaction_hash,
            previous_hash=previous_hash,
            digital_signature=digital_signature,
            metadata=metadata or {}
        )
    
    async def _add_transaction_to_blockchain(self, transaction: BlockchainTransaction):
        """Add transaction to blockchain with consensus"""
        try:
            # Validate transaction
            is_valid = await self._validate_transaction(transaction)
            
            if not is_valid:
                raise ValueError("Invalid transaction")
            
            # Add to blockchain
            self.blockchain.append(transaction)
            
            # Consensus mechanism (simplified)
            await self._achieve_consensus(transaction)
            
            logger.info(f"Transaction added to blockchain: {transaction.transaction_id}")
            
        except Exception as e:
            logger.error(f"Failed to add transaction to blockchain: {e}")
            raise
    
    # Additional helper methods (simplified implementations)
    async def _generate_passport_qr_content(self, passport_id: str, patient_id: str, vaccinations: List[Dict], allergies: List[str], medications: List[Dict]) -> str:
        return f"https://medoli.ai/passport/{passport_id}"
    
    async def _get_emergency_contacts(self, patient_id: str) -> List[Dict[str, Any]]:
        return [{"name": "Emergency Contact", "phone": "+1-555-0123", "relationship": "family"}]
    
    async def _get_critical_medical_info(self, patient_id: str) -> Dict[str, Any]:
        return {"blood_type": "O+", "organ_donor": True, "advance_directives": False}
    
    async def _get_emergency_instructions(self, patient_id: str) -> List[str]:
        return ["Check for medical alert bracelet", "Contact emergency contact", "Review allergy information"]
    
    async def _verify_digital_signature(self, record_id: str, patient_id: str, provider_id: str, data_hash: str, signature: str) -> bool:
        expected_signature = await self._create_digital_signature(record_id, patient_id, provider_id, data_hash)
        return signature == expected_signature
    
    async def _verify_blockchain_history(self, record_id: str) -> bool:
        # Check if record creation transaction exists in blockchain
        for transaction in self.blockchain:
            if (transaction.record_id == record_id and 
                transaction.transaction_type == TransactionType.CREATE_RECORD):
                return True
        return False
    
    async def _create_transaction_signature(self, transaction_hash: str, actor_id: str) -> str:
        signature_data = f"{transaction_hash}{actor_id}"
        return hashlib.sha256(signature_data.encode()).hexdigest()
    
    async def _validate_transaction(self, transaction: BlockchainTransaction) -> bool:
        # Simplified validation
        return True
    
    async def _achieve_consensus(self, transaction: BlockchainTransaction):
        # Simplified consensus mechanism
        pass

# Global service instance
blockchain_health_records = BlockchainHealthRecords() 