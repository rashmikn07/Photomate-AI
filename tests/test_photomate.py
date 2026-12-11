"""Automated end-to-end verification tests for PhotoMate AI."""

from __future__ import annotations

import io
import sys
from pathlib import Path

import numpy as np
from fastapi.testclient import TestClient
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.main import app  # noqa: E402
from app.services.image_processor import FILTER_CATALOG  # noqa: E402


def _make_sample_image_bytes() -> bytes:
    img = Image.new("RGB", (480, 360), (42, 34, 68))
    draw = ImageDraw.Draw(img)
    # Warm sunlit gradient block + silhouette subject
    draw.rectangle([0, 0, 240, 360], fill=(180, 140, 110))
    draw.ellipse([180, 70, 300, 190], fill=(235, 198, 175))
    draw.rectangle([155, 190, 325, 355], fill=(120, 82, 190))
    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=92)
    return buf.getvalue()


def run_all_tests() -> None:
    with TestClient(app) as client:
        # 1. Frontend & Health
        r = client.get("/")
        assert r.status_code == 200 and "PhotoMate AI" in r.text

        h = client.get("/api/health").json()
        assert h["status"] == "ok"
        assert "ai" in h

        # 2. Sessions & Chat
        sess_res = client.post("/api/sessions", json={"title": "Test Studio"}).json()
        sid = sess_res["session"]["id"]

        # 3. Invalid Upload Rejection
        bad = client.post(
            "/api/images/upload",
            files={"file": ("malware.txt", b"not an image", "text/plain")},
        )
        assert bad.status_code == 400

        # 4. Valid Upload
        img_bytes = _make_sample_image_bytes()
        up = client.post(
            "/api/images/upload",
            data={"session_id": sid},
            files={"file": ("portrait.jpg", img_bytes, "image/jpeg")},
        )
        assert up.status_code == 200
        up_data = up.json()
        image_id = up_data["id"]
        assert up_data["width"] == 480 and up_data["height"] == 360
        assert "mood" in up_data

        # 5. Photo Analysis + Lighting Doctor
        ana = client.post(f"/api/analyze/{image_id}")
        assert ana.status_code == 200
        ana_data = ana.json()
        assert len(ana_data["pillars"]) == 6
        assert "lighting_doctor" in ana_data
        assert 0 <= ana_data["overall_score"] <= 100

        # 6. One Photo, Five Looks
        looks = client.post(f"/api/five-looks/{image_id}")
        assert looks.status_code == 200
        looks_data = looks.json()["looks"]
        assert len(looks_data) == 5
        for lk in looks_data:
            preview_resp = client.get(lk["preview_url"])
            assert preview_resp.status_code == 200

        # 7. Captions Creator
        caps = client.post(f"/api/captions/{image_id}")
        assert caps.status_code == 200
        assert len(caps.json()["captions"]["short"]) >= 3

        # 8. All 10 Smart Filters actually modify pixels & download works
        orig_arr = np.asarray(Image.open(io.BytesIO(img_bytes)).convert("RGB"), dtype=np.int16)
        last_edited_filename = None
        for f in FILTER_CATALOG:
            res = client.post(
                "/api/filters/apply",
                json={
                    "image_id": image_id,
                    "filter_name": f["id"],
                    "session_id": sid,
                    **f["defaults"],
                },
            )
            assert res.status_code == 200, f"Filter {f['id']} failed"
            fdata = res.json()
            last_edited_filename = fdata["edited_filename"]
            dl = client.get(fdata["download_url"])
            assert dl.status_code == 200
            edited_arr = np.asarray(Image.open(io.BytesIO(dl.content)).convert("RGB"), dtype=np.int16)
            diff = float(np.mean(np.abs(edited_arr - orig_arr)))
            assert diff > 0.5, f"Filter {f['id']} did not modify image pixels"

        # 9. Chat Companion + Session Memory + Creative Director Mode
        chat1 = client.post(
            "/api/chat",
            json={
                "session_id": sid,
                "message": "Analyze my current photo lighting and suggest a filter",
                "mode": "companion",
            },
        )
        assert chat1.status_code == 200
        c1_data = chat1.json()
        assert c1_data["session"]["active_image_id"] == image_id
        assert c1_data["session"]["last_filter"] == FILTER_CATALOG[-1]["id"]
        assert len(c1_data["assistant_message"]["structured"]["cards"]) >= 1

        chat2 = client.post(
            "/api/chat",
            json={
                "session_id": sid,
                "message": "Rooftop lavender sunset shoot",
                "mode": "creative_director",
            },
        )
        assert chat2.status_code == 200
        assert "Creative Director" in chat2.json()["assistant_message"]["structured"]["headline"]

        # 10. Pose Match Assistant
        poses = client.post("/api/poses/match", json={"gender": "girls", "style": "traditional"})
        assert poses.status_code == 200 and poses.json()["count"] >= 1

        # 11. Outfit & Colour Stylist
        stylist = client.post(
            "/api/stylist",
            json={"category": "traditional", "background": "heritage", "skin_undertone": "neutral", "mood": "dreamy"},
        )
        assert stylist.status_code == 200 and len(stylist.json()["colour_palette"]) == 4

        # 12. Photo Idea Generator
        ideas = client.post("/api/ideas", json={"mood_or_occasion": "rainy_day"})
        assert ideas.status_code == 200 and len(ideas.json()["concepts"]) >= 2

        # 13. Challenges & Skill Tracker
        ch = client.post(
            "/api/challenges/complete",
            json={"challenge_id": "ch_shadow", "image_id": image_id, "notes": "Window blind shadow"},
        )
        assert ch.status_code == 200
        assert "ch_shadow" in ch.json()["progress"]["completed_ids"]
        assert any(b["id"] == "badge_shadow" and b["unlocked"] for b in ch.json()["badges"])

        # 14. Journal & Recipes
        rec = client.post(
            "/api/recipes",
            json={"name": "Test Lavender Recipe", "filter_name": "purple_aesthetic", "intensity": 0.9},
        )
        assert rec.status_code == 200
        recipe_id = rec.json()["recipe"]["id"]

        j = client.post(
            "/api/journal",
            json={
                "title": "Test Sunset Frame",
                "caption": "Dusk in lavender hues.",
                "memory_note": "Shot near window.",
                "album_name": "Sunset",
                "edited_filename": last_edited_filename,
            },
        )
        assert j.status_code == 200
        entry_id = j.json()["entry"]["id"]

        j_list = client.get("/api/journal?album=Sunset").json()
        assert any(e["id"] == entry_id for e in j_list["entries"])

        assert client.delete(f"/api/journal/{entry_id}").status_code == 200
        assert client.delete(f"/api/recipes/{recipe_id}").status_code == 200
        assert client.post(f"/api/sessions/{sid}/clear").status_code == 200
        assert client.delete(f"/api/sessions/{sid}").status_code == 200

    print("ALL PHOTOMATE AI VERIFICATION TESTS PASSED!")


if __name__ == "__main__":
    run_all_tests()
