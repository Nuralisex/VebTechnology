from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.user import User


class UserRepository:
    @staticmethod
    def get_by_email(session: Session, email: str) -> User | None:
        return session.scalar(select(User).where(User.email == email.casefold()))

    @staticmethod
    def get_by_id(session: Session, user_id: int) -> User | None:
        return session.get(User, user_id)

    @staticmethod
    def create(session: Session, *, email: str, password_hash: str) -> User:
        user = User(email=email.casefold(), password_hash=password_hash, role="user")
        session.add(user)
        session.flush()
        return user

    @staticmethod
    def list(session: Session, *, offset: int, limit: int) -> list[User]:
        return list(
            session.scalars(
                select(User).order_by(User.created_at.desc()).offset(offset).limit(limit)
            )
        )
