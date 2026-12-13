import re
import unicodedata
from hashlib import sha256

from sqlalchemy import func, or_, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session, selectinload

from app.models.tag import Tag
from app.models.task import Task, TaskDetail


def _slugify(value: str) -> str:
    normalized = unicodedata.normalize("NFKC", value).casefold().strip()
    slug = re.sub(r"[^\w-]+", "-", normalized, flags=re.UNICODE).strip("-")
    suffix = sha256(normalized.encode("utf-8")).hexdigest()[:8]
    return f"{slug[:31] or 'tag'}-{suffix}"


class TaskRepository:
    @staticmethod
    def list_for_owner(
        session: Session,
        *,
        owner_id: int,
        offset: int,
        limit: int,
        status: str | None,
        priority: str | None,
        search: str | None,
    ) -> tuple[list[Task], int]:
        filters = [Task.owner_id == owner_id]
        if status:
            filters.append(Task.status == status)
        if priority:
            filters.append(Task.priority == priority)
        if search:
            pattern = f"%{search}%"
            filters.append(
                or_(Task.title.ilike(pattern), Task.detail.has(TaskDetail.description.ilike(pattern)))
            )

        total = session.scalar(select(func.count(Task.id)).where(*filters)) or 0
        statement = (
            select(Task)
            .options(selectinload(Task.detail), selectinload(Task.tags))
            .where(*filters)
            .order_by(Task.created_at.desc(), Task.id.desc())
            .offset(offset)
            .limit(limit)
        )
        return list(session.scalars(statement)), total

    @staticmethod
    def get_for_owner(session: Session, *, task_id: int, owner_id: int) -> Task | None:
        statement = (
            select(Task)
            .options(selectinload(Task.detail), selectinload(Task.tags))
            .where(Task.id == task_id, Task.owner_id == owner_id)
        )
        return session.scalar(statement)

    @staticmethod
    def _resolve_tags(session: Session, names: list[str]) -> list[Tag]:
        resolved: list[Tag] = []
        for original in names:
            name = original.strip().casefold()
            slug = _slugify(name)
            statement = (
                insert(Tag)
                .values(name=name, slug=slug)
                .on_conflict_do_nothing(index_elements=[Tag.name])
            )
            session.execute(statement)
            tag = session.scalar(select(Tag).where(Tag.name == name))
            if tag is not None:
                resolved.append(tag)
        return resolved

    @classmethod
    def create(cls, session: Session, *, owner_id: int, data: dict) -> Task:
        tag_names = data.pop("tags", [])
        detail = TaskDetail(
            description=data.pop("description", None),
            due_at=data.pop("due_at", None),
        )
        task = Task(owner_id=owner_id, **data, detail=detail)
        task.tags = cls._resolve_tags(session, tag_names)
        session.add(task)
        session.commit()
        return cls.get_for_owner(session, task_id=task.id, owner_id=owner_id)

    @classmethod
    def update(cls, session: Session, task: Task, changes: dict) -> Task:
        tag_names = changes.pop("tags", None)
        detail = task.detail
        for field in ("description", "due_at"):
            if field in changes:
                setattr(detail, field, changes.pop(field))
        for field, value in changes.items():
            setattr(task, field, value)
        if tag_names is not None:
            task.tags = cls._resolve_tags(session, tag_names)
        session.commit()
        return cls.get_for_owner(session, task_id=task.id, owner_id=task.owner_id)

    @staticmethod
    def delete(session: Session, task: Task) -> None:
        session.delete(task)
        session.commit()

    @staticmethod
    def list_tags(session: Session, *, owner_id: int) -> list[Tag]:
        statement = (
            select(Tag)
            .where(Tag.tasks.any(Task.owner_id == owner_id))
            .order_by(Tag.name)
        )
        return list(session.scalars(statement))
