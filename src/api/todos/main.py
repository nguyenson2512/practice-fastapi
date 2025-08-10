from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import update, delete
from typing import List
import uuid
from datetime import datetime

from src.models.todo_model import Todo
from src.utils.db_utils import create_database_session
from src.api.todos.schemas import TodoCreate, TodoListResponse, TodoResponse, TodoUpdate, TodoUpdateResponse, TodoDeleteResponse


router = APIRouter(prefix="/todos", tags=["todos"])


@router.post("/", response_model=TodoResponse, status_code=status.HTTP_201_CREATED)
async def create_todo(todo_data: TodoCreate, session: AsyncSession = Depends(create_database_session)):
    # Generate a new UUID for the todo
    todo_id = uuid.uuid4()

    # Create new todo
    new_todo = Todo(
        id=todo_id,
        title=todo_data.title,
        completed=todo_data.completed
    )

    session.add(new_todo)
    await session.commit()
    await session.refresh(new_todo)

    return new_todo


@router.get("/", response_model=List[TodoListResponse])
async def get_todos(session: AsyncSession = Depends(create_database_session)):
    result = await session.execute(select(Todo))
    todos = result.scalars().all()
    return todos


@router.put("/{todo_id}", response_model=TodoUpdateResponse)
async def update_todo(todo_id: str, todo_data: TodoUpdate, session: AsyncSession = Depends(create_database_session)):
    # Convert string to UUID
    try:
        uuid_obj = uuid.UUID(todo_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid UUID format"
        )

    # Find the todo
    result = await session.execute(select(Todo).where(Todo.id == uuid_obj))
    existing_todo = result.scalar_one_or_none()

    if not existing_todo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Todo not found"
        )

    # Update the todo
    update_data = {}
    if todo_data.title is not None:
        update_data["title"] = todo_data.title
    if todo_data.completed is not None:
        update_data["completed"] = todo_data.completed

    # Update the todo in the database
    stmt = update(Todo).where(Todo.id == uuid_obj).values(**update_data)
    await session.execute(stmt)
    await session.commit()

    # Refresh the todo to get the updated data
    await session.refresh(existing_todo)

    return existing_todo


@router.delete("/{todo_id}", response_model=TodoDeleteResponse)
async def delete_todo(todo_id: str, session: AsyncSession = Depends(create_database_session)):
    # Convert string to UUID
    try:
        uuid_obj = uuid.UUID(todo_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid UUID format"
        )

    # Find the todo
    result = await session.execute(select(Todo).where(Todo.id == uuid_obj))
    existing_todo = result.scalar_one_or_none()

    if not existing_todo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Todo not found"
        )

    # Delete the todo
    stmt = delete(Todo).where(Todo.id == uuid_obj)
    await session.execute(stmt)
    await session.commit()

    return TodoDeleteResponse(message="Todo deleted successfully")
