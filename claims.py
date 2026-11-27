from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy.orm import Session

from ..auth import current_user_optional
from ..db import get_db
from ..models import Claim, Report, User
from ..schemas import CheckIn, CheckOut, Evidence, StatsOut, TrendingOut, Variant
from ..services import factcheck, image, similarity, spread
from ..services.language import detect_language

router = APIRouter(prefix="/api/claims", tags=["claims"])
PLATFORMS = {"WhatsApp", "Instagram", "Telegram", "Facebook", "Other"}


def run_check(db: Session, text: str, platform: str, language: str, user: User | None,
              image_hash: str = "", extracted: str = "", image_matches: int = 0) -> CheckOut:
    text = text.strip()
    lang = detect_language(text) if language == "auto" else language
    platform = platform if platform in PLATFORMS else "Other"

    # 1. Rumour DNA: is this the same claim as something already known?
    known = db.query(Report.id, Report.text, Report.claim_id).all()
    hit = similarity.best_match(text, [(r.id, r.text) for r in known])
    claim_by_report = {r.id: r.claim_id for r in known}
    matched = hit is not None
    if matched:
        claim = db.get(Claim, claim_by_report[hit[0]])
        score = int(hit[1] * 100)
    else:
        claim = Claim(title=text[:120], language=lang, verdict="unverified")
        db.add(claim)
        db.flush()
        score = 100

    # 2. Trusted sources: only look up claims that have no decision and no evidence yet.
    if claim.verdict == "unverified" and not claim.evidence:
        found = factcheck.search(text, lang)
        if found:
            claim.evidence = found
            verdict = factcheck.decide(found)
            if verdict != "unverified":
                claim.verdict, claim.decided_by = verdict, "factcheck_api"
                claim.summary = f"Published fact-checks rate this claim as {verdict}."
            else:
                claim.summary = "Related fact-checks exist but their ratings are mixed or unclear."

    # 3. Record the report so spread can be tracked.
    db.add(Report(claim_id=claim.id, text=text, language=lang, platform=platform, similarity=score,
                  image_hash=image_hash, user_id=user.id if user else None))
    db.commit()
    db.refresh(claim)

    variants, seen = [], set()
    for r in sorted(claim.reports, key=lambda r: similarity.similarity(text, r.text), reverse=True):
        if r.text not in seen and len(variants) < 5:
            seen.add(r.text)
            variants.append(Variant(text=r.text, language=r.language,
                                    similarity=int(similarity.similarity(text, r.text) * 100)))
    summary = claim.summary or ("No trusted source covers this claim yet. It is not called false without "
                                "evidence, and it has been queued for a moderator.")
    return CheckOut(
        claim_id=claim.id, title=claim.title, verdict=claim.verdict, language=lang, summary=summary,
        evidence=[Evidence(**e) for e in claim.evidence], decided_by=claim.decided_by,
        matched_existing=matched, variants=variants, report_count=len(spread.real_reports(claim)),
        early_warning=spread.early_warning(claim), image_matches=image_matches, extracted_text=extracted,
    )


@router.post("/check", response_model=CheckOut)
def check(body: CheckIn, db: Session = Depends(get_db), user: User | None = Depends(current_user_optional)):
    return run_check(db, body.text, body.platform, body.language, user)


@router.post("/check-image", response_model=CheckOut)
async def check_image(file: UploadFile = File(...), platform: str = Form("Other"),
                      db: Session = Depends(get_db), user: User | None = Depends(current_user_optional)):
    data = await file.read()
    if len(data) > 8 * 1024 * 1024:
        raise HTTPException(413, "Image is larger than 8 MB")
    try:
        text, phash = image.analyse(data)
    except image.ImageToolsMissing as e:
        raise HTTPException(501, str(e))
    except Exception:
        raise HTTPException(400, "Could not read this image")
    reused = sum(1 for (h,) in db.query(Report.image_hash).filter(Report.image_hash != "").all()
                 if image.hamming(h, phash) <= 6)
    if len(text) < 3:
        raise HTTPException(422, "No readable text found in the image")
    return run_check(db, text, platform, "auto", user, image_hash=phash, extracted=text, image_matches=reused)


@router.get("/trending", response_model=list[TrendingOut])
def trending(limit: int = 20, db: Session = Depends(get_db)):
    out = []
    for c in db.query(Claim).all():
        real = spread.real_reports(c)
        if not real:
            continue
        out.append(TrendingOut(
            claim_id=c.id, title=c.title, verdict=c.verdict, reports=len(real), hourly=spread.hourly(c),
            early_warning=spread.early_warning(c), languages=sorted({r.language for r in real}),
            last_seen=max(r.created_at for r in real)))
    out.sort(key=lambda t: (not t.early_warning, -t.reports))
    return out[: max(1, min(limit, 100))]


@router.get("/stats", response_model=StatsOut)
def stats(db: Session = Depends(get_db)):
    from datetime import datetime, timedelta, timezone
    day_ago = datetime.now(timezone.utc) - timedelta(days=1)
    claims = [c for c in db.query(Claim).all() if spread.real_reports(c)]
    real = [r for c in claims for r in spread.real_reports(c)]
    today = sum(1 for r in real if (r.created_at if r.created_at.tzinfo else r.created_at.replace(tzinfo=timezone.utc)) >= day_ago)
    return StatsOut(reports_today=today, claims_watched=len(claims),
                    early_warnings=sum(1 for c in claims if spread.early_warning(c)),
                    languages=len({r.language for r in real}))
