from dataclasses import dataclass
import re


@dataclass(frozen=True)
class MatchResult:
    score: float
    matched_skills: list[str]
    missing_skills: list[str]


def compare_profile_to_job(
    resume_skills: list[str],
    job_title: str,
    job_description: str,
    requirements: list[str],
) -> MatchResult:
    normalized_skills = {skill.casefold().strip() for skill in resume_skills}
    required = list(dict.fromkeys(
        skill.strip() for skill in requirements if skill.strip()
    ))
    if not required:
        required = [
            skill for skill in _known_skills()
            if re.search(rf"(?<![\w.+#-]){re.escape(skill)}(?![\w.+#-])",
                         f"{job_title}\n{job_description}".casefold())
        ]

    matched = [skill for skill in required if skill.casefold() in normalized_skills]
    missing = [skill for skill in required if skill.casefold() not in normalized_skills]
    score = round((len(matched) / len(required)) * 100, 1) if required else 0.0
    return MatchResult(score=score, matched_skills=matched, missing_skills=missing)


def _known_skills() -> tuple[str, ...]:
    from agents.resume_agent import SKILL_CATALOG

    return SKILL_CATALOG
