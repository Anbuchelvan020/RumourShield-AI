from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..auth import require_moderator
from ..db import get_db
from ..models import Claim, User
from ..schemas import TrendingOut, VerdictIn
from ..services import spread

router = APIRouter(prefix="/api/admin", tags=["admin"])


@router.get("/queue", response_model=list[TrendingOut])
def queue(db: Session = Depends(get_db), _: User = Depends(require_moderator)):
    """Claims waiting for a decision, early warnings first, then most reported."""
    items = []
    for c in db.query(Claim).filter(Claim.verdict == "unverified").all():
        real = spread.real_reports(c)
        if real:
            items.append(TrendingOut(
                claim_id=c.id, title=c.title, verdict=c.verdict, reports=len(real), hourly=spread.hourly(c),
                early_warning=spread.early_warning(c), languages=sorted({r.language for r in real}),
                last_seen=max(r.created_at for r in real)))
    items.sort(key=lambda t: (not t.early_warning, -t.reports))
    return items


@router.post("/claims/{claim_id}/verdict")
def set_verdict(claim_id: int, body: VerdictIn, db: Session = Depends(get_db), mod: User = Depends(require_moderator)):
    claim = db.get(Claim, claim_id)
    if not claim:
        raise HTTPException(404, "Claim not found")
    if body.verdict != "unverified" and not (body.summary.strip() or claim.evidence):
        raise HTTPException(422, "Add a short summary or evidence before marking a claim false or verified")
    claim.verdict, claim.decided_by = body.verdict, "moderator"
    if body.summary.strip():
        claim.summary = body.summary.strip()
    db.commit()
    return {"claim_id": claim.id, "verdict": claim.verdict, "decided_by": mod.email}
