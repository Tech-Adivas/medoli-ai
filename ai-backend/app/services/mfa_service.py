"""
Multi-Factor Authentication Service
Implements TOTP-based MFA for enhanced security
"""

import pyotp
import qrcode
import base64
from io import BytesIO
from typing import Optional, Dict, Any
from datetime import datetime, timedelta
import structlog

logger = structlog.get_logger()

class MFAService:
    """Multi-Factor Authentication service using TOTP"""
    
    def __init__(self):
        self.issuer_name = "Medoli AI Healthcare"
        self.backup_codes = {}  # In production, store in database
    
    def generate_secret(self, user_id: str, user_email: str) -> str:
        """Generate a new TOTP secret for a user"""
        try:
            # Generate a random base32 secret
            secret = pyotp.random_base32()
            
            logger.info("MFA secret generated", user_id=user_id)
            return secret
            
        except Exception as e:
            logger.error("Failed to generate MFA secret", user_id=user_id, error=str(e))
            raise
    
    def generate_qr_code(self, secret: str, user_email: str) -> str:
        """Generate QR code for MFA setup"""
        try:
            # Create TOTP URI
            totp_uri = pyotp.totp.TOTP(secret).provisioning_uri(
                name=user_email,
                issuer_name=self.issuer_name
            )
            
            # Generate QR code
            qr = qrcode.QRCode(version=1, box_size=10, border=5)
            qr.add_data(totp_uri)
            qr.make(fit=True)
            
            # Create QR code image
            img = qr.make_image(fill_color="black", back_color="white")
            
            # Convert to base64
            buffer = BytesIO()
            img.save(buffer, format='PNG')
            qr_base64 = base64.b64encode(buffer.getvalue()).decode()
            
            logger.info("MFA QR code generated", user_email=user_email)
            return qr_base64
            
        except Exception as e:
            logger.error("Failed to generate MFA QR code", user_email=user_email, error=str(e))
            raise
    
    def verify_totp(self, secret: str, token: str, window: int = 1) -> bool:
        """Verify a TOTP token"""
        try:
            totp = pyotp.TOTP(secret)
            is_valid = totp.verify(token, valid_window=window)
            
            if is_valid:
                logger.info("MFA token verified successfully")
            else:
                logger.warning("MFA token verification failed")
            
            return is_valid
            
        except Exception as e:
            logger.error("MFA token verification error", error=str(e))
            return False
    
    def generate_backup_codes(self, user_id: str, count: int = 10) -> list:
        """Generate backup codes for account recovery"""
        try:
            backup_codes = []
            for _ in range(count):
                # Generate 8-digit backup code
                code = pyotp.random_base32()[:8].upper()
                backup_codes.append(code)
            
            # Store backup codes (in production, hash them)
            self.backup_codes[user_id] = backup_codes
            
            logger.info("Backup codes generated", user_id=user_id, count=count)
            return backup_codes
            
        except Exception as e:
            logger.error("Failed to generate backup codes", user_id=user_id, error=str(e))
            raise
    
    def verify_backup_code(self, user_id: str, code: str) -> bool:
        """Verify a backup code"""
        try:
            if user_id in self.backup_codes:
                user_codes = self.backup_codes[user_id]
                if code.upper() in user_codes:
                    # Remove used backup code
                    user_codes.remove(code.upper())
                    logger.info("Backup code verified and consumed", user_id=user_id)
                    return True
            
            logger.warning("Invalid backup code", user_id=user_id)
            return False
            
        except Exception as e:
            logger.error("Backup code verification error", user_id=user_id, error=str(e))
            return False
    
    def is_mfa_enabled(self, user_id: str) -> bool:
        """Check if MFA is enabled for a user"""
        # In production, check database
        return user_id in self.backup_codes
    
    def disable_mfa(self, user_id: str) -> bool:
        """Disable MFA for a user"""
        try:
            if user_id in self.backup_codes:
                del self.backup_codes[user_id]
                logger.info("MFA disabled", user_id=user_id)
                return True
            
            logger.warning("MFA not enabled for user", user_id=user_id)
            return False
            
        except Exception as e:
            logger.error("Failed to disable MFA", user_id=user_id, error=str(e))
            return False
    
    def get_mfa_status(self, user_id: str) -> Dict[str, Any]:
        """Get MFA status for a user"""
        try:
            is_enabled = self.is_mfa_enabled(user_id)
            backup_codes_count = len(self.backup_codes.get(user_id, []))
            
            return {
                "mfa_enabled": is_enabled,
                "backup_codes_remaining": backup_codes_count,
                "last_updated": datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            logger.error("Failed to get MFA status", user_id=user_id, error=str(e))
            return {
                "mfa_enabled": False,
                "backup_codes_remaining": 0,
                "error": str(e)
            } 