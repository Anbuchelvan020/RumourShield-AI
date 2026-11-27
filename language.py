"""Language detection for Tamil, Hindi, English and Tanglish (Tamil written in English letters)."""
import re

TAMIL = re.compile(r"[\u0B80-\u0BFF]")
DEVANAGARI = re.compile(r"[\u0900-\u097F]")
TANGLISH_WORDS = {
    "da", "dei", "machi", "naalai", "nalaiku", "inniku", "ellarukkum", "ellarum", "pannunga", "pannu",
    "pannitaanga", "panniten", "irukku", "illa", "illai", "sollunga", "anupunga", "paaru", "paarunga",
    "romba", "konjam", "vanakkam", "enna", "epdi", "eppadi", "ungalukku", "namma", "avanga", "kudu",
    "theriyuma", "nambaadheenga", "seekiram", "udane", "mattum", "thaan", "pa", "ma", "la", "ku",
}


def detect_language(text: str) -> str:
    if TAMIL.search(text):
        return "Tamil"
    if DEVANAGARI.search(text):
        return "Hindi"
    words = re.findall(r"[a-z]+", text.lower())
    if words:
        hits = sum(1 for w in words if w in TANGLISH_WORDS)
        if hits >= 2 or (hits >= 1 and len(words) <= 6):
            return "Tanglish"
    return "English"
