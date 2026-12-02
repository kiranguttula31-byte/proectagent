from agents.matching_agent import MatchResult, compare_profile_to_job


def match_manual_job(
    resume_skills: list[str],
    title: str,
    description: str,
    requirements: list[str],
) -> MatchResult:
    return compare_profile_to_job(resume_skills, title, description, requirements)
