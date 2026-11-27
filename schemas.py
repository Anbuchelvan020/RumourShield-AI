from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

Verdict = Literal["false", "verified", "unverified"]


class RegisterIn(BaseModel):
    email: str = Field(pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
    password: str = Field(min_length=8, max_length=128)


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    role: str


class CheckIn(BaseModel):
    text: str = Field(min_length=3, max_length=5000)
    platform: str = "Other"
    language: str = "auto"  # auto | Tamil | English | Hindi | Tanglish


class Evidence(BaseModel):
    source: str
    title: str = ""
    url: str = ""
    rating: str = ""


class Variant(BaseModel):
    text: str
    language: str
    similarity: int


class CheckOut(BaseModel):
    claim_id: int
    title: str
    verdict: Verdict
    language: str
    summary: str
    evidence: list[Evidence]
    decided_by: str
    matched_existing: bool
    variants: list[Variant]
    report_count: int
    early_warning: bool
    image_matches: int = 0
    extracted_text: str = ""


class TrendingOut(BaseModel):
    claim_id: int
    title: str
    verdict: Verdict
    reports: int
    hourly: list[int]
    early_warning: bool
    languages: list[str]
    last_seen: datetime | None


class StatsOut(BaseModel):
    reports_today: int
    claims_watched: int
    early_warnings: int
    languages: int


class VerdictIn(BaseModel):
    verdict: Verdict
    summary: str = ""
