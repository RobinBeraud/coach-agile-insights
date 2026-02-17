import json, os
from sqlmodel import select, Session
from .db import engine
from .models import Category, Question

SEED_PATH = os.path.join(os.path.dirname(__file__), "data", "questions.seed.json")

def ensure_seeded():
    with Session(engine) as db:
        existing = db.exec(select(Category)).first()
        if existing:
            return
        with open(SEED_PATH, "r", encoding="utf-8") as f:
            seed = json.load(f)
        for cat in seed["categories"]:
            c = Category(key=cat["key"], label=cat["label"])
            db.add(c)
            db.commit()
            db.refresh(c)
            for q in cat["questions"]:
                db.add(Question(category_id=c.id, text=q))
            db.commit()
