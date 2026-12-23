"""Регистрация, вход и получение профиля."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from .database import get_db
from .models import User
from .schemas import LoginRequest, RegisterRequest, TokenResponse, UserResponse
from .security import (
    DUMMY_HASH,
    create_access_token,
    get_current_user,
    hash_password,
    unauthorized,
    verify_password,
)

router = APIRouter()


@router.post("/auth/register", response_model=UserResponse, status_code=201, tags=["auth"])
def register(data: RegisterRequest, db: Session = Depends(get_db)):
    email = data.email.lower()
    user = User(email=email, password_hash=hash_password(data.password))
    db.add(user)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        # Уникальность email контролируется также самой БД.
        if db.scalar(select(User.id).where(User.email == email)) is not None:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email уже занят") from None
        raise
    db.refresh(user)
    return user


@router.post("/auth/login", response_model=TokenResponse, tags=["auth"])
def login(data: LoginRequest, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.email == data.email.lower()))
    if user is None:
        verify_password(data.password, DUMMY_HASH)
        raise unauthorized()
    if not verify_password(data.password, user.password_hash):
        raise unauthorized()
    return TokenResponse(access_token=create_access_token(user.id))


@router.get("/users/me", response_model=UserResponse, tags=["users"])
def me(user: User = Depends(get_current_user)):
    return user
