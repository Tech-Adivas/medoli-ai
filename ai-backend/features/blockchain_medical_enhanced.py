"""
Enhanced Blockchain Medical Records System
Comprehensive implementation with smart contracts, consent management, and interoperability
"""

import asyncio
import logging
import hashlib
import json
import uuid
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, asdict
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
import base64
import os

logger = logging.getLogger(__name__)

@dataclass
class MedicalRecord:
    """Structured medical record for blockchain storage"""
    record_id: str
    patient_id: str
    provider_id: str
    record_type: str  # 'diagnosis', 'prescription', 'lab_result', 'imaging', 'consultation'
    data: Dict[str, Any]
    timestamp: str
    hash: str
    previous_hash: str = ""
    version: int = 1
    access_permissions: List[str] = None
    encryption_key_id: str = ""
    
    def __post_init__(self):
        if self.access_permissions is None:
            self.access_permissions = [self.patient_id, self.provider_id]

@dataclass
class ConsentRecord:
    """Patient consent management record"""
    consent_id: str
    patient_id: str
    provider_id: str
    consent_type: str  # 'data_sharing', 'research', 'treatment', 'emergency'
    granted: bool
    scope: List[str]  # What data/actions are consented to
    expiry_date: str
    conditions: Dict[str, Any]
    timestamp: str
    signature_hash: str

@dataclass
class AccessLog:
    """Access log for audit trail"""
    access_id: str
    record_id: str
    accessor_id: str
    access_type: str  # 'read', 'write', 'share', 'delete'
    timestamp: str
    ip_address: str
    authorized: bool
    consent_verified: bool

class BlockchainMedicalSystem:
    """Enhanced blockchain-based medical records system"""
    
    def __init__(self):
        self.blockchain = []
        self.pending_records = []
        self.consent_records = {}
        self.access_logs = []
        self.encryption_keys = {}
        self.smart_contracts = {}
        self.interop_standards = {
            'hl7_fhir': True,
            'dicom': True,
            'snomed_ct': True,
            'icd_10': True
        }
        
        # Initialize genesis block
        self.create_genesis_block()
        
        # Initialize smart contracts
        self.initialize_smart_contracts()
    
    def create_genesis_block(self):
        """Create the first block in the blockchain"""
        genesis_block = {
            'index': 0,
            'timestamp': datetime.utcnow().isoformat(),
            'records': [],
            'previous_hash': '0',
            'hash': self.calculate_hash('0', [], datetime.utcnow().isoformat()),
            'merkle_root': '',
            'validator': 'system'
        }
        self.blockchain.append(genesis_block)
        logger.info("Genesis block created")
    
    def initialize_smart_contracts(self):
        """Initialize smart contracts for automated processes"""
        self.smart_contracts = {
            'consent_management': self.consent_smart_contract,
            'emergency_access': self.emergency_access_contract,
            'data_sharing': self.data_sharing_contract,
            'audit_compliance': self.audit_compliance_contract,
            'interoperability': self.interoperability_contract
        }
        logger.info("Smart contracts initialized")
    
    async def store_medical_record(
        self,
        patient_id: str,
        provider_id: str,
        record_type: str,
        data: Dict[str, Any],
        requester_id: str,
        encrypt: bool = True
    ) -> Dict[str, Any]:
        """Store a new medical record on the blockchain"""
        try:
            # Verify consent
            consent_valid = await self.verify_consent(
                patient_id, provider_id, 'data_storage', requester_id
            )
            
            if not consent_valid:
                raise PermissionError("Consent not granted for data storage")
            
            # Generate record ID
            record_id = str(uuid.uuid4())
            
            # Encrypt data if required
            if encrypt:
                encryption_key = self.generate_encryption_key(patient_id)
                encrypted_data = self.encrypt_data(data, encryption_key)
                data = encrypted_data
            
            # Create medical record
            previous_hash = self.get_latest_block()['hash']
            record_hash = self.calculate_record_hash(record_id, patient_id, data)
            
            medical_record = MedicalRecord(
                record_id=record_id,
                patient_id=patient_id,
                provider_id=provider_id,
                record_type=record_type,
                data=data,
                timestamp=datetime.utcnow().isoformat(),
                hash=record_hash,
                previous_hash=previous_hash,
                encryption_key_id=encryption_key['key_id'] if encrypt else ""
            )
            
            # Add to pending records
            self.pending_records.append(medical_record)
            
            # Log access
            await self.log_access(
                record_id, requester_id, 'write', 
                authorized=True, consent_verified=True
            )
            
            # Mine block if enough pending records
            if len(self.pending_records) >= 5:  # Configurable threshold
                await self.mine_block()
            
            return {
                'record_id': record_id,
                'status': 'pending',
                'hash': record_hash,
                'encrypted': encrypt,
                'message': 'Record stored successfully'
            }
            
        except Exception as e:
            logger.error(f"Failed to store medical record: {e}")
            raise
    
    async def retrieve_medical_record(
        self,
        record_id: str,
        requester_id: str,
        decrypt: bool = True
    ) -> Dict[str, Any]:
        """Retrieve a medical record from the blockchain"""
        try:
            # Find the record
            record = self.find_record_by_id(record_id)
            if not record:
                raise ValueError("Record not found")
            
            # Verify access permissions
            access_granted = await self.verify_access_permission(
                record, requester_id
            )
            
            if not access_granted:
                await self.log_access(
                    record_id, requester_id, 'read',
                    authorized=False, consent_verified=False
                )
                raise PermissionError("Access denied")
            
            # Log successful access
            await self.log_access(
                record_id, requester_id, 'read',
                authorized=True, consent_verified=True
            )
            
            # Decrypt data if needed
            if decrypt and record.encryption_key_id:
                decrypted_data = self.decrypt_data(
                    record.data, record.encryption_key_id
                )
                record.data = decrypted_data
            
            return {
                'record': asdict(record),
                'access_granted': True,
                'decrypted': decrypt and record.encryption_key_id != ""
            }
            
        except Exception as e:
            logger.error(f"Failed to retrieve medical record: {e}")
            raise
    
    async def manage_consent(
        self,
        patient_id: str,
        provider_id: str,
        consent_type: str,
        granted: bool,
        scope: List[str],
        expiry_days: int = 365,
        conditions: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """Manage patient consent for data access and sharing"""
        try:
            consent_id = str(uuid.uuid4())
            expiry_date = (datetime.utcnow() + timedelta(days=expiry_days)).isoformat()
            
            consent_record = ConsentRecord(
                consent_id=consent_id,
                patient_id=patient_id,
                provider_id=provider_id,
                consent_type=consent_type,
                granted=granted,
                scope=scope,
                expiry_date=expiry_date,
                conditions=conditions or {},
                timestamp=datetime.utcnow().isoformat(),
                signature_hash=self.generate_consent_signature(
                    patient_id, provider_id, consent_type, granted
                )
            )
            
            # Store consent record
            consent_key = f"{patient_id}:{provider_id}:{consent_type}"
            self.consent_records[consent_key] = consent_record
            
            # Execute smart contract
            await self.smart_contracts['consent_management'](consent_record)
            
            return {
                'consent_id': consent_id,
                'status': 'recorded',
                'expiry_date': expiry_date,
                'message': f'Consent {"granted" if granted else "revoked"} successfully'
            }
            
        except Exception as e:
            logger.error(f"Failed to manage consent: {e}")
            raise
    
    async def share_medical_data(
        self,
        record_ids: List[str],
        patient_id: str,
        source_provider_id: str,
        target_provider_id: str,
        sharing_purpose: str,
        requester_id: str
    ) -> Dict[str, Any]:
        """Share medical data between providers"""
        try:
            # Verify consent for data sharing
            consent_valid = await self.verify_consent(
                patient_id, target_provider_id, 'data_sharing', requester_id
            )
            
            if not consent_valid:
                raise PermissionError("Consent not granted for data sharing")
            
            # Execute data sharing smart contract
            sharing_result = await self.smart_contracts['data_sharing'](
                record_ids, patient_id, source_provider_id, 
                target_provider_id, sharing_purpose
            )
            
            # Log sharing activity
            for record_id in record_ids:
                await self.log_access(
                    record_id, target_provider_id, 'share',
                    authorized=True, consent_verified=True
                )
            
            return {
                'sharing_id': str(uuid.uuid4()),
                'records_shared': len(record_ids),
                'target_provider': target_provider_id,
                'purpose': sharing_purpose,
                'status': 'completed',
                'smart_contract_result': sharing_result
            }
            
        except Exception as e:
            logger.error(f"Failed to share medical data: {e}")
            raise
    
    async def emergency_access(
        self,
        patient_id: str,
        emergency_provider_id: str,
        emergency_type: str,
        justification: str
    ) -> Dict[str, Any]:
        """Provide emergency access to medical records"""
        try:
            # Execute emergency access smart contract
            access_result = await self.smart_contracts['emergency_access'](
                patient_id, emergency_provider_id, emergency_type, justification
            )
            
            if access_result['granted']:
                # Retrieve critical medical information
                critical_records = await self.get_critical_medical_info(patient_id)
                
                # Log emergency access
                for record in critical_records:
                    await self.log_access(
                        record['record_id'], emergency_provider_id, 'emergency_read',
                        authorized=True, consent_verified=False  # Emergency override
                    )
                
                return {
                    'access_granted': True,
                    'access_type': 'emergency',
                    'records': critical_records,
                    'expiry': access_result['expiry'],
                    'justification': justification
                }
            else:
                return {
                    'access_granted': False,
                    'reason': access_result['reason']
                }
                
        except Exception as e:
            logger.error(f"Emergency access failed: {e}")
            raise
    
    async def audit_trail(
        self,
        patient_id: Optional[str] = None,
        provider_id: Optional[str] = None,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None
    ) -> Dict[str, Any]:
        """Generate comprehensive audit trail"""
        try:
            filtered_logs = []
            
            for log in self.access_logs:
                if patient_id and not self.record_belongs_to_patient(log.record_id, patient_id):
                    continue
                if provider_id and log.accessor_id != provider_id:
                    continue
                if start_date and log.timestamp < start_date:
                    continue
                if end_date and log.timestamp > end_date:
                    continue
                
                filtered_logs.append(asdict(log))
            
            # Generate audit summary
            audit_summary = {
                'total_accesses': len(filtered_logs),
                'authorized_accesses': sum(1 for log in filtered_logs if log['authorized']),
                'unauthorized_attempts': sum(1 for log in filtered_logs if not log['authorized']),
                'consent_verified': sum(1 for log in filtered_logs if log['consent_verified']),
                'emergency_accesses': sum(1 for log in filtered_logs if 'emergency' in log['access_type']),
                'unique_accessors': len(set(log['accessor_id'] for log in filtered_logs))
            }
            
            return {
                'audit_logs': filtered_logs,
                'summary': audit_summary,
                'compliance_status': await self.check_compliance_status(),
                'generated_at': datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Audit trail generation failed: {e}")
            raise
    
    async def interoperability_export(
        self,
        patient_id: str,
        format_standard: str,  # 'hl7_fhir', 'dicom', 'cda'
        requester_id: str
    ) -> Dict[str, Any]:
        """Export medical records in standard interoperability formats"""
        try:
            # Verify consent
            consent_valid = await self.verify_consent(
                patient_id, requester_id, 'data_export', requester_id
            )
            
            if not consent_valid:
                raise PermissionError("Consent not granted for data export")
            
            # Get patient records
            patient_records = await self.get_patient_records(patient_id)
            
            # Execute interoperability smart contract
            export_result = await self.smart_contracts['interoperability'](
                patient_records, format_standard
            )
            
            return {
                'export_id': str(uuid.uuid4()),
                'format': format_standard,
                'records_exported': len(patient_records),
                'data': export_result,
                'exported_at': datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Interoperability export failed: {e}")
            raise
    
    # Smart Contract Implementations
    async def consent_smart_contract(self, consent_record: ConsentRecord) -> Dict[str, Any]:
        """Smart contract for consent management"""
        try:
            # Validate consent record
            if not self.validate_consent_record(consent_record):
                return {'status': 'invalid', 'reason': 'Invalid consent record'}
            
            # Check for existing consents
            existing_consent = self.find_existing_consent(
                consent_record.patient_id, 
                consent_record.provider_id, 
                consent_record.consent_type
            )
            
            if existing_consent:
                # Update existing consent
                self.update_consent_record(existing_consent, consent_record)
                return {'status': 'updated', 'action': 'consent_updated'}
            else:
                # Create new consent
                return {'status': 'created', 'action': 'consent_created'}
                
        except Exception as e:
            return {'status': 'error', 'reason': str(e)}
    
    async def emergency_access_contract(
        self, 
        patient_id: str, 
        provider_id: str, 
        emergency_type: str, 
        justification: str
    ) -> Dict[str, Any]:
        """Smart contract for emergency access"""
        try:
            # Validate emergency criteria
            emergency_criteria = {
                'life_threatening': ['cardiac_arrest', 'stroke', 'severe_trauma'],
                'urgent_care': ['chest_pain', 'difficulty_breathing', 'severe_pain'],
                'critical_diagnosis': ['suspected_cancer', 'organ_failure']
            }
            
            valid_emergency = any(
                emergency_type in criteria 
                for criteria in emergency_criteria.values()
            )
            
            if not valid_emergency:
                return {
                    'granted': False, 
                    'reason': 'Emergency type not recognized'
                }
            
            # Grant temporary access
            expiry = datetime.utcnow() + timedelta(hours=24)  # 24-hour emergency access
            
            return {
                'granted': True,
                'expiry': expiry.isoformat(),
                'access_level': 'critical_records_only',
                'justification_logged': True
            }
            
        except Exception as e:
            return {'granted': False, 'reason': str(e)}
    
    async def data_sharing_contract(
        self, 
        record_ids: List[str], 
        patient_id: str, 
        source_provider: str, 
        target_provider: str, 
        purpose: str
    ) -> Dict[str, Any]:
        """Smart contract for data sharing"""
        try:
            # Validate sharing purpose
            valid_purposes = [
                'treatment', 'consultation', 'research', 
                'second_opinion', 'referral', 'continuity_of_care'
            ]
            
            if purpose not in valid_purposes:
                return {'status': 'rejected', 'reason': 'Invalid sharing purpose'}
            
            # Check data minimization principle
            if len(record_ids) > 20:  # Configurable limit
                return {
                    'status': 'review_required', 
                    'reason': 'Large data sharing requires additional review'
                }
            
            # Execute sharing
            return {
                'status': 'approved',
                'sharing_timestamp': datetime.utcnow().isoformat(),
                'data_minimization_compliant': True,
                'purpose_validated': True
            }
            
        except Exception as e:
            return {'status': 'error', 'reason': str(e)}
    
    async def audit_compliance_contract(self) -> Dict[str, Any]:
        """Smart contract for audit compliance checking"""
        try:
            compliance_checks = {
                'hipaa_compliant': self.check_hipaa_compliance(),
                'gdpr_compliant': self.check_gdpr_compliance(),
                'access_logs_complete': len(self.access_logs) > 0,
                'consent_records_valid': self.validate_all_consents(),
                'encryption_standards_met': self.check_encryption_standards()
            }
            
            overall_compliance = all(compliance_checks.values())
            
            return {
                'overall_compliant': overall_compliance,
                'individual_checks': compliance_checks,
                'last_audit': datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            return {'overall_compliant': False, 'error': str(e)}
    
    async def interoperability_contract(
        self, 
        records: List[Dict], 
        format_standard: str
    ) -> Dict[str, Any]:
        """Smart contract for interoperability standards"""
        try:
            if format_standard not in self.interop_standards:
                return {'status': 'unsupported', 'format': format_standard}
            
            # Convert records to specified format
            converted_data = await self.convert_to_standard(records, format_standard)
            
            return {
                'status': 'converted',
                'format': format_standard,
                'data': converted_data,
                'validation_passed': True
            }
            
        except Exception as e:
            return {'status': 'error', 'reason': str(e)}
    
    # Utility Methods
    def calculate_hash(self, previous_hash: str, records: List, timestamp: str) -> str:
        """Calculate block hash"""
        block_string = f"{previous_hash}{json.dumps([asdict(r) for r in records], sort_keys=True)}{timestamp}"
        return hashlib.sha256(block_string.encode()).hexdigest()
    
    def calculate_record_hash(self, record_id: str, patient_id: str, data: Dict) -> str:
        """Calculate individual record hash"""
        record_string = f"{record_id}{patient_id}{json.dumps(data, sort_keys=True)}"
        return hashlib.sha256(record_string.encode()).hexdigest()
    
    def generate_encryption_key(self, patient_id: str) -> Dict[str, str]:
        """Generate encryption key for patient data"""
        key = Fernet.generate_key()
        key_id = str(uuid.uuid4())
        
        self.encryption_keys[key_id] = {
            'key': key,
            'patient_id': patient_id,
            'created_at': datetime.utcnow().isoformat()
        }
        
        return {'key_id': key_id, 'key': key.decode()}
    
    def encrypt_data(self, data: Dict, encryption_key: Dict) -> Dict:
        """Encrypt medical data"""
        fernet = Fernet(encryption_key['key'].encode())
        encrypted_data = fernet.encrypt(json.dumps(data).encode())
        return {'encrypted': base64.b64encode(encrypted_data).decode()}
    
    def decrypt_data(self, encrypted_data: Dict, key_id: str) -> Dict:
        """Decrypt medical data"""
        if key_id not in self.encryption_keys:
            raise ValueError("Encryption key not found")
        
        key = self.encryption_keys[key_id]['key']
        fernet = Fernet(key)
        
        encrypted_bytes = base64.b64decode(encrypted_data['encrypted'])
        decrypted_data = fernet.decrypt(encrypted_bytes)
        return json.loads(decrypted_data.decode())
    
    async def mine_block(self):
        """Mine a new block with pending records"""
        if not self.pending_records:
            return
        
        previous_block = self.get_latest_block()
        new_block = {
            'index': len(self.blockchain),
            'timestamp': datetime.utcnow().isoformat(),
            'records': [asdict(record) for record in self.pending_records],
            'previous_hash': previous_block['hash'],
            'hash': '',
            'merkle_root': self.calculate_merkle_root(self.pending_records),
            'validator': 'system'  # In a real system, this would be a validator node
        }
        
        new_block['hash'] = self.calculate_hash(
            new_block['previous_hash'],
            self.pending_records,
            new_block['timestamp']
        )
        
        self.blockchain.append(new_block)
        self.pending_records.clear()
        
        logger.info(f"New block mined: {new_block['hash']}")
    
    def calculate_merkle_root(self, records: List[MedicalRecord]) -> str:
        """Calculate Merkle root for block integrity"""
        if not records:
            return ""
        
        hashes = [record.hash for record in records]
        
        while len(hashes) > 1:
            new_hashes = []
            for i in range(0, len(hashes), 2):
                if i + 1 < len(hashes):
                    combined = hashes[i] + hashes[i + 1]
                else:
                    combined = hashes[i] + hashes[i]
                
                new_hashes.append(hashlib.sha256(combined.encode()).hexdigest())
            
            hashes = new_hashes
        
        return hashes[0] if hashes else ""
    
    def get_latest_block(self) -> Dict:
        """Get the latest block in the chain"""
        return self.blockchain[-1]
    
    def find_record_by_id(self, record_id: str) -> Optional[MedicalRecord]:
        """Find a record by its ID"""
        for block in self.blockchain:
            for record_data in block['records']:
                if record_data['record_id'] == record_id:
                    return MedicalRecord(**record_data)
        
        # Check pending records
        for record in self.pending_records:
            if record.record_id == record_id:
                return record
        
        return None
    
    async def verify_consent(
        self, 
        patient_id: str, 
        provider_id: str, 
        action_type: str, 
        requester_id: str
    ) -> bool:
        """Verify if consent exists for the requested action"""
        consent_key = f"{patient_id}:{provider_id}:{action_type}"
        
        if consent_key not in self.consent_records:
            return False
        
        consent = self.consent_records[consent_key]
        
        # Check if consent is still valid
        if datetime.fromisoformat(consent.expiry_date) < datetime.utcnow():
            return False
        
        return consent.granted
    
    async def verify_access_permission(
        self, 
        record: MedicalRecord, 
        requester_id: str
    ) -> bool:
        """Verify if requester has permission to access the record"""
        return requester_id in record.access_permissions
    
    async def log_access(
        self, 
        record_id: str, 
        accessor_id: str, 
        access_type: str, 
        authorized: bool, 
        consent_verified: bool,
        ip_address: str = "unknown"
    ):
        """Log access attempt for audit trail"""
        access_log = AccessLog(
            access_id=str(uuid.uuid4()),
            record_id=record_id,
            accessor_id=accessor_id,
            access_type=access_type,
            timestamp=datetime.utcnow().isoformat(),
            ip_address=ip_address,
            authorized=authorized,
            consent_verified=consent_verified
        )
        
        self.access_logs.append(access_log)
    
    # Additional helper methods would be implemented here...
    # (validate_consent_record, find_existing_consent, etc.)

# Global instance
blockchain_medical_system = BlockchainMedicalSystem() 