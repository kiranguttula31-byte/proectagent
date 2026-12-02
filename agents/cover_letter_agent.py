from agents.matching_agent import MatchResult
from database.models import JobPosting, ResumeProfile


def create_cover_letter(
    job: JobPosting, match: MatchResult
) -> str:
    skill_summary = ", ".join(match.matched_skills)
    if skill_summary:
        experience_sentence = (
            f"The skills identified in my resume that align with this role include "
            f"{skill_summary}. I would welcome the opportunity to discuss how my "
            "documented background could contribute to your team."
        )
    else:
        experience_sentence = (
            "I would welcome the opportunity to discuss the experience documented "
            "in my resume and how it relates to this role."
        )

    return (
        f"Dear {job.company} Hiring Team,\n\n"
        f"I am writing to express my interest in the {job.title} position at "
        f"{job.company}. {experience_sentence}\n\n"
        "Thank you for your consideration. I look forward to the opportunity "
        "to discuss my application.\n\n"
        "Sincerely,\n"
        "[Your name]"
    )


def create_tailored_resume(resume: ResumeProfile, match: MatchResult) -> str:
    ordered_skills = match.matched_skills + [
        skill for skill in resume.skills if skill not in match.matched_skills
    ]
    sections = ["RESUME PROFILE", "Skills: " + ", ".join(ordered_skills)]
    for title, entries in (
        ("Experience", resume.experience),
        ("Projects", resume.projects),
        ("Education", resume.education),
        ("Certifications", resume.certifications),
    ):
        if entries:
            sections.extend((f"\n{title}", *entries))
    sections.append("\nSource resume text (unchanged):\n" + resume.raw_text)
    return "\n".join(sections)
