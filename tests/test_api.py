from collections.abc import Generator

import pymupdf
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from database.db import Base, get_db
from main import create_app


@pytest.fixture
def client() -> Generator[TestClient, None, None]:
    test_engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    testing_session_local = sessionmaker(
        bind=test_engine, autoflush=False, expire_on_commit=False
    )
    Base.metadata.create_all(bind=test_engine)

    def override_get_db() -> Generator[Session, None, None]:
        db = testing_session_local()
        try:
            yield db
        finally:
            db.close()

    app = create_app(auto_create_schema=False)
    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=test_engine)
    test_engine.dispose()


def test_post_draft_requires_review_and_can_be_approved(client: TestClient) -> None:
    created = client.post("/api/posts", json={"topic": "SQL indexing"})
    assert created.status_code == 201
    assert created.json()["status"] == "draft"

    approved = client.post(f"/api/posts/{created.json()['id']}/approve")
    assert approved.status_code == 200
    assert approved.json()["status"] == "approved"


def test_application_is_prepared_and_approved_without_submitting(client: TestClient) -> None:
    document = pymupdf.open()
    page = document.new_page()
    page.insert_text((72, 72), "SKILLS\nPython\nFastAPI\n\nPROJECTS\nService API")
    pdf_bytes = document.tobytes()
    document.close()
    uploaded = client.post(
        "/api/resumes",
        files={"file": ("resume.pdf", pdf_bytes, "application/pdf")},
    )
    assert uploaded.status_code == 201
    resume_id = uploaded.json()["id"]

    job = client.post("/api/jobs", json={
        "title": "Backend Engineer",
        "company": "Example Co",
        "description": "Build APIs",
        "requirements": ["Python", "FastAPI", "PostgreSQL"],
    })
    assert job.status_code == 201

    prepared = client.post(f"/api/jobs/{job.json()['id']}/applications/{resume_id}")
    assert prepared.status_code == 201
    assert prepared.json()["status"] == "pending_review"
    assert prepared.json()["compatibility_score"] == 66.7
    assert prepared.json()["missing_skills"] == ["PostgreSQL"]
    assert "Python, FastAPI" in prepared.json()["cover_letter"]
    assert "PostgreSQL" not in prepared.json()["cover_letter"]
    assert "Source resume text (unchanged)" in prepared.json()["tailored_resume"]

    approved = client.post(f"/api/applications/{prepared.json()['id']}/approve")
    assert approved.status_code == 200
    assert approved.json()["status"] == "approved"
