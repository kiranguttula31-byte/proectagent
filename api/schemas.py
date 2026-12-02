from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class PostCreate(BaseModel):
    topic: str = Field(min_length=1, max_length=300)
    tone: str = Field(default="professional", max_length=50)
    scheduled_for: datetime | None = None


class PostRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    topic: str
    tone: str
    content: str
    status: str
    scheduled_for: datetime | None
    created_at: datetime


class ResumeRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    filename: str
    skills: list[str]
    education: list[str]
    experience: list[str]
    projects: list[str]
    certifications: list[str]
    created_at: datetime


class JobCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    company: str = Field(min_length=1, max_length=200)
    location: str = Field(default="Not specified", max_length=200)
    description: str = Field(min_length=1, max_length=50_000)
    requirements: list[str] = Field(default_factory=list, max_length=100)


class JobRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    company: str
    location: str
    description: str
    requirements: list[str]
    source: str
    created_at: datetime


class ApplicationRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    resume_id: int
    job_id: int
    compatibility_score: float
    missing_skills: list[str]
    cover_letter: str
    tailored_resume: str
    status: str
    created_at: datetime
    approved_at: datetime | None
