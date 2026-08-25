"""
User management system
"""
from database import SessionLocal, User, AuditLog
from datetime import datetime, timedelta
from config import PASSWORD_MIN_LENGTH, MAX_LOGIN_ATTEMPTS, LOCKOUT_TIME
from typing import Optional, Tuple

class UserManager:
    """Manage user operations"""
    
    def __init__(self):
        self.db = SessionLocal()
        self.login_attempts = {}
    
    def create_user(self, username: str, email: str, password: str, full_name: str) -> Tuple[bool, str]:
        """
        Create new user
        
        Args:
            username: Username
            email: Email address
            password: Password
            full_name: Full name
            
        Returns:
            Tuple of (success, message)
        """
        try:
            # Validate password
            if len(password) < PASSWORD_MIN_LENGTH:
                return False, f"Şifre en az {PASSWORD_MIN_LENGTH} karakter olmalıdır"
            
            # Check if user exists
            existing_user = self.db.query(User).filter(
                (User.username == username) | (User.email == email)
            ).first()
            
            if existing_user:
                return False, "Bu kullanıcı adı veya email zaten kayıtlı"
            
            # Create new user
            new_user = User(
                username=username,
                email=email,
                full_name=full_name,
                balance=0.0
            )
            new_user.set_password(password)
            
            self.db.add(new_user)
            self.db.commit()
            self.db.refresh(new_user)
            
            # Log audit
            self._log_audit(new_user.id, "USER_CREATED", f"Yeni kullanıcı oluşturuldu: {username}", "success")
            
            return True, "Kullanıcı başarıyla oluşturuldu"
        
        except Exception as e:
            self.db.rollback()
            return False, f"Hata: {str(e)}"
    
    def login_user(self, username: str, password: str) -> Tuple[Optional[User], str]:
        """
        Authenticate user
        
        Args:
            username: Username
            password: Password
            
        Returns:
            Tuple of (User object or None, message)
        """
        try:
            # Check login attempts
            if username in self.login_attempts:
                attempts, lockout_time = self.login_attempts[username]
                if attempts >= MAX_LOGIN_ATTEMPTS:
                    if datetime.now() < lockout_time:
                        remaining = (lockout_time - datetime.now()).seconds // 60
                        return None, f"Çok fazla başarısız giriş. {remaining} dakika sonra tekrar deneyin"
                    else:
                        del self.login_attempts[username]
            
            # Find user
            user = self.db.query(User).filter(User.username == username).first()
            
            if not user:
                self._record_login_attempt(username)
                return None, "Kullanıcı adı veya şifre yanlış"
            
            if not user.is_active:
                return None, "Bu hesap deaktif edilmiştir"
            
            # Verify password
            if not user.verify_password(password):
                self._record_login_attempt(username)
                return None, "Kullanıcı adı veya şifre yanlış"
            
            # Success
            user.last_login = datetime.utcnow()
            self.db.commit()
            
            # Clear login attempts
            if username in self.login_attempts:
                del self.login_attempts[username]
            
            # Log audit
            self._log_audit(user.id, "LOGIN_SUCCESS", "Başarılı giriş", "success")
            
            return user, "Giriş başarılı"
        
        except Exception as e:
            return None, f"Hata: {str(e)}"
    
    def _record_login_attempt(self, username: str):
        """Record failed login attempt"""
        if username not in self.login_attempts:
            self.login_attempts[username] = [1, datetime.now() + timedelta(seconds=LOCKOUT_TIME)]
        else:
            attempts, _ = self.login_attempts[username]
            self.login_attempts[username] = [attempts + 1, datetime.now() + timedelta(seconds=LOCKOUT_TIME)]
    
    def change_password(self, user_id: int, old_password: str, new_password: str) -> Tuple[bool, str]:
        """
        Change user password
        
        Args:
            user_id: User ID
            old_password: Old password
            new_password: New password
            
        Returns:
            Tuple of (success, message)
        """
        try:
            user = self.db.query(User).filter(User.id == user_id).first()
            
            if not user:
                return False, "Kullanıcı bulunamadı"
            
            if not user.verify_password(old_password):
                return False, "Eski şifre yanlış"
            
            if len(new_password) < PASSWORD_MIN_LENGTH:
                return False, f"Yeni şifre en az {PASSWORD_MIN_LENGTH} karakter olmalıdır"
            
            user.set_password(new_password)
            self.db.commit()
            
            self._log_audit(user_id, "PASSWORD_CHANGED", "Şifre değiştirildi", "success")
            
            return True, "Şifre başarıyla değiştirildi"
        
        except Exception as e:
            self.db.rollback()
            return False, f"Hata: {str(e)}"
    
    def get_user(self, user_id: int) -> Optional[User]:
        """Get user by ID"""
        return self.db.query(User).filter(User.id == user_id).first()
    
    def get_user_by_username(self, username: str) -> Optional[User]:
        """Get user by username"""
        return self.db.query(User).filter(User.username == username).first()
    
    def _log_audit(self, user_id: int, action: str, details: str, status: str):
        """Log audit event"""
        try:
            audit_log = AuditLog(
                user_id=user_id,
                action=action,
                details=details,
                status=status
            )
            self.db.add(audit_log)
            self.db.commit()
        except Exception as e:
            print(f"Audit log error: {str(e)}")
    
    def __del__(self):
        """Cleanup"""
        self.db.close()
