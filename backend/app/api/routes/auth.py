from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.api.deps import db_session, get_current_user
from app.core.security import (
    DUMMY_PASSWORD_HASH,
    create_access_token,
    hash_password,
    verify_password,
)
from app.models.user import User
from app.repositories.users import UserRepository
from app.schemas.auth import TokenResponse, UserCreate, UserRead

router = APIRouter(prefix="/auth", tags=["authentication"])


@router.post("/register", response_model=UserRead, status_code=status.HTTP_201_CREATED)
def register(payload: UserCreate, session: Session = Depends(db_session)) -> User:
    email = str(payload.email).casefold()
    if UserRepository.get_by_email(session, email):
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email уже используется")
    user = User(email=email, password_hash=hash_password(payload.password), role="user")
    session.add(user)
    try:
        session.commit()
    except IntegrityError:
        session.rollback()
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email уже используется")
    session.refresh(user)
    return user


@router.post("/token", response_model=TokenResponse)
def login(
    credentials: OAuth2PasswordRequestForm = Depends(),
    session: Session = Depends(db_session),
) -> TokenResponse:
    email = credentials.username.casefold()
    user = UserRepository.get_by_email(session, email)
    password_hash = user.password_hash if user else DUMMY_PASSWORD_HASH
    password_is_valid = verify_password(credentials.password, password_hash)
    if user is None or not password_is_valid:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Неверный email или пароль",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token, expires_in = create_access_token(str(user.id))
    return TokenResponse(access_token=access_token, expires_in=expires_in)


@router.get("/me", response_model=UserRead)
def read_current_user(current_user: User = Depends(get_current_user)) -> User:
    return current_user
