import os
import random
from contextlib import asynccontextmanager
from datetime import datetime, timedelta, timezone

from fastapi import FastAPI, Depends, HTTPException, Header
from fastapi.middleware.cors import CORSMiddleware
from jose import jwt, JWTError
from passlib.hash import bcrypt
from pydantic import BaseModel, Field
from sqlalchemy import func
from sqlalchemy.orm import Session

from .db import Base, engine, get_db, SessionLocal
from .models import Teacher, Classroom, Trio, Student, Mission, Question, Attempt, LessonPlan
from . import adaptive, planner
from .seed import seed

SECRET = os.getenv("JWT_SECRET", "troque-este-segredo-em-producao")
TEACHER_TTL_H, STUDENT_TTL_H = 8, 4
TRIO_SIZE = 3

@asynccontextmanager
async def lifespan(_app):
    Base.metadata.create_all(engine)
    with SessionLocal() as db:
        seed(db)
    yield


app = FastAPI(title="EduCode Marabá PoC", version="0.1.0", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=os.getenv("CORS_ORIGINS", "http://localhost:5173").split(","),
                   allow_methods=["*"], allow_headers=["*"])


# ---------- auth ----------
def make_token(sub: int, role: str, hours: int) -> str:
    exp = datetime.now(timezone.utc) + timedelta(hours=hours)
    return jwt.encode({"sub": str(sub), "role": role, "exp": exp}, SECRET, algorithm="HS256")


def claims(authorization: str = Header(default="")) -> dict:
    try:
        return jwt.decode(authorization.removeprefix("Bearer "), SECRET, algorithms=["HS256"])
    except JWTError:
        raise HTTPException(401, "Token inválido")


def teacher(c=Depends(claims), db: Session = Depends(get_db)) -> Teacher:
    if c["role"] != "teacher":
        raise HTTPException(403, "Apenas professor")
    return db.get(Teacher, int(c["sub"]))


def student(c=Depends(claims), db: Session = Depends(get_db)) -> Student:
    if c["role"] != "student":
        raise HTTPException(403, "Apenas aluno")
    s = db.get(Student, int(c["sub"]))
    if not s or not s.classroom.active:
        raise HTTPException(403, "Turma encerrada")
    return s


class LoginIn(BaseModel):
    email: str
    password: str


@app.post("/api/auth/login")
def login(body: LoginIn, db: Session = Depends(get_db)):
    t = db.query(Teacher).filter_by(email=body.email.lower()).first()
    if not t or not bcrypt.verify(body.password, t.password_hash):
        raise HTTPException(401, "E-mail ou senha incorretos")
    return {"token": make_token(t.id, "teacher", TEACHER_TTL_H), "name": t.name}


# ---------- turmas ----------
class ClassroomIn(BaseModel):
    name: str
    grade: str = "6º ano"
    trios: int = Field(10, ge=1, le=15)


def new_pin(db) -> str:
    while True:
        pin = f"{random.randint(0, 999999):06d}"
        if not db.query(Classroom).filter_by(pin=pin).first():
            return pin


@app.post("/api/classrooms")
def create_classroom(body: ClassroomIn, t: Teacher = Depends(teacher), db: Session = Depends(get_db)):
    c = Classroom(teacher_id=t.id, name=body.name, grade=body.grade, pin=new_pin(db))
    db.add(c)
    db.flush()
    for i in range(1, body.trios + 1):
        db.add(Trio(classroom_id=c.id, name=f"Trio {i}"))
    db.commit()
    return {"id": c.id, "name": c.name, "grade": c.grade, "pin": c.pin}


@app.get("/api/classrooms")
def list_classrooms(t: Teacher = Depends(teacher), db: Session = Depends(get_db)):
    return [{"id": c.id, "name": c.name, "grade": c.grade, "pin": c.pin, "active": c.active,
             "students": len(c.students)} for c in db.query(Classroom).filter_by(teacher_id=t.id)]


# ---------- ingresso do aluno (PIN, sem e-mail/senha) ----------
class JoinIn(BaseModel):
    pin: str = Field(min_length=6, max_length=6)
    nickname: str = Field(min_length=2, max_length=20)
    avatar: str = "🧑‍🚀"


@app.post("/api/join")
def join(body: JoinIn, db: Session = Depends(get_db)):
    c = db.query(Classroom).filter_by(pin=body.pin, active=True).first()
    if not c:
        raise HTTPException(404, "PIN não encontrado")
    trio = min(c.trios, key=lambda tr: len(tr.students))
    if len(trio.students) >= TRIO_SIZE:
        trio = Trio(classroom_id=c.id, name=f"Trio {len(c.trios) + 1}")
        db.add(trio)
        db.flush()
    s = Student(classroom_id=c.id, trio_id=trio.id, nickname=body.nickname.strip(), avatar=body.avatar)
    db.add(s)
    db.commit()
    return {"token": make_token(s.id, "student", STUDENT_TTL_H), "student_id": s.id}


@app.get("/api/student/me")
def me(s: Student = Depends(student)):
    return {"id": s.id, "nickname": s.nickname, "avatar": s.avatar, "level": s.level, "xp": s.xp,
            "trio": s.trio.name if s.trio else None, "classroom_id": s.classroom_id}


# ---------- missões ----------
def history(db, sid) -> list[adaptive.AttemptView]:
    rows = db.query(Attempt).filter_by(student_id=sid).order_by(Attempt.id).all()
    return [adaptive.AttemptView(a.level, a.correct, a.hints_used) for a in rows]


@app.get("/api/student/next")
def next_question(s: Student = Depends(student), db: Session = Depends(get_db)):
    solved = {qid for (qid,) in db.query(Attempt.question_id).filter_by(student_id=s.id, correct=True)}
    missions = db.query(Mission).filter_by(era=1).order_by(Mission.order).all()
    for m in missions:
        for q in sorted(m.questions, key=lambda q: q.id):
            if q.level == s.level and q.id not in solved:
                return {"done": False, "mission": {"title": m.title, "concept": m.concept, "story": m.story, "order": m.order},
                        "question": {"id": q.id, "prompt": q.prompt, "options": q.options, "level": q.level}}
    return {"done": True}


class HintIn(BaseModel):
    question_id: int
    n: int = Field(ge=1, le=3)


@app.post("/api/student/hint")
def hint(body: HintIn, s: Student = Depends(student), db: Session = Depends(get_db)):
    q = db.get(Question, body.question_id)
    if not q:
        raise HTTPException(404)
    return {"n": body.n, "hint": q.hints[body.n - 1], "xp_cost": adaptive.HINT_PENALTY}


class AnswerIn(BaseModel):
    question_id: int
    chosen: int
    hints_used: int = Field(0, ge=0, le=3)


@app.post("/api/student/answer")
def answer(body: AnswerIn, s: Student = Depends(student), db: Session = Depends(get_db)):
    q = db.get(Question, body.question_id)
    if not q:
        raise HTTPException(404)
    correct = body.chosen == q.answer
    db.add(Attempt(student_id=s.id, question_id=q.id, level=s.level, chosen=body.chosen,
                   correct=correct, hints_used=body.hints_used))
    gained = adaptive.xp_for(correct, s.level, body.hints_used)
    s.xp += gained
    db.flush()
    h = history(db, s.id)
    old = s.level
    s.level = adaptive.next_level(h, s.level)
    db.commit()
    feedback = "Muito bem!" if correct else q.error_tips.get(str(body.chosen), "Quase! Releia a pergunta e tente usar uma dica.")
    return {"correct": correct, "xp_gained": gained, "xp": s.xp, "feedback": feedback,
            "level": s.level, "level_change": s.level - old}


# ---------- ranking e painel ----------
@app.get("/api/classrooms/{cid}/ranking")
def ranking(cid: int, c=Depends(claims), db: Session = Depends(get_db)):
    rows = (db.query(Trio.name, func.coalesce(func.sum(Student.xp), 0), func.count(Student.id))
            .outerjoin(Student, Student.trio_id == Trio.id).filter(Trio.classroom_id == cid)
            .group_by(Trio.id).all())
    return sorted([{"trio": n, "xp": int(x), "members": m} for n, x, m in rows if m > 0],
                  key=lambda r: -r["xp"])


@app.get("/api/classrooms/{cid}/dashboard")
def dashboard(cid: int, t: Teacher = Depends(teacher), db: Session = Depends(get_db)):
    c = db.get(Classroom, cid)
    if not c or c.teacher_id != t.id:
        raise HTTPException(404)
    out = []
    for s in c.students:
        h = history(db, s.id)
        n = len(h)
        out.append({"id": s.id, "nickname": s.nickname, "avatar": s.avatar, "trio": s.trio.name if s.trio else "-",
                    "level": s.level, "xp": s.xp, "attempts": n,
                    "accuracy": round(sum(a.correct for a in h) / n, 2) if n else None,
                    "hints_avg": round(sum(a.hints_used for a in h) / n, 1) if n else None,
                    "alerts": adaptive.alerts(h), "consent": s.consent})
    return {"classroom": {"id": c.id, "name": c.name, "pin": c.pin}, "students": out}


class ConsentIn(BaseModel):
    consent: bool


@app.patch("/api/students/{sid}/consent")
def set_consent(sid: int, body: ConsentIn, t: Teacher = Depends(teacher), db: Session = Depends(get_db)):
    s = db.get(Student, sid)
    if not s or s.classroom.teacher_id != t.id:
        raise HTTPException(404)
    s.consent = body.consent
    db.commit()
    return {"id": s.id, "consent": s.consent}


# ---------- planejador (IA só para professor) ----------
class PlanIn(BaseModel):
    serie: str = "6º ano"
    tema: str
    duracao_min: int = Field(120, ge=30, le=240)
    num_alunos: int = Field(30, ge=1, le=60)
    niveis_heterogeneos: bool = True
    recursos: dict = Field(default_factory=lambda: {"lab_ubuntu": True, "celulares": True, "internet": False, "projetor": False})


@app.post("/api/planner")
def plan(body: PlanIn, t: Teacher = Depends(teacher), db: Session = Depends(get_db)):
    inp = body.model_dump()
    out, source = planner.suggest(inp)
    lp = LessonPlan(teacher_id=t.id, input=inp, output=out, source=source)
    db.add(lp)
    db.commit()
    return {"id": lp.id, "source": source, "plan": out}


@app.get("/api/planner")
def list_plans(t: Teacher = Depends(teacher), db: Session = Depends(get_db)):
    return [{"id": p.id, "tema": p.input.get("tema"), "source": p.source, "plan": p.output}
            for p in db.query(LessonPlan).filter_by(teacher_id=t.id).order_by(LessonPlan.id.desc()).limit(20)]


@app.get("/api/health")
def health():
    return {"ok": True}
