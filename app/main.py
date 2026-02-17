from fastapi import FastAPI, Request, Form, Depends, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse, Response
from fastapi.staticfiles import StaticFiles
from sqlmodel import Session as DBSession

from .db import init_db, get_session
from .seed import ensure_seeded
from . import crud, schemas

from fastapi.templating import Jinja2Templates

app = FastAPI(title="Coach-Agile MVP")
templates = Jinja2Templates(directory="app/templates")

app.mount("/static", StaticFiles(directory="app/static"), name="static")

@app.on_event("startup")
def on_startup():
    init_db()
    ensure_seeded()

@app.get("/", response_class=HTMLResponse)
def home(request: Request, db: DBSession = Depends(get_session)):
    sessions = crud.list_sessions(db)
    categories = crud.list_categories(db)
    return templates.TemplateResponse("home.html", {
        "request": request,
        "sessions": sessions,
        "categories": categories,
    })

@app.post("/sessions/create")
def create_session(
    name: str = Form(...),
    category_keys: list[str] = Form(...),
    db: DBSession = Depends(get_session)
):
    s = crud.create_session(db, name=name, category_keys=category_keys)
    return RedirectResponse(url=f"/s/{s.code}", status_code=303)

@app.get("/s/{code}", response_class=HTMLResponse)
def session_live(request: Request, code: str, db: DBSession = Depends(get_session)):
    s = crud.get_session_by_code(db, code)
    if not s:
        raise HTTPException(404, "Session introuvable")
    q = crud.get_current_question(db, s.id)
    recent = crud.list_recent_responses(db, s.id, limit=20)
    return templates.TemplateResponse("session.html", {
        "request": request,
        "session": s,
        "current_question": q,
        "recent": recent,
    })

@app.post("/s/{code}/next", response_class=HTMLResponse)
def next_question(code: str, db: DBSession = Depends(get_session)):
    s = crud.get_session_by_code(db, code)
    if not s:
        raise HTTPException(404, "Session introuvable")
    q = crud.pick_random_question(db, s.id)
    # HTMX partial
    return templates.TemplateResponse("partials/current_question.html", {
        "request": Request(scope={"type":"http"}),
        "session": s,
        "current_question": q,
    })

@app.post("/s/{code}/answer", response_class=HTMLResponse)
def submit_answer(
    request: Request,
    code: str,
    answer: str = Form(...),
    db: DBSession = Depends(get_session)
):
    s = crud.get_session_by_code(db, code)
    if not s:
        raise HTTPException(404, "Session introuvable")
    q = crud.get_current_question(db, s.id)
    if not q:
        raise HTTPException(400, "Aucune question active. Demande au facilitateur d'en tirer une.")
    crud.create_response(db, session_id=s.id, question_id=q.id, answer=answer.strip())
    recent = crud.list_recent_responses(db, s.id, limit=20)
    return templates.TemplateResponse("partials/recent_responses.html", {
        "request": request,
        "recent": recent,
    })

@app.get("/s/{code}/insights", response_class=HTMLResponse)
def insights(request: Request, code: str, db: DBSession = Depends(get_session)):
    s = crud.get_session_by_code(db, code)
    if not s:
        raise HTTPException(404, "Session introuvable")
    stats = crud.get_insights(db, s.id)
    return templates.TemplateResponse("insights.html", {
        "request": request,
        "session": s,
        "stats": stats,
    })

@app.get("/s/{code}/export.csv")
def export_csv(code: str, db: DBSession = Depends(get_session)):
    s = crud.get_session_by_code(db, code)
    if not s:
        raise HTTPException(404, "Session introuvable")
    csv_data = crud.export_responses_csv(db, s.id)
    return Response(content=csv_data, media_type="text/csv", headers={
        "Content-Disposition": f'attachment; filename="session-{code}.csv"'
    })
