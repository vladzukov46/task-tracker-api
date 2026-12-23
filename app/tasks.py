"""CRUD задач. Запросы всегда ограничены владельцем."""
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Path, Response
from sqlalchemy import select
from sqlalchemy.orm import Session

from .database import get_db
from .models import Task, User
from .schemas import TaskCreate, TaskResponse, TaskUpdate
from .security import get_current_user

router = APIRouter(prefix="/tasks", tags=["tasks"])
TaskId = Annotated[int, Path(ge=1, le=2_147_483_647)]


def find_owned_task(task_id: int, owner_id: int, db: Session) -> Task:
    task = db.scalar(
        select(Task).where(Task.id == task_id, Task.owner_id == owner_id)
    )
    if task is None:
        raise HTTPException(status_code=404, detail="Задача не найдена")
    return task


@router.post("", response_model=TaskResponse, status_code=201)
def create_task(
    data: TaskCreate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    task = Task(**data.model_dump(), owner_id=user.id)
    db.add(task)
    db.commit()
    db.refresh(task)
    return task


@router.get("", response_model=list[TaskResponse])
def list_tasks(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return db.scalars(
        select(Task).where(Task.owner_id == user.id).order_by(Task.id)
    ).all()


@router.get("/{task_id}", response_model=TaskResponse)
def read_task(
    task_id: TaskId,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return find_owned_task(task_id, user.id, db)


@router.patch("/{task_id}", response_model=TaskResponse)
def update_task(
    task_id: TaskId,
    data: TaskUpdate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    task = find_owned_task(task_id, user.id, db)
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(task, field, value)
    db.commit()
    db.refresh(task)
    return task


@router.delete("/{task_id}", status_code=204)
def delete_task(
    task_id: TaskId,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    task = find_owned_task(task_id, user.id, db)
    db.delete(task)
    db.commit()
    return Response(status_code=204)
