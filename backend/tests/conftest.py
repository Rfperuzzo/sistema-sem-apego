"""Testes rodam com SQLite em memória — sem precisar de PostgreSQL."""

import os

os.environ.setdefault("DATABASE_URL", "sqlite://")
os.environ.setdefault("JWT_SECRET", "segredo-de-teste-com-mais-de-32-caracteres")

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app
from app.models import User
from app.security import hash_password

engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSession = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


def override_get_db():
    with TestingSession() as session:
        yield session


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture()
def client():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    with TestingSession() as db:
        db.add(
            User(
                username="produtor",
                password_hash=hash_password("senha-do-produtor"),
                full_name="Produtor",
                phone="",
                status="approved",
                role="producer",
            )
        )
        db.commit()
    with TestClient(app) as test_client:
        yield test_client


def login(client: TestClient, username: str, password: str) -> str:
    response = client.post("/api/auth/login", json={"username": username, "password": password})
    assert response.status_code == 200, response.text
    return response.json()["access_token"]


def auth(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture()
def producer_token(client):
    return login(client, "produtor", "senha-do-produtor")


def register_and_approve(client, producer_token, username="musico1", role="musician"):
    response = client.post(
        "/api/auth/register",
        json={
            "username": username,
            "password": "senha-do-integrante",
            "full_name": "Integrante Um",
            "phone": "11999990000",
            "instrument": "Pandeiro",
        },
    )
    assert response.status_code == 201, response.text
    pending = client.get("/api/admin/pending", headers=auth(producer_token)).json()
    user_id = next(u["id"] for u in pending if u["username"] == username)
    response = client.patch(
        f"/api/admin/users/{user_id}/approve",
        json={"role": role},
        headers=auth(producer_token),
    )
    assert response.status_code == 200, response.text
    return login(client, username, "senha-do-integrante")
