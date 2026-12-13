from sqlalchemy import (
    Column,
    ForeignKey,
    Index,
    PrimaryKeyConstraint,
    String,
    Table,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

task_tags = Table(
    "task_tags",
    Base.metadata,
    Column(
        "task_id",
        ForeignKey("tasks.id", ondelete="CASCADE", name="fk_task_tags_task_id_tasks"),
    ),
    Column(
        "tag_id",
        ForeignKey("tags.id", ondelete="CASCADE", name="fk_task_tags_tag_id_tags"),
    ),
    PrimaryKeyConstraint("task_id", "tag_id", name="pk_task_tags"),
    Index("ix_task_tags_tag_task", "tag_id", "task_id"),
)


class Tag(Base):
    __tablename__ = "tags"
    __table_args__ = (UniqueConstraint("name", name="uq_tags_name"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(32), nullable=False)
    slug: Mapped[str] = mapped_column(String(40), unique=True, index=True, nullable=False)

    tasks: Mapped[list["Task"]] = relationship(
        secondary=task_tags, back_populates="tags", passive_deletes=True
    )
