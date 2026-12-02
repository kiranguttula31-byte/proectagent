from datetime import datetime, timezone

import pymupdf
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from agents.cover_letter_agent import create_cover_letter, create_tailored_resume
from agents.job_search_agent import match_manual_job
from agents.post_agent import generate_post
from agents.resume_agent import MAX_RESUME_BYTES, ResumeValidationError, extract_resume
from api.schemas import (
    ApplicationRead,
    JobCreate,
    JobRead,
    PostCreate,
    PostRead,
    ResumeRead,
)
from database.db import get_db
from database.models import ApplicationRecord, ContentDraft, JobPosting, ResumeProfile

router = APIRouter()


@router.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@router.post("/api/posts", response_model=PostRead, status_code=status.HTTP_201_CREATED)
def create_post(payload: PostCreate, db: Session = Depends(get_db)) -> ContentDraft:
    try:
        content = generate_post(payload.topic, payload.tone)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    draft = ContentDraft(
        topic=payload.topic.strip(),
        tone=payload.tone.casefold(),
        content=content,
        status="scheduled" if payload.scheduled_for else "draft",
        scheduled_for=payload.scheduled_for,
    )
    db.add(draft)
    db.commit()
    db.refresh(draft)
    return draft


@router.get("/api/posts", response_model=list[PostRead])
def list_posts(db: Session = Depends(get_db)) -> list[ContentDraft]:
    return list(db.scalars(select(ContentDraft).order_by(ContentDraft.created_at.desc())))


@router.post("/api/posts/{post_id}/approve", response_model=PostRead)
def approve_post(post_id: int, db: Session = Depends(get_db)) -> ContentDraft:
    post = db.get(ContentDraft, post_id)
    if post is None:
        raise HTTPException(status_code=404, detail="Post draft not found.")
    if post.status not in {"draft", "scheduled"}:
        raise HTTPException(status_code=409, detail="Only drafts can be approved.")
    post.status = "approved"
    db.commit()
    db.refresh(post)
    return post


@router.post(
    "/api/resumes",
    response_model=ResumeRead,
    status_code=status.HTTP_201_CREATED,
)
async def upload_resume(
    file: UploadFile = File(...), db: Session = Depends(get_db)
) -> ResumeProfile:
    if file.content_type != "application/pdf":
        raise HTTPException(status_code=415, detail="Upload a PDF resume.")
    contents = await file.read(MAX_RESUME_BYTES + 1)
    if len(contents) > MAX_RESUME_BYTES:
        raise HTTPException(status_code=413, detail="The PDF exceeds the 10 MB limit.")
    try:
        profile_data = extract_resume(contents)
    except ResumeValidationError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except (pymupdf.FileDataError, RuntimeError) as exc:
        raise HTTPException(status_code=422, detail="The PDF could not be read.") from exc

    profile = ResumeProfile(filename=file.filename or "resume.pdf", **profile_data)
    db.add(profile)
    db.commit()
    db.refresh(profile)
    return profile


@router.get("/api/resumes", response_model=list[ResumeRead])
def list_resumes(db: Session = Depends(get_db)) -> list[ResumeProfile]:
    return list(db.scalars(select(ResumeProfile).order_by(ResumeProfile.created_at.desc())))


@router.post("/api/jobs", response_model=JobRead, status_code=status.HTTP_201_CREATED)
def create_job(payload: JobCreate, db: Session = Depends(get_db)) -> JobPosting:
    job = JobPosting(**payload.model_dump(), source="manual")
    db.add(job)
    db.commit()
    db.refresh(job)
    return job


@router.get("/api/jobs", response_model=list[JobRead])
def list_jobs(db: Session = Depends(get_db)) -> list[JobPosting]:
    return list(db.scalars(select(JobPosting).order_by(JobPosting.created_at.desc())))


@router.post(
    "/api/jobs/{job_id}/applications/{resume_id}",
    response_model=ApplicationRead,
    status_code=status.HTTP_201_CREATED,
)
def prepare_application(
    job_id: int, resume_id: int, db: Session = Depends(get_db)
) -> ApplicationRecord:
    job = db.get(JobPosting, job_id)
    resume = db.get(ResumeProfile, resume_id)
    if job is None or resume is None:
        raise HTTPException(status_code=404, detail="Job or resume profile not found.")

    match = match_manual_job(resume.skills, job.title, job.description, job.requirements)
    application = ApplicationRecord(
        job=job,
        resume=resume,
        compatibility_score=match.score,
        missing_skills=match.missing_skills,
        cover_letter=create_cover_letter(job, match),
        tailored_resume=create_tailored_resume(resume, match),
        status="pending_review",
    )
    db.add(application)
    db.commit()
    db.refresh(application)
    return application


@router.get("/api/applications", response_model=list[ApplicationRead])
def list_applications(db: Session = Depends(get_db)) -> list[ApplicationRecord]:
    return list(db.scalars(
        select(ApplicationRecord).order_by(ApplicationRecord.created_at.desc())
    ))


@router.post("/api/applications/{application_id}/approve", response_model=ApplicationRead)
def approve_application(
    application_id: int, db: Session = Depends(get_db)
) -> ApplicationRecord:
    application = db.get(ApplicationRecord, application_id)
    if application is None:
        raise HTTPException(status_code=404, detail="Application draft not found.")
    if application.status != "pending_review":
        raise HTTPException(status_code=409, detail="Only pending drafts can be approved.")
    application.status = "approved"
    application.approved_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(application)
    return application
