# AI Career Automation Agent

A review-first local MVP for LinkedIn post drafts and job application preparation.
It does not publish to LinkedIn, scrape job boards, or submit applications.

## Features

- Generate and store LinkedIn post drafts with a selected writing style.
- Schedule a draft as a calendar entry and approve drafts explicitly.
- Upload a PDF resume and extract readable text, likely skills, and common sections.
- Save job descriptions supplied manually and compare listed skills to a resume.
- Prepare an application draft with a compatibility score, missing skills, a
  factual cover-letter template, and a resume preview that preserves source text.
- Review and approve application drafts; approval does not submit them anywhere.

Resume parsing is heuristic. Confirm extracted skills and sections before relying
on the match score or reviewing generated materials.

## Run locally

Use Python 3.11 or newer:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
uvicorn main:app --reload
```

In another terminal, launch the Streamlit UI:

```powershell
.\.venv\Scripts\Activate.ps1
streamlit run ui\streamlit_app.py
```

The API is available at `http://127.0.0.1:8000`; interactive API documentation
is at `/docs`. The UI uses `API_URL` when set and otherwise connects to the local
API. SQLite data is stored in `career_agent.db`.

## Configuration and integrations

Set `DATABASE_URL` in `.env` to use PostgreSQL in a deployment environment;
the PostgreSQL driver is included in the requirements.
The default database setup creates tables for the local MVP; use schema
migrations before production deployment.

`integrations/llm.py` defines a provider boundary but intentionally does not
make API calls. The current post generator is a local template, not an LLM.
Before adding an LLM provider, configure credentials outside source control and
keep generated output in review status. LinkedIn publishing and job discovery
need approved, provider-specific integrations and credentials; no browser
automation or unauthorized scraping is included.

## Tests

```powershell
pytest
```

## Current limitations

- Resume section extraction is a best-effort heuristic and may need user edits.
- Compatibility scoring currently measures explicit skill overlap only; it is
  not a hiring recommendation and does not infer eligibility or seniority.
- Approving a draft records the approval; it does not publish or submit it.
- The database is local-development oriented and has no authentication or
  migration system yet. Do not expose the API publicly without adding both.
