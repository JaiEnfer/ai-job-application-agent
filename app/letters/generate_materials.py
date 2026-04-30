from pathlib import Path
from datetime import datetime
from sqlalchemy.orm import Session

from app.db.database import SessionLocal
from app.db.models import Job
from app.cv.pdf_generator import text_to_pdf

OUTPUT_DIR = Path("output/applications")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


BASE_PROFILE = """
Jai Prakash is a Junior Machine Learning Engineer / Data Scientist based in Berlin, Germany.
He has an MSc in Data Science from the University of Europe for Applied Sciences, Germany,
and hands-on experience building machine learning systems using Python, SQL, scikit-learn,
PyTorch, FastAPI, Docker, MLflow, and Streamlit.
"""


CORE_PROJECTS = """
Selected relevant projects:
- Production ML Monitoring System: FastAPI ML service with prediction logging, Evidently drift reports, alerts, versioned models, Docker, and GitHub Actions.
- Industrial Predictive Maintenance System: ML classifier on 10,000 sensor records with recall-optimized thresholding, MLflow tracking, FastAPI inference, Streamlit dashboard, and Docker deployment.
- Fraud Detection System: Classification pipeline with class imbalance handling, PostgreSQL logging, FastAPI inference, and Docker deployment.
- Time-Series Forecasting & Anomaly Detection: KPI forecasting and anomaly detection on e-commerce data with segment-level root-cause analysis.
- Computer Vision Projects: CNN/ResNet/ConvNeXt models for image classification, authenticity detection, PPE/fire/smoke detection, and real-time inference.
"""


SKILLS = """
Technical skills:
Python, SQL, Pandas, NumPy, scikit-learn, PyTorch, TensorFlow/Keras, FastAPI,
Docker, MLflow, DVC, GitHub Actions, PostgreSQL, SQLite, Kafka, Streamlit, Plotly, Tableau.
"""


def safe_filename(text: str) -> str:
    cleaned = "".join(c if c.isalnum() or c in (" ", "-", "_") else "" for c in text)
    return cleaned.strip().replace(" ", "_")[:80]


def extract_keywords(job: Job) -> list[str]:
    text = f"{job.title} {job.description}".lower()

    keywords = [
        "python", "sql", "machine learning", "scikit-learn", "pytorch",
        "fastapi", "docker", "mlflow", "data science", "classification",
        "regression", "time series", "forecasting", "anomaly detection",
        "computer vision", "postgresql", "streamlit", "aws", "nlp",
        "deep learning", "statistics", "model deployment"
    ]

    return [kw for kw in keywords if kw in text]


def generate_tailored_cv(job: Job) -> str:
    keywords = extract_keywords(job)
    keyword_line = ", ".join(keywords[:12]) if keywords else "Python, SQL, Machine Learning, Model Evaluation"

    return f"""Jai Prakash
Junior Machine Learning Engineer | Python | ML Systems | FastAPI | MLOps
Berlin, Germany | +49 176 32242903 | prakashjai990@gmail.com
LinkedIn: https://www.linkedin.com/in/jai-prakash-data-scientist
GitHub: https://github.com/JaiEnfer
Portfolio: https://portfolio-xi-three-86.vercel.app/

TARGET ROLE
{job.title} at {job.company or "the company"}

PROFILE
MSc Data Science graduate in Germany with hands-on experience building machine learning systems from data preprocessing and model training to API-based inference, containerisation, monitoring, and reproducible deployment. Strong match for this role through experience with: {keyword_line}.

CORE SKILLS
{SKILLS.strip()}

RELEVANT EXPERIENCE
Machine Learning Engineer -- Project Experience | Berlin, Germany | Aug 2024 -- Present
- Built applied ML systems across fraud detection, predictive maintenance, anomaly detection, churn prediction, computer vision, and ML monitoring.
- Developed end-to-end ML workflows covering preprocessing, feature engineering, model training, evaluation, API inference, Docker deployment, and monitoring.
- Built FastAPI services and Streamlit dashboards to expose model predictions, confidence scores, and business-facing insights.
- Applied reproducible workflows using Git, Docker, MLflow, DVC, pytest, Ruff, and GitHub Actions.

Computer Vision Engineer | DeepSight AI Labs Pvt Ltd | Nov 2022 -- Apr 2023
- Improved facial recognition accuracy by 15% through preprocessing, augmentation, and threshold calibration.
- Developed CNN-based PPE detection and fire/smoke detection models for industrial safety monitoring.
- Built real-time video inference pipelines for low-bandwidth, on-premise deployment.

MOST RELEVANT PROJECTS
{CORE_PROJECTS.strip()}

EDUCATION
MSc Data Science -- University of Europe for Applied Sciences, Germany -- Grade 1.3
Executive PG Programme in Data Science -- IIIT India
B.Tech Mechanical Engineering + MBA Integrated -- Lovely Professional University

WORK AUTHORISATION
Eligible to work in Germany with valid residence permit.

LANGUAGES
English fluent, German B1, Hindi native.
"""


def generate_cover_letter(job: Job) -> str:
    keywords = extract_keywords(job)
    keyword_sentence = ", ".join(keywords[:8]) if keywords else "machine learning, Python, SQL, and model deployment"

    return f"""Jai Prakash
Berlin, Germany
prakashjai990@gmail.com
+49 176 32242903

{datetime.today().strftime("%d %B %Y")}

Hiring Manager
{job.company or "Company"}

Subject: Application for {job.title}

Dear Hiring Manager,

I am writing to apply for the {job.title} position at {job.company or "your company"}. I completed my MSc in Data Science in Germany and have hands-on experience building practical machine learning systems from data preprocessing and model training to API-based inference, monitoring, and reproducible deployment.

My background aligns strongly with this role through my experience with {keyword_sentence}. In recent projects, I built a production-style ML monitoring service with FastAPI, prediction logging, data drift detection, alerts, Docker deployment, and automated testing. I also developed predictive maintenance and fraud detection systems using real-world datasets, model evaluation, API inference, and dashboarding.

In addition to my technical skills, I bring experience communicating technical solutions clearly to business and engineering stakeholders. I am based in Berlin, eligible to work in Germany, and open to roles across Germany and the EU.

I would welcome the opportunity to discuss how my machine learning and engineering background can contribute to your team.

Kind regards,
Jai Prakash
"""


def generate_materials_for_job(job: Job) -> tuple[str, str]:
    folder_name = safe_filename(f"{job.company}_{job.title}_{job.id}")
    job_dir = OUTPUT_DIR / folder_name
    job_dir.mkdir(parents=True, exist_ok=True)

    cv_text = generate_tailored_cv(job)
    letter_text = generate_cover_letter(job)

    cv_path = job_dir / "tailored_cv.txt"
    letter_path = job_dir / "cover_letter.txt"

    cv_path.write_text(cv_text, encoding="utf-8")
    letter_path.write_text(letter_text, encoding="utf-8")

    cv_pdf_path = job_dir / "tailored_cv.pdf"
    letter_pdf_path = job_dir / "cover_letter.pdf"

    text_to_pdf(str(cv_path), str(cv_pdf_path))
    text_to_pdf(str(letter_path), str(letter_pdf_path))

    return str(cv_pdf_path), str(letter_pdf_path)


def generate_for_matched_jobs(limit: int = 10) -> dict:
    db: Session = SessionLocal()

    generated = 0

    try:
        jobs = (
            db.query(Job)
            .filter(Job.status.in_(["matched", "review"]))
            .order_by(Job.match_score.desc(), Job.created_at.desc())
            .limit(limit)
            .all()
        )

        for job in jobs:
            cv_path, letter_path = generate_materials_for_job(job)

            job.tailored_cv_path = cv_path
            job.cover_letter_path = letter_path
            job.status = "materials_generated"

            generated += 1

        db.commit()

        return {
            "generated": generated,
            "output_dir": str(OUTPUT_DIR)
        }

    finally:
        db.close()


if __name__ == "__main__":
    result = generate_for_matched_jobs(limit=10)
    print(result)