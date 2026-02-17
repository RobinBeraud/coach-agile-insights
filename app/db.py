import os
from sqlmodel import SQLModel, create_engine, Session

DB_PATH = os.getenv("COACH_AGILE_DB", "/app/data/coach_agile.db")

engine = create_engine(f"sqlite:///{DB_PATH}", connect_args={"check_same_thread": False})

def init_db():
    from .models import Category, Question, SessionRoom, ResponseItem  # noqa
    SQLModel.metadata.create_all(engine)

def get_session():
    with Session(engine) as session:
        yield session
