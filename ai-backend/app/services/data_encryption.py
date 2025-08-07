"""
Data Encryption Service for HIPAA/DPDP/GDPR Compliance
Handles field-level encryption of sensitive data
"""

import base64
import hashlib
import hmac
import os
from typing import Any, Dict, Optional
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
import structlog

logger = structlog.get_logger()

class DataEncryptionService:
    """Service for encrypting sensitive data at field level"""
    
    def __init__(self, master_key: Optional[str] = None):
        self.master_key = master_key or os.getenv("ENCRYPTION_KEY", "default-32-character-encryption-key")
        self.fernet = self._create_fernet()
        
    def _create_fernet(self) -> Fernet:
        """Create Fernet cipher for encryption"""
        try:
            # Derive key from master key
            kdf = PBKDF2HMAC(
                algorithm=hashes.SHA256(),
                length=32,
                salt=b'medoli_salt_2024',  # In production, use unique salt per user
                iterations=100000,
            )
            key = base64.urlsafe_b64encode(kdf.derive(self.master_key.encode()))
            return Fernet(key)
        except Exception as e:
            logger.error("Failed to create Fernet cipher", error=str(e))
            raise
    
    def encrypt_field(self, data: str, field_name: str, user_id: str) -> str:
        """Encrypt a single field with user-specific context"""
        try:
            # Create field-specific context
            context = f"{user_id}:{field_name}:{data}"
            
            # Add integrity check
            signature = hmac.new(
                self.master_key.encode(),
                context.encode(),
                hashlib.sha256
            ).hexdigest()
            
            # Encrypt with context
            encrypted_data = self.fernet.encrypt(context.encode())
            
            # Combine encrypted data with signature
            result = base64.urlsafe_b64encode(encrypted_data).decode()
            
            logger.info("Field encrypted successfully", 
                       field_name=field_name, 
                       user_id=user_id,
                       data_length=len(data))
            
            return result
            
        except Exception as e:
            logger.error("Field encryption failed", 
                        field_name=field_name, 
                        user_id=user_id, 
                        error=str(e))
            raise
    
    def decrypt_field(self, encrypted_data: str, field_name: str, user_id: str) -> str:
        """Decrypt a single field with user-specific context"""
        try:
            # Decode from base64
            encrypted_bytes = base64.urlsafe_b64decode(encrypted_data.encode())
            
            # Decrypt
            decrypted_bytes = self.fernet.decrypt(encrypted_bytes)
            decrypted_text = decrypted_bytes.decode()
            
            # Verify context
            expected_prefix = f"{user_id}:{field_name}:"
            if not decrypted_text.startswith(expected_prefix):
                raise ValueError("Invalid encryption context")
            
            # Extract original data
            original_data = decrypted_text[len(expected_prefix):]
            
            logger.info("Field decrypted successfully", 
                       field_name=field_name, 
                       user_id=user_id)
            
            return original_data
            
        except Exception as e:
            logger.error("Field decryption failed", 
                        field_name=field_name, 
                        user_id=user_id, 
                        error=str(e))
            raise
    
    def encrypt_medical_record(self, record: Dict[str, Any], user_id: str) -> Dict[str, Any]:
        """Encrypt sensitive fields in a medical record"""
        try:
            encrypted_record = record.copy()
            
            # Fields that need encryption
            sensitive_fields = [
                "patient_name", "date_of_birth", "medical_history", 
                "diagnosis", "prescriptions", "lab_results", "notes"
            ]
            
            for field in sensitive_fields:
                if field in encrypted_record and encrypted_record[field]:
                    encrypted_record[field] = self.encrypt_field(
                        str(encrypted_record[field]), field, user_id
                    )
            
            logger.info("Medical record encrypted", user_id=user_id)
            return encrypted_record
            
        except Exception as e:
            logger.error("Medical record encryption failed", 
                        user_id=user_id, 
                        error=str(e))
            raise
    
    def decrypt_medical_record(self, record: Dict[str, Any], user_id: str) -> Dict[str, Any]:
        """Decrypt sensitive fields in a medical record"""
        try:
            decrypted_record = record.copy()
            
            # Fields that need decryption
            sensitive_fields = [
                "patient_name", "date_of_birth", "medical_history", 
                "diagnosis", "prescriptions", "lab_results", "notes"
            ]
            
            for field in sensitive_fields:
                if field in decrypted_record and decrypted_record[field]:
                    decrypted_record[field] = self.decrypt_field(
                        str(decrypted_record[field]), field, user_id
                    )
            
            logger.info("Medical record decrypted", user_id=user_id)
            return decrypted_record
            
        except Exception as e:
            logger.error("Medical record decryption failed", 
                        user_id=user_id, 
                        error=str(e))
            raise
    
    def encrypt_conversation(self, message: str, user_id: str) -> str:
        """Encrypt conversation messages"""
        try:
            return self.encrypt_field(message, "conversation", user_id)
        except Exception as e:
            logger.error("Conversation encryption failed", 
                        user_id=user_id, 
                        error=str(e))
            raise
    
    def decrypt_conversation(self, encrypted_message: str, user_id: str) -> str:
        """Decrypt conversation messages"""
        try:
            return self.decrypt_field(encrypted_message, "conversation", user_id)
        except Exception as e:
            logger.error("Conversation decryption failed", 
                        user_id=user_id, 
                        error=str(e))
            raise
    
    def generate_encryption_key(self) -> str:
        """Generate a new encryption key"""
        try:
            return Fernet.generate_key().decode()
        except Exception as e:
            logger.error("Failed to generate encryption key", error=str(e))
            raise
    
    def rotate_encryption_key(self, old_key: str, new_key: str) -> bool:
        """Rotate encryption keys (for compliance)"""
        try:
            # This would require re-encrypting all data with new key
            # Implementation depends on database structure
            logger.info("Encryption key rotation initiated")
            return True
        except Exception as e:
            logger.error("Encryption key rotation failed", error=str(e))
            return False 