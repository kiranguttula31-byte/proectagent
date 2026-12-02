import re
from collections.abc import Iterable

import pymupdf

MAX_RESUME_BYTES = 10 * 1024 * 1024
MAX_RESUME_TEXT = 100_000

SKILL_CATALOG = (
    "python", "java", "sql", "javascript", "typescript", "go", "c++", "c#",
    "fastapi", "django", "flask", "react", "node.js", "spring", "postgresql",
    "mysql", "sqlite", "mongodb", "redis", "docker", "kubernetes", "aws",
    "azure", "gcp", "git", "linux", "pandas", "numpy", "machine learning",
    "deep learning", "natural language processing", "llm", "tensorflow",
    "pytorch", "scikit-learn", "data structures", "algorithms",
)

SECTION_NAMES = {
    "education": ("education", "academic background"),
    "experience": ("experience", "work history", "employment"),
    "projects": ("projects", "personal projects"),
    "certifications": ("certifications", "certificates", "licenses"),
}


class ResumeValidationError(ValueError):
    pass


def extract_resume(pdf_bytes: bytes) -> dict[str, object]:
    if not pdf_bytes:
        raise ResumeValidationError("The uploaded PDF is empty.")
    if len(pdf_bytes) > MAX_RESUME_BYTES:
        raise ResumeValidationError("The PDF exceeds the 10 MB upload limit.")
    if not pdf_bytes.startswith(b"%PDF-"):
        raise ResumeValidationError("Upload a valid PDF resume.")

    try:
        with pymupdf.open(stream=pdf_bytes, filetype="pdf") as document:
            text = "\n".join(page.get_text() for page in document)
    except (pymupdf.FileDataError, RuntimeError) as exc:
        raise ResumeValidationError("The PDF could not be read.") from exc

    text = text[:MAX_RESUME_TEXT].strip()
    if not text:
        raise ResumeValidationError("No readable text was found in the PDF.")

    normalized = text.casefold()
    skills = [
        skill for skill in SKILL_CATALOG
        if re.search(rf"(?<![\w.+#-]){re.escape(skill)}(?![\w.+#-])", normalized)
    ]
    sections = _extract_sections(text)
    return {
        "raw_text": text,
        "skills": skills,
        "education": sections["education"],
        "experience": sections["experience"],
        "projects": sections["projects"],
        "certifications": sections["certifications"],
    }


def _extract_sections(text: str) -> dict[str, list[str]]:
    headings = {
        _normalize_heading(heading): section
        for section, aliases in SECTION_NAMES.items()
        for heading in aliases
    }
    found: dict[str, list[str]] = {section: [] for section in SECTION_NAMES}
    active_section: str | None = None
    current: list[str] = []

    def save_current() -> None:
        if active_section and current:
            excerpt = " ".join(line.strip() for line in current if line.strip())
            if excerpt:
                found[active_section].append(excerpt[:4_000])

    for line in text.splitlines():
        cleaned = line.strip()
        heading = _normalize_heading(cleaned.rstrip(":"))
        matched_section = headings.get(heading)
        if matched_section:
            save_current()
            active_section = matched_section
            current = []
        elif active_section:
            current.append(cleaned)
    save_current()
    return found


def _normalize_heading(value: str) -> str:
    return re.sub(r"[^a-z ]", "", value.casefold()).strip()


def parse_skill_list(values: Iterable[str]) -> list[str]:
    return list(dict.fromkeys(value.strip() for value in values if value.strip()))
