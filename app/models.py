from __future__ import annotations
from typing import Optional
from datetime import datetime
from sqlmodel import SQLModel, Field

class Category(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    key: str = Field(index=True, unique=True)
    label: str

class Question(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    category_id: int = Field(foreign_key="category.id", index=True)
    text: str

class SessionRoom(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    code: str = Field(index=True, unique=True)
    name: str
    category_keys: str  # comma-separated keys
    current_question_id: Optional[int] = Field(default=None, foreign_key="question.id")
    created_at: datetime = Field(default_factory=datetime.utcnow)

class ResponseItem(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    session_id: int = Field(foreign_key="sessionroom.id", index=True)
    question_id: int = Field(foreign_key="question.id", index=True)
    answer: str
    created_at: datetime = Field(default_factory=datetime.utcnow, index=True)
