from sqlalchemy import Column, UUID, String, Boolean, DateTime
from sqlalchemy.sql import func
from src.utils.db_utils import Base


class Todo(Base):
    __tablename__ = "todos"

    id = Column(UUID, primary_key=True, index=True)
    title = Column(String, nullable=False)
    completed = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True),
                        server_default=func.now(), onupdate=func.now())

    def __repr__(self):
        return f"<Todo(id={self.id}, title='{self.title}', completed={self.completed})>"
