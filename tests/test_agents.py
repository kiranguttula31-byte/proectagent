import pytest

from agents.matching_agent import compare_profile_to_job
from agents.post_agent import generate_post


def test_post_generation_validates_and_includes_relevant_hashtags() -> None:
    post = generate_post("Python APIs", "conversational")

    assert "Python APIs" in post
    assert "#Python" in post
    assert "#Learning" in post


def test_post_generation_rejects_empty_topic_and_unknown_tone() -> None:
    for topic, tone in (("", "professional"), ("Python", "aggressive")):
        with pytest.raises(ValueError):
            generate_post(topic, tone)


def test_job_match_scores_explicit_requirements_and_reports_gaps() -> None:
    result = compare_profile_to_job(
        ["Python", "FastAPI"],
        "Backend Engineer",
        "Build services",
        ["Python", "FastAPI", "PostgreSQL"],
    )

    assert result.score == 66.7
    assert result.matched_skills == ["Python", "FastAPI"]
    assert result.missing_skills == ["PostgreSQL"]
