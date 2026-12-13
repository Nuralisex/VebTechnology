from collections.abc import Generator

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.core.security import decode_access_token
from app.db.session import get_db
from app.models.user import User
from app.repositories.users import UserRepository

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/token")


def db_session(session: Session = Depends(get_db)) -> Generator[Session, None, None]:
    yield session


def get_current_user(
    token: str = Depends(oauth2_scheme), session: Session = Depends(db_session)
) -> User:
    credentials_error = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Не удалось проверить токен доступа",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        claims = decode_access_token(token)
        subject = claims.get("sub")
        if not isinstance(subject, str) or not subject.isdecimal():
            raise credentials_error
    except (jwt.InvalidTokenError, ValueError):
        raise credentials_error

    user = UserRepository.get_by_id(session, int(subject))
    if user is None:
        raise credentials_error
    return user


def require_admin(current_user: User = Depends(get_current_user)) -> User:
    if current_user.role != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Недостаточно прав")
    return current_user
