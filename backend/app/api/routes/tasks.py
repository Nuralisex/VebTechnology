from typing import Annotated, Literal

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy.orm import Session

from app.api.deps import db_session, get_current_user
from app.models.user import User
from app.repositories.tasks import TaskRepository
from app.schemas.task import TagRead, TaskCreate, TaskPage, TaskRead, TaskUpdate

router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.get("", response_model=TaskPage)
def list_tasks(
    session: Session = Depends(db_session),
    current_user: User = Depends(get_current_user),
    offset: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
    status_filter: Annotated[Literal["todo", "in_progress", "done"] | None, Query(alias="status")] = None,
    priority: Literal["low", "normal", "high"] | None = None,
    search: Annotated[str | None, Query(max_length=100)] = None,
) -> TaskPage:
    items, total = TaskRepository.list_for_owner(
        session,
        owner_id=current_user.id,
        offset=offset,
        limit=limit,
        status=status_filter,
        priority=priority,
        search=search.strip() if search else None,
    )
    return TaskPage(items=items, total=total, limit=limit, offset=offset)


@router.post("", response_model=TaskRead, status_code=status.HTTP_201_CREATED)
def create_task(
    payload: TaskCreate,
    session: Session = Depends(db_session),
    current_user: User = Depends(get_current_user),
) -> TaskRead:
    task = TaskRepository.create(
        session, owner_id=current_user.id, data=payload.model_dump()
    )
    return TaskRead.model_validate(task)


@router.get("/meta/tags", response_model=list[TagRead])
def list_tags(
    session: Session = Depends(db_session),
    current_user: User = Depends(get_current_user),
) -> list[TagRead]:
    return [
        TagRead.model_validate(tag)
        for tag in TaskRepository.list_tags(session, owner_id=current_user.id)
    ]

@router.get("/{task_id}", response_model=TaskRead)
def read_task(
    task_id: int,
    session: Session = Depends(db_session),
    current_user: User = Depends(get_current_user),
) -> TaskRead:
    task = TaskRepository.get_for_owner(session, task_id=task_id, owner_id=current_user.id)
    if task is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Задача не найдена")
    return TaskRead.model_validate(task)


@router.patch("/{task_id}", response_model=TaskRead)
def update_task(
    task_id: int,
    payload: TaskUpdate,
    session: Session = Depends(db_session),
    current_user: User = Depends(get_current_user),
) -> TaskRead:
    task = TaskRepository.get_for_owner(session, task_id=task_id, owner_id=current_user.id)
    if task is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Задача не найдена")
    updated = TaskRepository.update(
        session, task, payload.model_dump(exclude_unset=True)
    )
    return TaskRead.model_validate(updated)


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(
    task_id: int,
    session: Session = Depends(db_session),
    current_user: User = Depends(get_current_user),
) -> Response:
    task = TaskRepository.get_for_owner(session, task_id=task_id, owner_id=current_user.id)
    if task is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Задача не найдена")
    TaskRepository.delete(session, task)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
