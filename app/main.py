from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.db.models import Job
from app.automation.run_pipeline import run_pipeline

app = FastAPI(title="Job Application Agent")


VALID_STATUSES = {
    "new",
    "matched",
    "review",
    "low_match",
    "materials_generated",
    "ready_to_apply",
    "rejected",
    "applied",
}


@app.get("/")
def health_check():
    return {
        "status": "running",
        "message": "Job Application Agent is active"
    }


@app.get("/jobs")
def list_jobs(db: Session = Depends(get_db)):
    jobs = db.query(Job).order_by(Job.match_score.desc(), Job.created_at.desc()).all()

    return [
        {
            "id": job.id,
            "title": job.title,
            "company": job.company,
            "location": job.location,
            "country": job.country,
            "source": job.source,
            "url": job.url,
            "match_score": job.match_score,
            "status": job.status,
            "tailored_cv_path": job.tailored_cv_path,
            "cover_letter_path": job.cover_letter_path,
        }
        for job in jobs
    ]


@app.get("/jobs/ready")
def ready_jobs(db: Session = Depends(get_db)):
    jobs = (
        db.query(Job)
        .filter(Job.status == "materials_generated")
        .order_by(Job.match_score.desc(), Job.created_at.desc())
        .all()
    )

    return [
        {
            "id": job.id,
            "title": job.title,
            "company": job.company,
            "location": job.location,
            "url": job.url,
            "match_score": job.match_score,
            "tailored_cv_path": job.tailored_cv_path,
            "cover_letter_path": job.cover_letter_path,
        }
        for job in jobs
    ]


@app.patch("/jobs/{job_id}/status")
def update_job_status(job_id: int, status: str, db: Session = Depends(get_db)):
    if status not in VALID_STATUSES:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid status. Use one of: {sorted(VALID_STATUSES)}"
        )

    job = db.query(Job).filter(Job.id == job_id).first()

    if not job:
        raise HTTPException(status_code=404, detail="Job not found")

    job.status = status
    db.commit()
    db.refresh(job)

    return {
        "id": job.id,
        "title": job.title,
        "company": job.company,
        "status": job.status,
    }


@app.post("/run-pipeline")
def trigger_pipeline():
    return run_pipeline()