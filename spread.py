"""Early warning: flag claims whose reports are rising quickly."""
from datetime import datetime, timedelta, timezone

from ..config import settings
from ..models import Claim


def _aware(d: datetime) -> datetime:
    return d if d.tzinfo else d.replace(tzinfo=timezone.utc)


def real_reports(claim: Claim):
    return [r for r in claim.reports if r.platform != "seed"]


def hourly(claim: Claim, hours: int = 8) -> list[int]:
    end = datetime.now(timezone.utc)
    buckets = [0] * hours
    for r in real_reports(claim):
        age = int((end - _aware(r.created_at)).total_seconds() // 3600)
        if 0 <= age < hours:
            buckets[hours - 1 - age] += 1
    return buckets


def early_warning(claim: Claim) -> bool:
    if claim.verdict != "unverified":
        return False
    end = datetime.now(timezone.utc)
    w = timedelta(hours=settings.warn_window_hours)
    recent = prev = 0
    for r in real_reports(claim):
        t = _aware(r.created_at)
        if t >= end - w:
            recent += 1
        elif t >= end - 2 * w:
            prev += 1
    return recent >= settings.warn_min_reports and recent >= settings.warn_growth * max(prev, 1)
