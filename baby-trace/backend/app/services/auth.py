"""
Authentication Service - JWT and Password Hashing
"""
from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
from passlib.context import CryptContext
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.config import settings
from app.db.session import get_db
from app.models.user import User

# Password hashing context
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# OAuth2 scheme
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/users/login")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify password against hash"""
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    """Hash password using bcrypt"""
    return pwd_context.hash(password)


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """Create JWT access token"""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt


def decode_access_token(token: str) -> Optional[dict]:
    """Decode JWT access token"""
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        return payload
    except JWTError:
        return None


async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
) -> User:
    """Get current user from JWT token"""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    payload = decode_access_token(token)
    if payload is None:
        raise credentials_exception
    
    user_id: str = payload.get("sub")
    if user_id is None:
        raise credentials_exception
    
    user = db.query(User).filter(User.id == user_id).first()
    if user is None:
        raise credentials_exception
    
    return user


class VerificationCodeService:
    """
    Verification Code Service (Mock Implementation)
    In production, integrate with SMS provider (Aliyun SMS, Tencent SMS, etc.)
    """
    # In-memory storage for demo (use Redis in production)
    _codes: dict = {}
    
    @classmethod
    def generate_code(cls, phone: str) -> str:
        """Generate 6-digit verification code"""
        import random
        code = ''.join([str(random.randint(0, 9)) for _ in range(6)])
        
        # Store code with expiration (5 minutes)
        cls._codes[phone] = {
            'code': code,
            'expires_at': datetime.utcnow() + timedelta(minutes=5)
        }
        
        # In production: send SMS here
        print(f"[SMS] Verification code for {phone}: {code}")
        
        return code
    
    @classmethod
    def verify_code(cls, phone: str, code: str) -> bool:
        """Verify the code"""
        if phone not in cls._codes:
            return False
        
        stored = cls._codes[phone]
        
        # Check expiration
        if datetime.utcnow() > stored['expires_at']:
            del cls._codes[phone]
            return False
        
        # Check code
        if stored['code'] != code:
            return False
        
        # Code used, delete it
        del cls._codes[phone]
        return True
    
    @classmethod
    def clear_code(cls, phone: str):
        """Clear verification code"""
        if phone in cls._codes:
            del cls._codes[phone]
