from __future__ import annotations
import secrets
from typing import Optional
from sqlmodel import Session, select
from .models import Category, Question, SessionRoom, ResponseItem

def list_categories(db: Session):
    return db.exec(select(Category).order_by(Category.label)).all()

def list_sessions(db: Session):
    return db.exec(select(SessionRoom).order_by(SessionRoom.created_at.desc())).all()

def _new_code():
    # short human-friendly code
    alphabet = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
    return "".join(secrets.choice(alphabet) for _ in range(6))

def create_session(db: Session, name: str, category_keys: list[str]) -> SessionRoom:
    code = _new_code()
    while db.exec(select(SessionRoom).where(SessionRoom.code == code)).first():
        code = _new_code()
    s = SessionRoom(code=code, name=name.strip(), category_keys=",".join(category_keys))
    db.add(s)
    db.commit()
    db.refresh(s)
    return s

def get_session_by_code(db: Session, code: str) -> Optional[SessionRoom]:
    return db.exec(select(SessionRoom).where(SessionRoom.code == code)).first()

def _questions_for_session(db: Session, session_id: int):
    s = db.get(SessionRoom, session_id)
    keys = [k for k in (s.category_keys or "").split(",") if k]
    cats = db.exec(select(Category).where(Category.key.in_(keys))).all()
    cat_ids = [c.id for c in cats]
    return db.exec(select(Question).where(Question.category_id.in_(cat_ids))).all()

def pick_random_question(db: Session, session_id: int) -> Question:
    qs = _questions_for_session(db, session_id)
    if not qs:
        raise ValueError("Aucune question disponible pour cette session.")
    q = secrets.choice(qs)
    s = db.get(SessionRoom, session_id)
    s.current_question_id = q.id
    db.add(s)
    db.commit()
    return q

def get_current_question(db: Session, session_id: int) -> Optional[Question]:
    s = db.get(SessionRoom, session_id)
    if not s or not s.current_question_id:
        return None
    return db.get(Question, s.current_question_id)

def create_response(db: Session, session_id: int, question_id: int, answer: str):
    r = ResponseItem(session_id=session_id, question_id=question_id, answer=answer)
    db.add(r)
    db.commit()
    db.refresh(r)
    return r

def list_recent_responses(db: Session, session_id: int, limit: int = 20):
    return db.exec(
        select(ResponseItem)
        .where(ResponseItem.session_id == session_id)
        .order_by(ResponseItem.created_at.desc())
        .limit(limit)
    ).all()

def get_insights(db: Session, session_id: int):
    # Simple: count answers per question + total
    rows = db.exec(
        select(ResponseItem.question_id).where(ResponseItem.session_id == session_id)
    ).all()
    total = len(rows)
    counts = {}
    for (qid,) in rows:
        counts[qid] = counts.get(qid, 0) + 1
    questions = db.exec(select(Question)).all()
    qmap = {q.id: q.text for q in questions}
    ranked = sorted(counts.items(), key=lambda x: x[1], reverse=True)
    top = [{"question": qmap.get(qid, f"Question #{qid}"), "count": c} for qid, c in ranked[:10]]
    return {"total_answers": total, "top_questions": top}

def export_responses_csv(db: Session, session_id: int) -> str:
    responses = db.exec(
        select(ResponseItem).where(ResponseItem.session_id == session_id).order_by(ResponseItem.created_at.asc())
    ).all()
    questions = db.exec(select(Question)).all()
    qmap = {q.id: q.text for q in questions}
    def esc(s: str) -> str:
        s = s.replace('"', '""')
        return f'"{s}"'
    lines = ["created_at,question,answer"]
    for r in responses:
        lines.append(",".join([
            esc(r.created_at.isoformat()),
            esc(qmap.get(r.question_id, "")),
            esc(r.answer),
        ]))
    return "\n".join(lines) + "\n"
