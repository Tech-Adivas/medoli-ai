"""
End-to-end encryption for medical data
"""

import base64
import hashlib
import os
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from typing import Dict, Any, Optional, Union
import json
import logging

logger = logging.getLogger(__name__)

class EncryptionService:
    def __init__(self):
        self.master_key = self._get_or_create_master_key()
        self.fernet = Fernet(self.master_key)
        
    def _get_or_create_master_key(self) -> bytes:
        key_file = os.getenv("ENCRYPTION_KEY_FILE", "/app/keys/master.key")
        
        if os.path.exists(key_file):
            with open(key_file, 'rb') as f:
                return f.read()
        else:
            key = Fernet.generate_key()
            os.makedirs(os.path.dirname(key_file), exist_ok=True)
            with open(key_file, 'wb') as f:
                f.write(key)
            return key

    def encrypt_data(self, data: Union[str, Dict[str, Any]]) -> str:
        try:
            if isinstance(data, dict):
                data = json.dumps(data)
            
            encrypted_data = self.fernet.encrypt(data.encode())
            return base64.b64encode(encrypted_data).decode()
            
        except Exception as e:
            logger.error(f"Encryption failed: {e}")
            raise

    def decrypt_data(self, encrypted_data: str) -> str:
        try:
            encrypted_bytes = base64.b64decode(encrypted_data.encode())
            decrypted_data = self.fernet.decrypt(encrypted_bytes)
            return decrypted_data.decode()
            
        except Exception as e:
            logger.error(f"Decryption failed: {e}")
            raise

    def encrypt_phi(self, phi_data: Dict[str, Any], patient_id: str) -> str:
        try:
            patient_key = self._derive_patient_key(patient_id)
            patient_fernet = Fernet(patient_key)
            
            phi_json = json.dumps(phi_data)
            encrypted_phi = patient_fernet.encrypt(phi_json.encode())
            
            return base64.b64encode(encrypted_phi).decode()
            
        except Exception as e:
            logger.error(f"PHI encryption failed: {e}")
            raise

    def decrypt_phi(self, encrypted_phi: str, patient_id: str) -> Dict[str, Any]:
        try:
            patient_key = self._derive_patient_key(patient_id)
            patient_fernet = Fernet(patient_key)
            
            encrypted_bytes = base64.b64decode(encrypted_phi.encode())
            decrypted_data = patient_fernet.decrypt(encrypted_bytes)
            
            return json.loads(decrypted_data.decode())
            
        except Exception as e:
            logger.error(f"PHI decryption failed: {e}")
            raise

    def _derive_patient_key(self, patient_id: str) -> bytes:
        salt = hashlib.sha256(patient_id.encode()).digest()[:16]
        
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000
        )
        
        key = kdf.derive(self.master_key)
        return base64.urlsafe_b64encode(key)

    def generate_rsa_keypair(self) -> tuple[bytes, bytes]:
        private_key = rsa.generate_private_key(
            public_exponent=65537,
            key_size=2048
        )
        
        private_pem = private_key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.PKCS8,
            encryption_algorithm=serialization.NoEncryption()
        )
        
        public_key = private_key.public_key()
        public_pem = public_key.public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo
        )
        
        return private_pem, public_pem

    def encrypt_with_public_key(self, data: str, public_key_pem: bytes) -> str:
        try:
            public_key = serialization.load_pem_public_key(public_key_pem)
            
            encrypted_data = public_key.encrypt(
                data.encode(),
                padding.OAEP(
                    mgf=padding.MGF1(algorithm=hashes.SHA256()),
                    algorithm=hashes.SHA256(),
                    label=None
                )
            )
            
            return base64.b64encode(encrypted_data).decode()
            
        except Exception as e:
            logger.error(f"Public key encryption failed: {e}")
            raise

    def decrypt_with_private_key(self, encrypted_data: str, private_key_pem: bytes) -> str:
        try:
            private_key = serialization.load_pem_private_key(private_key_pem, password=None)
            
            encrypted_bytes = base64.b64decode(encrypted_data.encode())
            decrypted_data = private_key.decrypt(
                encrypted_bytes,
                padding.OAEP(
                    mgf=padding.MGF1(algorithm=hashes.SHA256()),
                    algorithm=hashes.SHA256(),
                    label=None
                )
            )
            
            return decrypted_data.decode()
            
        except Exception as e:
            logger.error(f"Private key decryption failed: {e}")
            raise

    def hash_password(self, password: str, salt: Optional[bytes] = None) -> tuple[str, str]:
        if salt is None:
            salt = os.urandom(32)
        
        pwdhash = hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt, 100000)
        
        return base64.b64encode(pwdhash).decode(), base64.b64encode(salt).decode()

    def verify_password(self, password: str, stored_hash: str, stored_salt: str) -> bool:
        try:
            salt = base64.b64decode(stored_salt.encode())
            pwdhash = hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt, 100000)
            stored_hash_bytes = base64.b64decode(stored_hash.encode())
            
            return pwdhash == stored_hash_bytes
            
        except Exception as e:
            logger.error(f"Password verification failed: {e}")
            return False

    def encrypt_file(self, file_path: str, output_path: str) -> bool:
        try:
            with open(file_path, 'rb') as infile:
                file_data = infile.read()
            
            encrypted_data = self.fernet.encrypt(file_data)
            
            with open(output_path, 'wb') as outfile:
                outfile.write(encrypted_data)
            
            return True
            
        except Exception as e:
            logger.error(f"File encryption failed: {e}")
            return False

    def decrypt_file(self, encrypted_file_path: str, output_path: str) -> bool:
        try:
            with open(encrypted_file_path, 'rb') as infile:
                encrypted_data = infile.read()
            
            decrypted_data = self.fernet.decrypt(encrypted_data)
            
            with open(output_path, 'wb') as outfile:
                outfile.write(decrypted_data)
            
            return True
            
        except Exception as e:
            logger.error(f"File decryption failed: {e}")
            return False

    def secure_delete(self, file_path: str) -> bool:
        try:
            if not os.path.exists(file_path):
                return True
            
            file_size = os.path.getsize(file_path)
            
            with open(file_path, 'r+b') as file:
                for _ in range(3):
                    file.seek(0)
                    file.write(os.urandom(file_size))
                    file.flush()
                    os.fsync(file.fileno())
            
            os.remove(file_path)
            return True
            
        except Exception as e:
            logger.error(f"Secure delete failed: {e}")
            return False

encryption_service = EncryptionService()

def encrypt_data(data: Union[str, Dict[str, Any]]) -> str:
    return encryption_service.encrypt_data(data)

def decrypt_data(encrypted_data: str) -> str:
    return encryption_service.decrypt_data(encrypted_data)

def encrypt_phi(phi_data: Dict[str, Any], patient_id: str) -> str:
    return encryption_service.encrypt_phi(phi_data, patient_id)

def decrypt_phi(encrypted_phi: str, patient_id: str) -> Dict[str, Any]:
    return encryption_service.decrypt_phi(encrypted_phi, patient_id)
