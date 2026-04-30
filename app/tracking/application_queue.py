import webbrowser
from sqlalchemy.orm import Session

from app.db.database import SessionLocal
from app.db.models import Job


def show_ready_jobs() -> list[Job]:
    db: Session = SessionLocal()

    try:
        jobs = (
            db.query(Job)
            .filter(Job.status.in_(["materials_generated", "ready_to_apply"]))
            .order_by(Job.match_score.desc(), Job.created_at.desc())
            .all()
        )

        if not jobs:
            print("No jobs ready to apply.")
            return []

        print("\nREADY JOBS\n")

        for job in jobs:
            print("=" * 80)
            print(f"ID: {job.id}")
            print(f"Score: {job.match_score}")
            print(f"Title: {job.title}")
            print(f"Company: {job.company}")
            print(f"Location: {job.location}")
            print(f"URL: {job.url}")
            print(f"CV: {job.tailored_cv_path}")
            print(f"Cover Letter: {job.cover_letter_path}")
            print(f"Status: {job.status}")

        print("=" * 80)
        return jobs

    finally:
        db.close()


def open_job(job_id: int) -> None:
    db: Session = SessionLocal()

    try:
        job = db.query(Job).filter(Job.id == job_id).first()

        if not job:
            print("Job not found.")
            return

        print(f"Opening job: {job.title} at {job.company}")
        print(f"CV file: {job.tailored_cv_path}")
        print(f"Cover letter file: {job.cover_letter_path}")
        webbrowser.open(job.url)

        job.status = "ready_to_apply"
        db.commit()

    finally:
        db.close()


def mark_applied(job_id: int) -> None:
    db: Session = SessionLocal()

    try:
        job = db.query(Job).filter(Job.id == job_id).first()

        if not job:
            print("Job not found.")
            return

        job.status = "applied"
        db.commit()

        print(f"Marked as applied: {job.title} at {job.company}")

    finally:
        db.close()


def reject_job(job_id: int) -> None:
    db: Session = SessionLocal()

    try:
        job = db.query(Job).filter(Job.id == job_id).first()

        if not job:
            print("Job not found.")
            return

        job.status = "rejected"
        db.commit()

        print(f"Rejected: {job.title} at {job.company}")

    finally:
        db.close()


def main():
    while True:
        print("\nAPPLICATION QUEUE")
        print("1. Show ready jobs")
        print("2. Open job by ID")
        print("3. Mark job as applied")
        print("4. Reject job")
        print("5. Exit")

        choice = input("Choose option: ").strip()

        if choice == "1":
            show_ready_jobs()

        elif choice == "2":
            job_id = int(input("Enter job ID: ").strip())
            open_job(job_id)

        elif choice == "3":
            job_id = int(input("Enter job ID: ").strip())
            mark_applied(job_id)

        elif choice == "4":
            job_id = int(input("Enter job ID: ").strip())
            reject_job(job_id)

        elif choice == "5":
            print("Exiting application queue.")
            break

        else:
            print("Invalid option.")


if __name__ == "__main__":
    main()