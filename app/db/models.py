from sqlalchemy import Column, Integer, String, Text, DateTime, Float, Boolean
from datetime import datetime

from app.db.database import Base


class Job(Base):
    __tablename__ = "jobs"

    id = Column(Integer, primary_key=True, index=True)

    title = Column(String(255), nullable=False)
    company = Column(String(255), nullable=True)
    location = Column(String(255), nullable=True)
    country = Column(String(100), nullable=True)

    source = Column(String(100), nullable=True)
    url = Column(Text, nullable=False, unique=True)

    description = Column(Text, nullable=True)

    match_score = Column(Float, default=0.0)
    status = Column(String(50), default="new")

    tailored_cv_path = Column(Text, nullable=True)
    cover_letter_path = Column(Text, nullable=True)

    is_remote = Column(Boolean, default=False)
    requires_senior = Column(Boolean, default=False)
    requires_german = Column(Boolean, default=False)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow)