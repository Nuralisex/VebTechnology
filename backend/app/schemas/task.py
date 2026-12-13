from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

TaskStatus = Literal["todo", "in_progress", "done"]
TaskPriority = Literal["low", "normal", "high"]


class TaskCreate(BaseModel):
    title: str = Field(min_length=2, max_length=160)
    description: str | None = Field(default=None, max_length=4000)
    due_at: datetime | None = None
    status: TaskStatus = "todo"
    priority: TaskPriority = "normal"
    tags: list[str] = Field(default_factory=list, max_length=10)

    @field_validator("title")
    @classmethod
    def clean_title(cls, value: str) -> str:
        cleaned = value.strip()
        if len(cleaned) < 2:
            raise ValueError("Название должно содержать не менее двух символов")
        return cleaned

    @field_validator("tags")
    @classmethod
    def clean_tags(cls, values: list[str]) -> list[str]:
        result: list[str] = []
        seen: set[str] = set()
        for value in values:
            cleaned = value.strip()
            if not cleaned or len(cleaned) > 32:
                raise ValueError("Название метки должно содержать от 1 до 32 символов")
            key = cleaned.casefold()
            if key not in seen:
                result.append(cleaned)
                seen.add(key)
        return result

    @field_validator("due_at")
    @classmethod
    def require_timezone(cls, value: datetime | None) -> datetime | None:
        if value is not None and value.tzinfo is None:
            raise ValueError("Дата и время должны содержать часовой пояс")
        return value


class TaskUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=2, max_length=160)
    description: str | None = Field(default=None, max_length=4000)
    due_at: datetime | None = None
    status: TaskStatus | None = None
    priority: TaskPriority | None = None
    tags: list[str] | None = Field(default=None, max_length=10)

    @model_validator(mode="after")
    def require_update(self) -> "TaskUpdate":
        if not self.model_fields_set:
            raise ValueError("Передайте хотя бы одно поле для изменения")
        for field in ("title", "status", "priority", "tags"):
            if field in self.model_fields_set and getattr(self, field) is None:
                raise ValueError(f"Поле {field} не может быть пустым")
        return self

    @field_validator("title")
    @classmethod
    def clean_title(cls, value: str | None) -> str | None:
        if value is None:
            return value
        cleaned = value.strip()
        if len(cleaned) < 2:
            raise ValueError("Название должно содержать не менее двух символов")
        return cleaned

    @field_validator("tags")
    @classmethod
    def clean_tags(cls, values: list[str] | None) -> list[str] | None:
        if values is None:
            return None
        return TaskCreate.clean_tags(values)

    @field_validator("due_at")
    @classmethod
    def require_timezone(cls, value: datetime | None) -> datetime | None:
        if value is not None and value.tzinfo is None:
            raise ValueError("Дата и время должны содержать часовой пояс")
        return value


class TagRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    slug: str


class TaskRead(BaseModel):
    id: int
    title: str
    description: str | None
    due_at: datetime | None
    status: str
    priority: str
    created_at: datetime
    updated_at: datetime
    tags: list[TagRead]

    @model_validator(mode="before")
    @classmethod
    def flatten_detail(cls, value):
        if isinstance(value, dict):
            return value
        detail = getattr(value, "detail", None)
        return {
            "id": value.id,
            "title": value.title,
            "description": detail.description if detail else None,
            "due_at": detail.due_at if detail else None,
            "status": value.status,
            "priority": value.priority,
            "created_at": value.created_at,
            "updated_at": value.updated_at,
            "tags": value.tags,
        }


class TaskPage(BaseModel):
    items: list[TaskRead]
    total: int
    limit: int
    offset: int
