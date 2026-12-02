from datetime import date, datetime, time
import os

import requests
import streamlit as st

API_URL = os.getenv("API_URL", "http://127.0.0.1:8000")
REQUEST_TIMEOUT = 15

st.set_page_config(page_title="AI Career Agent", page_icon="🧭")
st.title("AI Career Agent")
st.caption("Create drafts, review job matches, and approve before taking action.")


def api_request(method: str, path: str, **kwargs):
    response = requests.request(
        method, f"{API_URL}{path}", timeout=REQUEST_TIMEOUT, **kwargs
    )
    response.raise_for_status()
    return response.json()


try:
    api_request("GET", "/health")
except requests.RequestException as exc:
    st.error(f"Cannot reach the API at {API_URL}: {exc}")
    st.stop()

posts_tab, jobs_tab, applications_tab = st.tabs(
    ["LinkedIn drafts", "Jobs and resume", "Applications"]
)

with posts_tab:
    st.subheader("Create a post draft")
    with st.form("post_form"):
        topic = st.text_input("What did you learn today?")
        tone = st.selectbox("Writing style", ["professional", "conversational", "enthusiastic"])
        add_to_calendar = st.checkbox("Add to content calendar")
        scheduled_for = None
        if add_to_calendar:
            schedule_date = st.date_input("Schedule date", value=date.today())
            schedule_time = st.time_input("Schedule time", value=time(9, 0))
            scheduled_for = datetime.combine(schedule_date, schedule_time).astimezone().isoformat()
        create_post = st.form_submit_button("Generate draft")
    if create_post:
        try:
            api_request("POST", "/api/posts", json={
                "topic": topic,
                "tone": tone,
                "scheduled_for": scheduled_for,
            })
            st.success("Draft saved for your review. Scheduling does not publish automatically.")
        except requests.RequestException as exc:
            st.error(f"Could not create draft: {exc}")

    try:
        for post in api_request("GET", "/api/posts"):
            with st.container(border=True):
                st.caption(f"Status: {post['status']} · {post['created_at']}")
                st.write(post["content"])
                if post["status"] in {"draft", "scheduled"}:
                    if st.button("Approve draft", key=f"post-{post['id']}"):
                        try:
                            api_request("POST", f"/api/posts/{post['id']}/approve")
                            st.rerun()
                        except requests.RequestException as exc:
                            st.error(f"Could not approve draft: {exc}")
    except requests.RequestException as exc:
        st.error(f"Could not load post drafts: {exc}")

with jobs_tab:
    st.subheader("Upload a resume")
    resume_file = st.file_uploader("PDF resume", type=["pdf"])
    if resume_file and st.button("Extract resume profile"):
        try:
            profile = api_request(
                "POST",
                "/api/resumes",
                files={"file": (resume_file.name, resume_file.getvalue(), "application/pdf")},
            )
            st.success(f"Resume profile #{profile['id']} extracted. Review extracted fields.")
            st.json(profile)
        except requests.RequestException as exc:
            st.error(f"Could not parse resume: {exc}")

    st.subheader("Add a job description")
    with st.form("job_form"):
        title = st.text_input("Job title")
        company = st.text_input("Company")
        location = st.text_input("Location", value="Not specified")
        description = st.text_area("Job description")
        requirements = st.text_input("Required skills (comma-separated)")
        create_job = st.form_submit_button("Save job")
    if create_job:
        try:
            api_request("POST", "/api/jobs", json={
                "title": title,
                "company": company,
                "location": location,
                "description": description,
                "requirements": [item.strip() for item in requirements.split(",") if item.strip()],
            })
            st.success("Job description saved.")
        except requests.RequestException as exc:
            st.error(f"Could not save job: {exc}")

    try:
        resumes = api_request("GET", "/api/resumes")
        jobs = api_request("GET", "/api/jobs")
        if resumes and jobs:
            resume_options = {f"{item['filename']} (#{item['id']})": item["id"] for item in resumes}
            job_options = {f"{item['title']} at {item['company']} (#{item['id']})": item["id"] for item in jobs}
            selected_resume = st.selectbox("Resume profile", list(resume_options))
            selected_job = st.selectbox("Job", list(job_options))
            if st.button("Prepare application for review"):
                result = api_request(
                    "POST",
                    f"/api/jobs/{job_options[selected_job]}/applications/{resume_options[selected_resume]}",
                )
                st.success(f"Application draft prepared — compatibility {result['compatibility_score']}%.")
                st.json(result)
    except requests.RequestException as exc:
        st.error(f"Could not load resumes or jobs: {exc}")

with applications_tab:
    st.subheader("Application drafts")
    try:
        for application in api_request("GET", "/api/applications"):
            with st.container(border=True):
                st.write(
                    f"Application #{application['id']} · {application['compatibility_score']}% match"
                )
                st.caption(f"Status: {application['status']}")
                st.write("Missing skills: " + (", ".join(application["missing_skills"]) or "None identified"))
                with st.expander("Review cover letter and resume"):
                    st.text_area(
                        "Cover letter",
                        application["cover_letter"],
                        key=f"letter-{application['id']}",
                        height=180,
                    )
                    st.text_area(
                        "Tailored resume preview",
                        application["tailored_resume"],
                        key=f"resume-{application['id']}",
                        height=240,
                    )
                if application["status"] == "pending_review":
                    if st.button("Approve application draft", key=f"application-{application['id']}"):
                        try:
                            api_request("POST", f"/api/applications/{application['id']}/approve")
                            st.rerun()
                        except requests.RequestException as exc:
                            st.error(f"Could not approve application: {exc}")
    except requests.RequestException as exc:
        st.error(f"Could not load application drafts: {exc}")
