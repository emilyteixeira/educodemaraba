import os
os.environ["DATABASE_URL"] = "sqlite:///./test_educode.db"
os.environ["ANTHROPIC_API_KEY"] = ""

import pathlib
import pytest
from fastapi.testclient import TestClient

from app import adaptive
from app.adaptive import AttemptView as A


# ---------- motor de regras ----------
def test_promote_after_3_correct_without_hint():
    assert adaptive.next_level([A(1, True, 0)] * 3, 1) == 2


def test_no_promote_if_hint_used():
    assert adaptive.next_level([A(1, True, 0), A(1, True, 1), A(1, True, 0)], 1) == 1


def test_demote_after_2_wrong():
    assert adaptive.next_level([A(2, False, 0)] * 2, 2) == 1


def test_never_below_1_or_above_3():
    assert adaptive.next_level([A(1, False, 0)] * 2, 1) == 1
    assert adaptive.next_level([A(3, True, 0)] * 3, 3) == 3


def test_streak_resets_on_level_change():
    h = [A(1, True, 0)] * 3 + [A(2, True, 0)] * 2
    assert adaptive.next_level(h, 2) == 2


def test_xp():
    assert adaptive.xp_for(True, 2, 0) == 20
    assert adaptive.xp_for(True, 1, 3) == 2
    assert adaptive.xp_for(False, 3, 0) == 0


def test_alerts():
    assert "2 erros seguidos" in adaptive.alerts([A(1, False, 0), A(1, False, 0)])
    assert adaptive.alerts([A(1, True, 3)])[0].startswith("Usou todas")
    assert any("Acerto" in x for x in adaptive.alerts([A(1, False, 0), A(1, False, 0), A(1, True, 0)] * 2))


# ---------- fluxo API ----------
@pytest.fixture(scope="module")
def client():
    p = pathlib.Path("test_educode.db")
    p.unlink(missing_ok=True)
    from app.main import app
    with TestClient(app) as c:
        yield c
    p.unlink(missing_ok=True)


def test_full_flow(client):
    r = client.post("/api/auth/login", json={"email": "professora@educode.local", "password": "educode123"})
    T = {"Authorization": f"Bearer {r.json()['token']}"}
    room = client.post("/api/classrooms", json={"name": "6º A", "trios": 2}, headers=T).json()
    assert len(room["pin"]) == 6

    s = client.post("/api/join", json={"pin": room["pin"], "nickname": "Ana"}).json()
    S = {"Authorization": f"Bearer {s['token']}"}
    assert client.post("/api/planner", json={"tema": "x"}, headers=S).status_code == 403  # aluno não acessa IA

    for _ in range(3):
        q = client.get("/api/student/next", headers=S).json()["question"]
        from app.db import SessionLocal
        from app.models import Question
        with SessionLocal() as db:
            ans = db.get(Question, q["id"]).answer
        res = client.post("/api/student/answer", json={"question_id": q["id"], "chosen": ans}, headers=S).json()
    assert res["level"] == 2 and res["level_change"] == 1

    rank = client.get(f"/api/classrooms/{room['id']}/ranking", headers=T).json()
    assert rank[0]["xp"] == 30
    dash = client.get(f"/api/classrooms/{room['id']}/dashboard", headers=T).json()
    assert dash["students"][0]["accuracy"] == 1.0


def test_planner_fallback(client):
    r = client.post("/api/auth/login", json={"email": "professora@educode.local", "password": "educode123"})
    T = {"Authorization": f"Bearer {r.json()['token']}"}
    p = client.post("/api/planner", json={"tema": "Algoritmos", "recursos": {"lab_ubuntu": False, "celulares": False}}, headers=T).json()
    assert p["source"] == "regras" and p["plan"]["metodologia"] == "Computação desplugada"
