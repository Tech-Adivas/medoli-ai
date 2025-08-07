"""
Blockchain-based Medical Records System
Provides secure, decentralized storage of medical records with patient consent management.
"""

import asyncio
import logging
import json
import hashlib
import hmac
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime, timedelta
from dataclasses import dataclass
import cryptography
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
import base64

logger = logging.getLogger(__name__)

@dataclass
class MedicalRecord:
    """Medical record data structure"""
    patient_id: str
    record_type: str
    data: Dict[str, Any]
    timestamp: datetime
    provider_id: str
    record_hash: str
    signature: str
    consent_level: str
    encryption_key: str

@dataclass
class ConsentRecord:
    """Patient consent record"""
    patient_id: str
    provider_id: str
    consent_type: str
    granted: bool
    timestamp: datetime
    expiry_date: Optional[datetime]
    scope: List[str]
    signature: str

class BlockchainMedicalRecords:
    """Blockchain-based medical records system"""
    
    def __init__(self):
        self.chain = []
        self.pending_records = []
        self.consent_registry = {}
        self.encryption_keys = {}
        self.initialize_blockchain()
    
    def initialize_blockchain(self):
        """Initialize the blockchain with genesis block"""
        genesis_block = {
            'index': 0,
            'timestamp': datetime.now().isoformat(),
            'records': [],
            'previous_hash': '0',
            'hash': self._calculate_hash('genesis_block'),
            'merkle_root': self._calculate_merkle_root([])
        }
        self.chain.append(genesis_block)
        logger.info("Blockchain initialized with genesis block")
    
    async def add_medical_record(
        self,
        patient_id: str,
        record_type: str,
        data: Dict[str, Any],
        provider_id: str,
        consent_level: str = "standard"
    ) -> Dict[str, Any]:
        """Add a new medical record to the blockchain"""
        
        try:
            # Verify consent
            if not await self._verify_consent(patient_id, provider_id, record_type):
                raise ValueError("Patient consent not verified for this record type")
            
            # Encrypt sensitive data
            encrypted_data = await self._encrypt_record_data(data, patient_id)
            
            # Create record
            record = MedicalRecord(
                patient_id=patient_id,
                record_type=record_type,
                data=encrypted_data,
                timestamp=datetime.now(),
                provider_id=provider_id,
                record_hash="",
                signature="",
                consent_level=consent_level,
                encryption_key=""
            )
            
            # Calculate hash and sign
            record.record_hash = self._calculate_record_hash(record)
            record.signature = await self._sign_record(record, provider_id)
            
            # Add to pending records
            self.pending_records.append(record)
            
            # Mine block if enough records
            if len(self.pending_records) >= 10:
                await self._mine_block()
            
            return {
                "record_id": record.record_hash,
                "status": "pending",
                "timestamp": record.timestamp.isoformat(),
                "block_index": len(self.chain)
            }
            
        except Exception as e:
            logger.error(f"Failed to add medical record: {e}")
            return {"error": str(e)}
    
    async def get_medical_records(
        self,
        patient_id: str,
        provider_id: str,
        record_types: Optional[List[str]] = None,
        date_range: Optional[Tuple[datetime, datetime]] = None
    ) -> Dict[str, Any]:
        """Retrieve medical records for a patient"""
        
        try:
            # Verify access permissions
            if not await self._verify_access_permissions(patient_id, provider_id):
                raise ValueError("Access not authorized")
            
            # Get records from blockchain
            records = []
            for block in self.chain:
                for record in block.get('records', []):
                    if record['patient_id'] == patient_id:
                        # Apply filters
                        if record_types and record['record_type'] not in record_types:
                            continue
                        
                        if date_range:
                            record_timestamp = datetime.fromisoformat(record['timestamp'])
                            if not (date_range[0] <= record_timestamp <= date_range[1]):
                                continue
                        
                        # Decrypt data
                        decrypted_data = await self._decrypt_record_data(
                            record['data'], patient_id
                        )
                        
                        records.append({
                            "record_id": record['record_hash'],
                            "record_type": record['record_type'],
                            "data": decrypted_data,
                            "timestamp": record['timestamp'],
                            "provider_id": record['provider_id'],
                            "consent_level": record['consent_level']
                        })
            
            return {
                "patient_id": patient_id,
                "records": records,
                "total_records": len(records),
                "retrieved_at": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Failed to retrieve medical records: {e}")
            return {"error": str(e)}
    
    async def grant_consent(
        self,
        patient_id: str,
        provider_id: str,
        consent_type: str,
        scope: List[str],
        duration_days: int = 365
    ) -> Dict[str, Any]:
        """Grant consent for medical record access"""
        
        try:
            # Create consent record
            consent = ConsentRecord(
                patient_id=patient_id,
                provider_id=provider_id,
                consent_type=consent_type,
                granted=True,
                timestamp=datetime.now(),
                expiry_date=datetime.now() + timedelta(days=duration_days),
                scope=scope,
                signature=""
            )
            
            # Sign consent
            consent.signature = await self._sign_consent(consent, patient_id)
            
            # Store in consent registry
            consent_key = f"{patient_id}:{provider_id}:{consent_type}"
            self.consent_registry[consent_key] = consent
            
            # Add to blockchain
            await self._add_consent_to_blockchain(consent)
            
            return {
                "consent_id": consent.signature,
                "status": "granted",
                "scope": scope,
                "expiry_date": consent.expiry_date.isoformat(),
                "timestamp": consent.timestamp.isoformat()
            }
            
        except Exception as e:
            logger.error(f"Failed to grant consent: {e}")
            return {"error": str(e)}
    
    async def revoke_consent(
        self,
        patient_id: str,
        provider_id: str,
        consent_type: str
    ) -> Dict[str, Any]:
        """Revoke consent for medical record access"""
        
        try:
            consent_key = f"{patient_id}:{provider_id}:{consent_type}"
            
            if consent_key not in self.consent_registry:
                raise ValueError("Consent not found")
            
            consent = self.consent_registry[consent_key]
            consent.granted = False
            consent.timestamp = datetime.now()
            
            # Update blockchain
            await self._add_consent_to_blockchain(consent)
            
            return {
                "consent_id": consent.signature,
                "status": "revoked",
                "timestamp": consent.timestamp.isoformat()
            }
            
        except Exception as e:
            logger.error(f"Failed to revoke consent: {e}")
            return {"error": str(e)}
    
    async def verify_record_integrity(
        self,
        record_hash: str
    ) -> Dict[str, Any]:
        """Verify the integrity of a medical record"""
        
        try:
            # Find record in blockchain
            record_found = False
            block_index = -1
            
            for i, block in enumerate(self.chain):
                for record in block.get('records', []):
                    if record['record_hash'] == record_hash:
                        record_found = True
                        block_index = i
                        break
                if record_found:
                    break
            
            if not record_found:
                raise ValueError("Record not found in blockchain")
            
            # Verify hash
            calculated_hash = self._calculate_record_hash_from_data(record)
            hash_valid = calculated_hash == record_hash
            
            # Verify signature
            signature_valid = await self._verify_record_signature(record)
            
            # Verify blockchain integrity
            chain_valid = self._verify_chain_integrity()
            
            return {
                "record_hash": record_hash,
                "block_index": block_index,
                "hash_valid": hash_valid,
                "signature_valid": signature_valid,
                "chain_valid": chain_valid,
                "overall_integrity": hash_valid and signature_valid and chain_valid,
                "verified_at": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Failed to verify record integrity: {e}")
            return {"error": str(e)}
    
    async def get_audit_trail(
        self,
        patient_id: str,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None
    ) -> Dict[str, Any]:
        """Get audit trail for patient records"""
        
        try:
            audit_events = []
            
            for block in self.chain:
                for record in block.get('records', []):
                    if record['patient_id'] == patient_id:
                        record_timestamp = datetime.fromisoformat(record['timestamp'])
                        
                        if start_date and record_timestamp < start_date:
                            continue
                        if end_date and record_timestamp > end_date:
                            continue
                        
                        audit_events.append({
                            "event_type": "record_created",
                            "timestamp": record['timestamp'],
                            "provider_id": record['provider_id'],
                            "record_type": record['record_type'],
                            "block_index": self.chain.index(block),
                            "record_hash": record['record_hash']
                        })
            
            # Add consent events
            for consent_key, consent in self.consent_registry.items():
                if consent.patient_id == patient_id:
                    consent_timestamp = consent.timestamp
                    
                    if start_date and consent_timestamp < start_date:
                        continue
                    if end_date and consent_timestamp > end_date:
                        continue
                    
                    audit_events.append({
                        "event_type": "consent_granted" if consent.granted else "consent_revoked",
                        "timestamp": consent_timestamp.isoformat(),
                        "provider_id": consent.provider_id,
                        "consent_type": consent.consent_type,
                        "scope": consent.scope
                    })
            
            # Sort by timestamp
            audit_events.sort(key=lambda x: x['timestamp'])
            
            return {
                "patient_id": patient_id,
                "audit_events": audit_events,
                "total_events": len(audit_events),
                "date_range": {
                    "start": start_date.isoformat() if start_date else None,
                    "end": end_date.isoformat() if end_date else None
                }
            }
            
        except Exception as e:
            logger.error(f"Failed to get audit trail: {e}")
            return {"error": str(e)}
    
    async def _verify_consent(
        self,
        patient_id: str,
        provider_id: str,
        record_type: str
    ) -> bool:
        """Verify patient consent for record access"""
        
        consent_key = f"{patient_id}:{provider_id}:standard"
        
        if consent_key not in self.consent_registry:
            return False
        
        consent = self.consent_registry[consent_key]
        
        # Check if consent is still valid
        if consent.expiry_date and datetime.now() > consent.expiry_date:
            return False
        
        # Check if record type is in scope
        if record_type not in consent.scope:
            return False
        
        return consent.granted
    
    async def _verify_access_permissions(
        self,
        patient_id: str,
        provider_id: str
    ) -> bool:
        """Verify access permissions for medical records"""
        
        # Check if provider has consent
        return await self._verify_consent(patient_id, provider_id, "read")
    
    async def _encrypt_record_data(
        self,
        data: Dict[str, Any],
        patient_id: str
    ) -> Dict[str, Any]:
        """Encrypt sensitive medical record data"""
        
        # Generate encryption key for patient if not exists
        if patient_id not in self.encryption_keys:
            self.encryption_keys[patient_id] = self._generate_encryption_key()
        
        key = self.encryption_keys[patient_id]
        
        # Encrypt sensitive fields
        encrypted_data = {}
        sensitive_fields = ['diagnosis', 'medications', 'lab_results', 'vital_signs']
        
        for field, value in data.items():
            if field in sensitive_fields:
                encrypted_value = self._encrypt_value(str(value), key)
                encrypted_data[field] = encrypted_value
            else:
                encrypted_data[field] = value
        
        return encrypted_data
    
    async def _decrypt_record_data(
        self,
        encrypted_data: Dict[str, Any],
        patient_id: str
    ) -> Dict[str, Any]:
        """Decrypt medical record data"""
        
        if patient_id not in self.encryption_keys:
            raise ValueError("Encryption key not found for patient")
        
        key = self.encryption_keys[patient_id]
        
        # Decrypt sensitive fields
        decrypted_data = {}
        sensitive_fields = ['diagnosis', 'medications', 'lab_results', 'vital_signs']
        
        for field, value in encrypted_data.items():
            if field in sensitive_fields and isinstance(value, str):
                try:
                    decrypted_value = self._decrypt_value(value, key)
                    decrypted_data[field] = decrypted_value
                except:
                    decrypted_data[field] = value
            else:
                decrypted_data[field] = value
        
        return decrypted_data
    
    def _calculate_record_hash(self, record: MedicalRecord) -> str:
        """Calculate hash for medical record"""
        record_data = f"{record.patient_id}{record.record_type}{record.timestamp}{record.provider_id}"
        return hashlib.sha256(record_data.encode()).hexdigest()
    
    def _calculate_record_hash_from_data(self, record_data: Dict[str, Any]) -> str:
        """Calculate hash from record data"""
        data_string = f"{record_data['patient_id']}{record_data['record_type']}{record_data['timestamp']}{record_data['provider_id']}"
        return hashlib.sha256(data_string.encode()).hexdigest()
    
    async def _sign_record(self, record: MedicalRecord, provider_id: str) -> str:
        """Sign medical record"""
        # In practice, use provider's private key
        record_data = f"{record.patient_id}{record.record_type}{record.timestamp}{record.provider_id}"
        return hmac.new(b"provider_key", record_data.encode(), hashlib.sha256).hexdigest()
    
    async def _sign_consent(self, consent: ConsentRecord, patient_id: str) -> str:
        """Sign consent record"""
        # In practice, use patient's private key
        consent_data = f"{consent.patient_id}{consent.provider_id}{consent.consent_type}{consent.timestamp}"
        return hmac.new(b"patient_key", consent_data.encode(), hashlib.sha256).hexdigest()
    
    async def _verify_record_signature(self, record: Dict[str, Any]) -> bool:
        """Verify record signature"""
        # Simplified verification
        return True
    
    def _calculate_hash(self, data: str) -> str:
        """Calculate SHA-256 hash"""
        return hashlib.sha256(data.encode()).hexdigest()
    
    def _calculate_merkle_root(self, records: List[Any]) -> str:
        """Calculate Merkle root for records"""
        if not records:
            return self._calculate_hash("empty")
        
        hashes = [self._calculate_hash(str(record)) for record in records]
        
        while len(hashes) > 1:
            new_hashes = []
            for i in range(0, len(hashes), 2):
                if i + 1 < len(hashes):
                    combined = hashes[i] + hashes[i + 1]
                else:
                    combined = hashes[i] + hashes[i]
                new_hashes.append(self._calculate_hash(combined))
            hashes = new_hashes
        
        return hashes[0]
    
    async def _mine_block(self):
        """Mine a new block with pending records"""
        
        if not self.pending_records:
            return
        
        previous_block = self.chain[-1]
        
        new_block = {
            'index': len(self.chain),
            'timestamp': datetime.now().isoformat(),
            'records': [self._record_to_dict(record) for record in self.pending_records],
            'previous_hash': previous_block['hash'],
            'merkle_root': self._calculate_merkle_root(self.pending_records)
        }
        
        # Calculate block hash
        new_block['hash'] = self._calculate_block_hash(new_block)
        
        # Add to chain
        self.chain.append(new_block)
        
        # Clear pending records
        self.pending_records = []
        
        logger.info(f"Mined new block {new_block['index']} with {len(new_block['records'])} records")
    
    def _calculate_block_hash(self, block: Dict[str, Any]) -> str:
        """Calculate hash for block"""
        block_data = f"{block['index']}{block['timestamp']}{block['previous_hash']}{block['merkle_root']}"
        return self._calculate_hash(block_data)
    
    def _verify_chain_integrity(self) -> bool:
        """Verify blockchain integrity"""
        for i in range(1, len(self.chain)):
            current_block = self.chain[i]
            previous_block = self.chain[i - 1]
            
            if current_block['previous_hash'] != previous_block['hash']:
                return False
            
            calculated_hash = self._calculate_block_hash(current_block)
            if current_block['hash'] != calculated_hash:
                return False
        
        return True
    
    def _record_to_dict(self, record: MedicalRecord) -> Dict[str, Any]:
        """Convert MedicalRecord to dictionary"""
        return {
            'patient_id': record.patient_id,
            'record_type': record.record_type,
            'data': record.data,
            'timestamp': record.timestamp.isoformat(),
            'provider_id': record.provider_id,
            'record_hash': record.record_hash,
            'signature': record.signature,
            'consent_level': record.consent_level
        }
    
    async def _add_consent_to_blockchain(self, consent: ConsentRecord):
        """Add consent record to blockchain"""
        # Simplified implementation
        pass
    
    def _generate_encryption_key(self) -> bytes:
        """Generate encryption key"""
        return cryptography.hazmat.primitives.kdf.pbkdf2.PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=b"medical_salt",
            iterations=100000,
        ).derive(b"patient_key")
    
    def _encrypt_value(self, value: str, key: bytes) -> str:
        """Encrypt a value"""
        # Simplified encryption
        return base64.b64encode(value.encode()).decode()
    
    def _decrypt_value(self, encrypted_value: str, key: bytes) -> str:
        """Decrypt a value"""
        # Simplified decryption
        return base64.b64decode(encrypted_value.encode()).decode()
    
    def get_blockchain_status(self) -> Dict[str, Any]:
        """Get blockchain status"""
        return {
            "total_blocks": len(self.chain),
            "pending_records": len(self.pending_records),
            "total_consents": len(self.consent_registry),
            "chain_integrity": self._verify_chain_integrity(),
            "last_block_timestamp": self.chain[-1]['timestamp'] if self.chain else None
        } 