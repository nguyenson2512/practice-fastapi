from pydantic import BaseModel, model_validator, field_serializer
from typing import Optional
from uuid import UUID
from datetime import datetime


class TodoBase(BaseModel):
    title: str
    completed: bool = False


class TodoCreate(TodoBase):
    pass


class TodoUpdate(BaseModel):
    title: Optional[str] = None
    completed: Optional[bool] = None

    @model_validator(mode='after')
    def check_at_least_one_field(cls, values):
        if values.title is None and values.completed is None:
            raise ValueError('At least one field must be provided for update')
        return values


class TodoResponse(TodoBase):
    id: UUID

    class Config:
        from_attributes = True


class TodoListResponse(TodoBase):
    id: UUID
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    @field_serializer('created_at', 'updated_at')
    def serialize_timestamps(self, dt: datetime) -> str:
        if dt is None:
            return None
        return dt.strftime("%Y-%m-%d %H:%M:%S")

    class Config:
        from_attributes = True


class TodoUpdateResponse(TodoBase):
    id: UUID
    updated_at: Optional[datetime] = None

    @field_serializer('updated_at')
    def serialize_updated_at(self, dt: datetime) -> str:
        if dt is None:
            return None
        return dt.strftime("%Y-%m-%d %H:%M:%S")

    class Config:
        from_attributes = True


class TodoDeleteResponse(BaseModel):
    message: str
