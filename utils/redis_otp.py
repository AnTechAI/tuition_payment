import redis
import json
import secrets
import string
import os
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
import logging

logger = logging.getLogger(__name__)

class RedisOTPManager:
    def __init__(self):
        # Lấy cấu hình Redis từ biến môi trường
        host = os.getenv("REDIS_HOST", "localhost")
        port = int(os.getenv("REDIS_PORT", "6379"))
        db = int(os.getenv("REDIS_DB", "0"))
        password = os.getenv("REDIS_PASSWORD", None)
        
        try:
            self.redis = redis.Redis(
                host=host, 
                port=port, 
                db=db, 
                password=password,
                decode_responses=True
            )
            self.redis.ping()  # Test connection
            logger.info(f"Redis connection established successfully to {host}:{port}")
        except redis.ConnectionError as e:
            logger.error(f"Failed to connect to Redis: {e}")
            raise
    
    def _generate_otp_code(self, length: int = 6) -> str:
        """Generate random OTP code"""
        return ''.join(secrets.choice(string.digits) for _ in range(length))
    
    def generate_otp(self, transaction_id: int, ttl_minutes: int = 5) -> str:
        """Generate and store OTP for transaction"""
        otp_code = self._generate_otp_code()
        expires_at = datetime.utcnow() + timedelta(minutes=ttl_minutes)
        
        otp_data = {
            "code": otp_code,
            "expires_at": expires_at.isoformat(),
            "retry_count": 0,
            "verified": False,
            "created_at": datetime.utcnow().isoformat(),
            "transaction_id": transaction_id
        }
        
        key = f"otp:{transaction_id}"
        ttl_seconds = max(1, int(ttl_minutes * 60))  # Minimum 1 second
        
        try:
            self.redis.setex(key, ttl_seconds, json.dumps(otp_data))
            logger.info(f"OTP generated for transaction {transaction_id}")
            return otp_code
        except Exception as e:
            logger.error(f"Failed to store OTP in Redis: {e}")
            raise
    
    def verify_otp(self, transaction_id: int, input_code: str) -> Dict[str, Any]:
        """Verify OTP code and return result with details"""
        key = f"otp:{transaction_id}"
        
        try:
            data = self.redis.get(key)
            if not data:
                return {
                    "success": False,
                    "error": "OTP not found or expired",
                    "remaining_attempts": 0
                }
            
            otp_data = json.loads(data)
            expires_at = datetime.fromisoformat(otp_data["expires_at"])
            
            # Check if expired
            if datetime.utcnow() > expires_at:
                self.redis.delete(key)
                return {
                    "success": False,
                    "error": "OTP expired",
                    "remaining_attempts": 0
                }
            
            # Check if already verified
            if otp_data["verified"]:
                return {
                    "success": False,
                    "error": "OTP already used",
                    "remaining_attempts": 0
                }
            
            # Verify code
            if otp_data["code"] == input_code:
                otp_data["verified"] = True
                otp_data["verified_at"] = datetime.utcnow().isoformat()
                self.redis.setex(key, 300, json.dumps(otp_data))  # Keep for 5 more minutes
                logger.info(f"OTP verified successfully for transaction {transaction_id}")
                return {
                    "success": True,
                    "error": None,
                    "remaining_attempts": 0
                }
            else:
                # Increment retry count
                otp_data["retry_count"] += 1
                remaining_attempts = 3 - otp_data["retry_count"]
                
                if otp_data["retry_count"] >= 3:
                    self.redis.delete(key)  # Max retries reached
                    logger.warning(f"Max OTP retries reached for transaction {transaction_id}")
                    return {
                        "success": False,
                        "error": "Maximum retry attempts reached",
                        "remaining_attempts": 0
                    }
                else:
                    self.redis.setex(key, 300, json.dumps(otp_data))
                    logger.warning(f"Invalid OTP attempt {otp_data['retry_count']}/3 for transaction {transaction_id}")
                    return {
                        "success": False,
                        "error": f"Invalid OTP. {remaining_attempts} attempts remaining",
                        "remaining_attempts": remaining_attempts
                    }
        
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse OTP data from Redis: {e}")
            return {
                "success": False,
                "error": "OTP data corrupted",
                "remaining_attempts": 0
            }
        except Exception as e:
            logger.error(f"Failed to verify OTP: {e}")
            return {
                "success": False,
                "error": "OTP verification failed",
                "remaining_attempts": 0
            }
    
    def get_otp_status(self, transaction_id: int) -> Optional[Dict[str, Any]]:
        """Get current OTP status for transaction"""
        key = f"otp:{transaction_id}"
        
        try:
            data = self.redis.get(key)
            if not data:
                return None
            
            otp_data = json.loads(data)
            expires_at = datetime.fromisoformat(otp_data["expires_at"])
            
            # Check if expired
            if datetime.utcnow() > expires_at:
                self.redis.delete(key)
                return None
            
            return {
                "transaction_id": transaction_id,
                "retry_count": otp_data["retry_count"],
                "verified": otp_data["verified"],
                "expires_at": expires_at,
                "remaining_attempts": 3 - otp_data["retry_count"]
            }
        
        except Exception as e:
            logger.error(f"Failed to get OTP status: {e}")
            return None
    
    def delete_otp(self, transaction_id: int) -> bool:
        """Delete OTP for transaction"""
        key = f"otp:{transaction_id}"
        
        try:
            result = self.redis.delete(key)
            logger.info(f"OTP deleted for transaction {transaction_id}")
            return result > 0
        except Exception as e:
            logger.error(f"Failed to delete OTP: {e}")
            return False
    
    def cleanup_expired_otps(self) -> int:
        """Clean up expired OTPs (manual cleanup)"""
        try:
            pattern = "otp:*"
            keys = self.redis.keys(pattern)
            cleaned_count = 0
            
            for key in keys:
                data = self.redis.get(key)
                if data:
                    try:
                        otp_data = json.loads(data)
                        expires_at = datetime.fromisoformat(otp_data["expires_at"])
                        if datetime.utcnow() > expires_at:
                            self.redis.delete(key)
                            cleaned_count += 1
                    except:
                        # If data is corrupted, delete it
                        self.redis.delete(key)
                        cleaned_count += 1
            
            logger.info(f"Cleaned up {cleaned_count} expired OTPs")
            return cleaned_count
        except Exception as e:
            logger.error(f"Failed to cleanup expired OTPs: {e}")
            return 0

# Global instance
otp_manager = RedisOTPManager()
