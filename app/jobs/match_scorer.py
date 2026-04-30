from sqlalchemy.orm import Session

from app.db.database import SessionLocal
from app.db.models import Job


STRONG_SKILLS = {
    "python": 12,
    "sql": 10,
    "machine learning": 12,
    "ml": 8,
    "scikit-learn": 10,
    "pandas": 8,
    "numpy": 6,
    "data science": 10,
    "data scientist": 10,
    "machine learning engineer": 12,
    "ml engineer": 12,
    "fastapi": 8,
    "docker": 8,
    "mlflow": 8,
    "pytorch": 8,
    "tensorflow": 6,
    "computer vision": 8,
    "anomaly detection": 8,
    "time series": 8,
    "forecasting": 8,
    "classification": 6,
    "regression": 6,
    "postgresql": 6,
    "git": 5,
    "streamlit": 5,
    "tableau": 5,
}

GOOD_SIGNALS = {
    "junior": 12,
    "graduate": 10,
    "entry level": 12,
    "working student": 5,
    "trainee": 6,
    "0-2 years": 10,
    "1+ years": 8,
    "2+ years": 6,
    "english": 6,
    "remote": 4,
    "hybrid": 4,
    "berlin": 5,
    "germany": 4,
}

BAD_SIGNALS = {
    "senior": -25,
    "lead": -25,
    "principal": -30,
    "staff": -30,
    "manager": -20,
    "head of": -30,
    "5+ years": -25,
    "6+ years": -30,
    "7+ years": -30,
    "phd required": -15,
    "c1 german": -20,
    "c2 german": -25,
    "native german": -30,
    "fluent german": -20,
}


def normalize(text: str) -> str:
    return (text or "").lower()


def score_job(job: Job) -> float:
    text = normalize(f"{job.title} {job.description} {job.location}")

    score = 0

    for keyword, points in STRONG_SKILLS.items():
        if keyword in text:
            score += points

    for keyword, points in GOOD_SIGNALS.items():
        if keyword in text:
            score += points

    for keyword, points in BAD_SIGNALS.items():
        if keyword in text:
            score += points

    if job.requires_senior:
        score -= 20

    if job.requires_german:
        score -= 20

    if job.is_remote:
        score += 5

    if "machine learning" in normalize(job.title):
        score += 15

    if "data scientist" in normalize(job.title):
        score += 15

    if "data analyst" in normalize(job.title):
        score += 8

    score = max(0, min(score, 100))

    return float(score)


def update_all_scores() -> dict:
    db: Session = SessionLocal()

    updated = 0

    try:
        jobs = db.query(Job).all()

        for job in jobs:
            job.match_score = score_job(job)

            if job.match_score >= 70:
                job.status = "matched"
            elif job.match_score >= 45:
                job.status = "review"
            else:
                job.status = "low_match"

            updated += 1

        db.commit()

        return {
            "updated": updated,
            "matched": db.query(Job).filter(Job.status == "matched").count(),
            "review": db.query(Job).filter(Job.status == "review").count(),
            "low_match": db.query(Job).filter(Job.status == "low_match").count(),
        }

    finally:
        db.close()


if __name__ == "__main__":
    result = update_all_scores()
    print(result)