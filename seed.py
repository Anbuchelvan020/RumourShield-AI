import json
from pathlib import Path

from sqlalchemy.orm import Session

from .models import Claim, Report

SEED = Path(__file__).parent / "data" / "seed_factchecks.json"


def seed_if_empty(db: Session) -> None:
    if db.query(Claim).count():
        return
    for item in json.loads(SEED.read_text(encoding="utf-8")):
        claim = Claim(title=item["title"], language=item["variants"][0]["language"], verdict=item["verdict"],
                      summary=item["summary"], evidence=item["evidence"], decided_by="seed")
        db.add(claim)
        db.flush()
        for v in item["variants"]:
            db.add(Report(claim_id=claim.id, text=v["text"], language=v["language"], platform="seed"))
    db.commit()


def seed_demo(db: Session) -> None:
    """Fake report traffic so the dashboard has something to show. Run with SEED_DEMO=true."""
    import random
    from datetime import datetime, timedelta, timezone
    if db.query(Report).filter(Report.platform != "seed").count():
        return
    now = datetime.now(timezone.utc)
    demo = [
        ("Free laptops for all students if you register at this link", "English", [0, 1, 2, 3, 6, 10, 16, 24]),
        ("Bus fares to double from next month", "English", [0, 0, 1, 1, 2, 3, 4, 7]),
        ("Lemon water dissolves kidney stones in 3 days", "English", [2, 2, 3, 3, 3, 2, 2, 3]),
        ("இந்த லிங்கை கிளிக் செய்தால் இலவச ரீசார்ஜ்", "Tamil", [0, 0, 0, 1, 2, 4, 6, 9]),
    ]
    platforms = ["WhatsApp", "WhatsApp", "Telegram", "Instagram", "Facebook"]
    for title, lang, per_hour in demo:
        claim = Claim(title=title, language=lang, verdict="unverified")
        db.add(claim)
        db.flush()
        for i, n in enumerate(per_hour):
            hours_ago = len(per_hour) - 1 - i
            for _ in range(n):
                t = now - timedelta(hours=hours_ago, minutes=random.randint(0, 59))
                db.add(Report(claim_id=claim.id, text=title, language=lang, platform=random.choice(platforms), created_at=t))
    db.commit()
