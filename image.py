"""Image checks: OCR the text, and compute a perceptual hash to spot reused images.
Both need the optional AI extras (requirements-ai.txt). Without them the endpoint returns 501."""
import io


class ImageToolsMissing(RuntimeError):
    pass


def analyse(data: bytes) -> tuple[str, str]:
    try:
        import imagehash
        import pytesseract
        from PIL import Image
    except ImportError as e:
        raise ImageToolsMissing("Install requirements-ai.txt and the tesseract-ocr binary to enable image checks.") from e
    img = Image.open(io.BytesIO(data)).convert("RGB")
    text = pytesseract.image_to_string(img, lang="eng+tam+hin").strip()
    return text, str(imagehash.phash(img))


def hamming(a: str, b: str) -> int:
    return bin(int(a, 16) ^ int(b, 16)).count("1")
