import requests
from sqlalchemy.orm import Session

from app.db.database import SessionLocal
from app.db.models import Job
from app.jobs.sources import JOB_SOURCES


TARGET_KEYWORDS = [
    "data scientist",
    "machine learning engineer",
    "ml engineer",
    "ai engineer",
    "data analyst",
    "python",
    "machine learning",
]


def is_relevant_job(title: str, description: str) -> bool:
    text = f"{title} {description}".lower()
    return any(keyword in text for keyword in TARGET_KEYWORDS)


def detect_senior(title: str, description: str) -> bool:
    text = f"{title} {description}".lower()
    senior_keywords = [
        "senior",
        "lead",
        "principal",
        "staff",
        "head of",
        "manager",
        "5+ years",
        "6+ years",
        "7+ years",
    ]
    return any(keyword in text for keyword in senior_keywords)


def detect_german_required(description: str) -> bool:
    text = description.lower()
    german_keywords = [
        "fluent german",
        "native german",
        "german required",
        "deutsch fließend",
        "sehr gute deutschkenntnisse",
        "c1 german",
        "c2 german",
    ]
    return any(keyword in text for keyword in german_keywords)


def save_job(
    db: Session,
    title: str,
    company: str,
    location: str,
    country: str,
    source: str,
    url: str,
    description: str,
    is_remote: bool = False,
) -> bool:
    if not url:
        return False

    existing = db.query(Job).filter(Job.url == url).first()
    if existing:
        return False

    if not is_relevant_job(title, description):
        return False

    job = Job(
        title=title or "Unknown Title",
        company=company or "Unknown Company",
        location=location or country,
        country=country,
        source=source,
        url=url,
        description=description or "",
        status="new",
        is_remote=is_remote,
        requires_senior=detect_senior(title, description),
        requires_german=detect_german_required(description),
    )

    db.add(job)
    db.commit()

    return True


def collect_arbeitnow(db: Session, source: dict) -> dict:
    response = requests.get(source["url"], timeout=30)
    response.raise_for_status()

    data = response.json()
    jobs = data.get("data", [])

    saved = 0
    skipped = 0

    for item in jobs:
        ok = save_job(
            db=db,
            title=item.get("title"),
            company=item.get("company_name"),
            location=item.get("location"),
            country="Germany",
            source=source["name"],
            url=item.get("url"),
            description=item.get("description") or "",
            is_remote=bool(item.get("remote")),
        )

        if ok:
            saved += 1
        else:
            skipped += 1

    return {
        "source": source["name"],
        "found": len(jobs),
        "saved": saved,
        "skipped": skipped,
    }


def collect_remoteok(db: Session, source: dict) -> dict:
    headers = {
        "User-Agent": "JobApplicationAgent/1.0"
    }

    response = requests.get(source["url"], headers=headers, timeout=30)
    response.raise_for_status()

    data = response.json()

    # RemoteOK first item is usually metadata
    jobs = [item for item in data if isinstance(item, dict) and item.get("position")]

    saved = 0
    skipped = 0

    for item in jobs:
        ok = save_job(
            db=db,
            title=item.get("position"),
            company=item.get("company"),
            location=item.get("location") or "Remote",
            country="Remote Europe",
            source=source["name"],
            url=item.get("url"),
            description=item.get("description") or "",
            is_remote=True,
        )

        if ok:
            saved += 1
        else:
            skipped += 1

    return {
        "source": source["name"],
        "found": len(jobs),
        "saved": saved,
        "skipped": skipped,
    }


def collect_jobs() -> dict:
    db = SessionLocal()
    results = []

    try:
        for source in JOB_SOURCES:
            try:
                if source["name"] == "Arbeitnow":
                    result = collect_arbeitnow(db, source)
                elif source["name"] == "RemoteOK":
                    result = collect_remoteok(db, source)
                else:
                    result = {
                        "source": source["name"],
                        "error": "Unsupported source",
                    }

                results.append(result)

            except Exception as error:
                results.append({
                    "source": source["name"],
                    "error": repr(error),
                })

        return {
            "sources_checked": len(JOB_SOURCES),
            "results": results,
        }

    finally:
        db.close()


if __name__ == "__main__":
    print(collect_jobs())