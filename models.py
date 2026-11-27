from datetime import datetime, timezone

from sqlalchemy import JSON, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .db import Base


def now():
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    role: Mapped[str] = mapped_column(String(20), default="user")  # user | moderator
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)


class Claim(Base):
    """One underlying rumour. Many differently worded reports can point to it (Rumour DNA)."""
    __tablename__ = "claims"
    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(300))
    language: Mapped[str] = mapped_column(String(20), default="English")
    verdict: Mapped[str] = mapped_column(String(20), default="unverified", index=True)  # false | verified | unverified
    summary: Mapped[str] = mapped_column(Text, default="")
    evidence: Mapped[list] = mapped_column(JSON, default=list)  # [{source, title, url, rating}]
    decided_by: Mapped[str] = mapped_column(String(40), default="")  # seed | factcheck_api | moderator
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)
    reports: Mapped[list["Report"]] = relationship(back_populates="claim", cascade="all, delete-orphan")


class Report(Base):
    """One submission of a message by one person."""
    __tablename__ = "reports"
    id: Mapped[int] = mapped_column(primary_key=True)
    claim_id: Mapped[int] = mapped_column(ForeignKey("claims.id"), index=True)
    text: Mapped[str] = mapped_column(Text)
    language: Mapped[str] = mapped_column(String(20))
    platform: Mapped[str] = mapped_column(String(30), default="Other")  # seed rows use "seed"
    similarity: Mapped[int] = mapped_column(Integer, default=100)  # percent to the best matching earlier text
    image_hash: Mapped[str] = mapped_column(String(32), default="", index=True)
    user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now, index=True)
    claim: Mapped[Claim] = relationship(back_populates="reports")
