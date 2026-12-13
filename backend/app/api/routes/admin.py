from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import db_session, require_admin
from app.models.user import User
from app.repositories.users import UserRepository
from app.schemas.auth import UserRead

router = APIRouter(prefix="/admin", tags=["administration"])


@router.get("/users", response_model=list[UserRead])
def list_users(
    session: Session = Depends(db_session),
    _: User = Depends(require_admin),
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=100),
) -> list[User]:
    return UserRepository.list(session, offset=offset, limit=limit)
