import os
import tempfile

_tmp = tempfile.mkdtemp()
os.environ["DATABASE_URL"] = f"sqlite:///{_tmp}/test.db"
os.environ["ADMIN_EMAILS"] = "mod@example.com"
os.environ["GOOGLE_FACTCHECK_API_KEY"] = ""

from fastapi.testclient import TestClient  # noqa: E402

from app.main import app  # noqa: E402
from app.services.language import detect_language  # noqa: E402


def test_language_detection():
    assert detect_language("நாளை மழை") == "Tamil"
    assert detect_language("कल बारिश होगी") == "Hindi"
    assert detect_language("Naalai ellarukkum forward pannunga da") == "Tanglish"
    assert detect_language("Heavy rain alert tomorrow") == "English"


def test_flow():
    with TestClient(app) as c:
        assert c.get("/api/health").json() == {"status": "ok"}

        # Rumour DNA: a reworded Tanglish message matches the seeded false claim
        r = c.post("/api/claims/check", json={"text": "naalai 500 rupee note ban pannitaanga, forward pannunga",
                                              "platform": "WhatsApp"}).json()
        assert r["verdict"] == "false" and r["matched_existing"] is True
        assert r["variants"][0]["similarity"] >= 55

        # Unknown claim must never be called false without evidence
        r = c.post("/api/claims/check", json={"text": "Warm lemon water at dawn dissolves all kidney stones"}).json()
        assert r["verdict"] == "unverified" and r["evidence"] == []
        claim_id = r["claim_id"]

        # Same unknown claim, reworded, joins the same cluster
        r2 = c.post("/api/claims/check", json={"text": "Warm lemon water at dawn dissolves every kidney stone"}).json()
        assert r2["claim_id"] == claim_id and r2["report_count"] == 2

        # Moderator flow
        tok = c.post("/api/auth/register", json={"email": "user@example.com", "password": "password123"}).json()
        assert tok["role"] == "user"
        h = {"Authorization": f"Bearer {tok['access_token']}"}
        assert c.get("/api/admin/queue").status_code == 401
        assert c.get("/api/admin/queue", headers=h).status_code == 403

        mod = c.post("/api/auth/register", json={"email": "mod@example.com", "password": "password123"}).json()
        mh = {"Authorization": f"Bearer {mod['access_token']}"}
        assert mod["role"] == "moderator"
        queue = c.get("/api/admin/queue", headers=mh).json()
        assert any(q["claim_id"] == claim_id for q in queue)

        # Needs a summary or evidence before calling a claim false
        assert c.post(f"/api/admin/claims/{claim_id}/verdict", json={"verdict": "false"}, headers=mh).status_code == 422
        ok = c.post(f"/api/admin/claims/{claim_id}/verdict",
                    json={"verdict": "false", "summary": "No medical evidence supports this."}, headers=mh)
        assert ok.status_code == 200
        r3 = c.post("/api/claims/check", json={"text": "Warm lemon water at dawn dissolves all kidney stones"}).json()
        assert r3["verdict"] == "false" and r3["decided_by"] == "moderator"

        assert c.get("/api/claims/trending").status_code == 200
        assert "reports_today" in c.get("/api/claims/stats").json()
