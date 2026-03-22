"""
User API Routes
"""
from fastapi import APIRouter, HTTPException, Depends, status
from sqlalchemy.orm import Session
from datetime import timedelta
from typing import Optional
import uuid

from app.db.session import get_db
from app.models.user import User
from app.schemas.user import (
    UserCreate,
    UserLogin,
    PhoneLogin,
    Token,
    UserResponse,
    VerificationCodeRequest,
    VerificationCodeResponse,
)
from app.services.auth import (
    get_password_hash,
    verify_password,
    create_access_token,
    get_current_user,
    VerificationCodeService,
)
from app.config import settings

router = APIRouter()


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(user_data: UserCreate, db: Session = Depends(get_db)):
    """
    Register a new user
    
    - **email**: User email (must be unique)
    - **password**: Password (min 6 characters)
    - **nickname**: Optional nickname
    - **phone**: Optional phone number
    """
    # Check if email already exists
    existing_user = db.query(User).filter(User.email == user_data.email).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="该邮箱已被注册"
        )
    
    # Check if phone already exists (if provided)
    if user_data.phone:
        existing_phone = db.query(User).filter(User.phone == user_data.phone).first()
        if existing_phone:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="该手机号已被注册"
            )
    
    # Create new user
    user = User(
        id=uuid.uuid4(),
        email=user_data.email,
        password_hash=get_password_hash(user_data.password),
        nickname=user_data.nickname,
        phone=user_data.phone,
    )
    
    db.add(user)
    db.commit()
    db.refresh(user)
    
    return user


@router.post("/login", response_model=Token)
async def login(credentials: UserLogin, db: Session = Depends(get_db)):
    """
    Login with email and password
    
    Returns JWT access token
    """
    # Find user by email
    user = db.query(User).filter(User.email == credentials.email).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="邮箱或密码错误",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Verify password
    if not verify_password(credentials.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="邮箱或密码错误",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Create access token
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": str(user.id)},
        expires_delta=access_token_expires
    )
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "expires_in": int(access_token_expires.total_seconds())
    }


@router.post("/login/phone", response_model=Token)
async def phone_login(credentials: PhoneLogin, db: Session = Depends(get_db)):
    """
    Login with phone and verification code
    
    - **phone**: 11-digit phone number
    - **verification_code**: 6-digit code sent via SMS
    """
    # Verify the code
    if not VerificationCodeService.verify_code(
        credentials.phone, 
        credentials.verification_code
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="验证码错误或已过期",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Find or create user by phone
    user = db.query(User).filter(User.phone == credentials.phone).first()
    if not user:
        # Auto-create user for phone login
        user = User(
            id=uuid.uuid4(),
            email=f"{credentials.phone}@phone.user",
            password_hash=get_password_hash(str(uuid.uuid4())),  # Random password
            phone=credentials.phone,
        )
        db.add(user)
        db.commit()
        db.refresh(user)
    
    # Create access token
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": str(user.id)},
        expires_delta=access_token_expires
    )
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "expires_in": int(access_token_expires.total_seconds())
    }


@router.post("/verification-code", response_model=VerificationCodeResponse)
async def send_verification_code(request: VerificationCodeRequest):
    """
    Send verification code to phone number
    
    **Mock Implementation**: Code is printed to console instead of sending SMS
    """
    code = VerificationCodeService.generate_code(request.phone)
    
    return {
        "message": "验证码已发送（请查看控制台输出）",
        "expires_in": 300  # 5 minutes
    }


@router.get("/me", response_model=UserResponse)
async def get_current_user_info(current_user: User = Depends(get_current_user)):
    """
    Get current user information
    
    Requires valid JWT token
    """
    return current_user


@router.put("/me", response_model=UserResponse)
async def update_current_user(
    nickname: Optional[str] = None,
    avatar_url: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Update current user profile
    """
    if nickname is not None:
        current_user.nickname = nickname
    if avatar_url is not None:
        current_user.avatar_url = avatar_url
    
    db.commit()
    db.refresh(current_user)
    
    return current_user


@router.get("/{user_id}", response_model=UserResponse)
async def get_user(user_id: str, db: Session = Depends(get_db)):
    """
    Get user by ID
    """
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在"
        )
    
    return user
