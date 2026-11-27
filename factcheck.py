"""Look up published fact-checks with the Google Fact Check Tools API (needs GOOGLE_FACTCHECK_API_KEY)."""
import httpx

from ..config import settings

URL = "https://factchecktools.googleapis.com/v1alpha1/claims:search"
FALSE_WORDS = ("false", "fake", "misleading", "incorrect", "pants on fire", "fabricated", "satire", "hoax", "scam")
TRUE_WORDS = ("true", "correct", "accurate", "verified", "genuine")
LANG_CODE = {"Tamil": "ta", "Hindi": "hi", "English": "en", "Tanglish": "en"}


def rating_to_verdict(rating: str) -> str | None:
    r = rating.lower()
    if any(w in r for w in FALSE_WORDS):
        return "false"
    if any(w in r for w in TRUE_WORDS):
        return "verified"
    return None  # mixed / unclear ratings stay unverified


def search(text: str, language: str) -> list[dict]:
    if not settings.google_factcheck_key:
        return []
    try:
        r = httpx.get(
            URL,
            params={"query": text[:200], "languageCode": LANG_CODE.get(language, "en"),
                    "pageSize": 5, "key": settings.google_factcheck_key},
            timeout=8,
        )
        r.raise_for_status()
    except httpx.HTTPError:
        return []
    out = []
    for c in r.json().get("claims", []):
        for rev in c.get("claimReview", []):
            out.append({
                "source": rev.get("publisher", {}).get("name", "Fact-checker"),
                "title": rev.get("title", c.get("text", "")),
                "url": rev.get("url", ""),
                "rating": rev.get("textualRating", ""),
            })
    return out


def decide(evidence: list[dict]) -> str:
    """Only decide when every rated review agrees. Disagreement or no rating means unverified."""
    verdicts = {rating_to_verdict(e["rating"]) for e in evidence if e.get("rating")}
    verdicts.discard(None)
    return verdicts.pop() if len(verdicts) == 1 else "unverified"
