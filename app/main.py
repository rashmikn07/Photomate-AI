"""FastAPI backend for PhotoMate AI – Your Personal Photography & Creative Studio."""

from __future__ import annotations

import shutil
import uuid
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from PIL import Image, ImageOps

from app import database as db
from app.config import (
    ALLOWED_IMAGE_EXTS,
    EDITED_DIR,
    JOURNAL_DIR,
    MAX_UPLOAD_MB,
    STATIC_DIR,
    UPLOAD_DIR,
)
from app.schemas import (
    ChallengeCompleteRequest,
    ChatRequest,
    FilterApplyRequest,
    IdeaRequest,
    JournalCreateRequest,
    NewSessionRequest,
    PoseMatchRequest,
    RecipeSaveRequest,
    StylistRequest,
)
from app.services.ai_engine import generate_captions_for_mood, get_ai_status, run_chat_turn
from app.services.image_processor import (
    FILTER_CATALOG,
    apply_filter_pipeline,
    detect_photo_mood,
    generate_five_looks,
    load_rgb_image,
    save_rgb_image,
)
from app.services.photo_analyzer import analyze_photograph, get_pose_engine_status
from app.services.pose_library import match_poses
from app.services.studio_data import (
    DAILY_CHALLENGES,
    PHOTO_IDEA_PACKS,
    build_stylist_recommendation,
    get_daily_challenge_bundle,
)

app = FastAPI(title="PhotoMate AI", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def _on_startup() -> None:
    db.init_db()
    if not db.list_chat_sessions():
        db.create_chat_session("Studio Session ✨")


app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")
app.mount("/media/uploads", StaticFiles(directory=str(UPLOAD_DIR)), name="media_uploads")
app.mount("/media/edited", StaticFiles(directory=str(EDITED_DIR)), name="media_edited")
app.mount("/media/journal", StaticFiles(directory=str(JOURNAL_DIR)), name="media_journal")


@app.get("/", response_class=HTMLResponse)
def serve_index() -> HTMLResponse:
    index_path = STATIC_DIR / "index.html"
    if not index_path.is_file():
        raise HTTPException(status_code=500, detail="Frontend index.html is missing.")
    return HTMLResponse(content=index_path.read_text(encoding="utf-8"))


@app.get("/api/health")
def api_health() -> dict:
    return {
        "status": "ok",
        "app": "PhotoMate AI",
        "ai": get_ai_status(),
        "pose_engine": get_pose_engine_status(),
    }


# ---------------- Image Upload & Processing ----------------

@app.post("/api/images/upload")
async def upload_image(
    file: UploadFile = File(...),
    session_id: Optional[str] = Form(default=None),
) -> dict:
    orig_name = file.filename or "capture.jpg"
    ext = Path(orig_name).suffix.lower() or ".jpg"
    if ext not in ALLOWED_IMAGE_EXTS:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported image format '{ext}'. Please upload JPG, PNG, WEBP, or BMP.",
        )

    raw_bytes = await file.read()
    if not raw_bytes:
        raise HTTPException(status_code=400, detail="Uploaded image file is empty.")
    if len(raw_bytes) > MAX_UPLOAD_MB * 1024 * 1024:
        raise HTTPException(status_code=400, detail=f"Image exceeds {MAX_UPLOAD_MB} MB limit.")

    image_id = str(uuid.uuid4())
    safe_ext = ".png" if ext == ".png" else ".jpg"
    filename = f"{image_id}{safe_ext}"
    dest = UPLOAD_DIR / filename

    try:
        from io import BytesIO

        with Image.open(BytesIO(raw_bytes)) as img:
            img = ImageOps.exif_transpose(img).convert("RGB")
            if max(img.size) > 2000:
                img.thumbnail((2000, 2000), Image.Resampling.LANCZOS)
            width, height = img.size
            img.save(dest, quality=94)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Could not read image file: {exc}") from exc

    rgb = load_rgb_image(dest, max_dim=800)
    mood_info = detect_photo_mood(rgb)
    record = db.save_uploaded_image_record(
        image_id=image_id,
        filename=filename,
        original_name=orig_name,
        width=width,
        height=height,
        mood_tag=mood_info["mood"],
    )

    if session_id and db.get_chat_session(session_id):
        db.update_session_memory(session_id, active_image_id=image_id)

    return {
        **record,
        "url": f"/media/uploads/{filename}",
        "mood": mood_info,
    }


@app.get("/api/images")
def get_recent_images() -> dict:
    items = db.list_uploaded_images(limit=24)
    for item in items:
        item["url"] = f"/media/uploads/{item['filename']}"
    return {"images": items}


@app.post("/api/analyze/{image_id}")
def analyze_image_endpoint(image_id: str) -> dict:
    rec = db.get_uploaded_image(image_id)
    if not rec:
        raise HTTPException(status_code=404, detail="Uploaded image not found.")
    img_path = UPLOAD_DIR / rec["filename"]
    if not img_path.is_file():
        raise HTTPException(status_code=404, detail="Image file missing on disk.")

    result = analyze_photograph(img_path)
    db.update_uploaded_image_mood(image_id, result["mood"]["mood"])
    db.award_skill_xp("Lighting", 8)
    db.award_skill_xp("Composition", 8)
    result["image_url"] = f"/media/uploads/{rec['filename']}"
    result["image_id"] = image_id
    return result


@app.post("/api/five-looks/{image_id}")
def five_looks_endpoint(image_id: str) -> dict:
    rec = db.get_uploaded_image(image_id)
    if not rec:
        raise HTTPException(status_code=404, detail="Uploaded image not found.")
    img_path = UPLOAD_DIR / rec["filename"]
    if not img_path.is_file():
        raise HTTPException(status_code=404, detail="Image file missing on disk.")

    rgb = load_rgb_image(img_path, max_dim=1200)
    looks = generate_five_looks(rgb, image_id)
    return {"image_id": image_id, "looks": looks}


@app.post("/api/captions/{image_id}")
def captions_endpoint(image_id: str, context: str = "") -> dict:
    rec = db.get_uploaded_image(image_id)
    if not rec:
        raise HTTPException(status_code=404, detail="Uploaded image not found.")
    img_path = UPLOAD_DIR / rec["filename"]
    rgb = load_rgb_image(img_path, max_dim=600)
    mood_info = detect_photo_mood(rgb)
    captions = generate_captions_for_mood(mood_info["mood"], context)
    return {"mood": mood_info, "captions": captions}


# ---------------- Smart Filter Studio ----------------

@app.get("/api/filters")
def get_filters() -> dict:
    return {"filters": FILTER_CATALOG}


@app.post("/api/filters/apply")
def apply_filter_endpoint(payload: FilterApplyRequest) -> dict:
    rec = db.get_uploaded_image(payload.image_id)
    if not rec:
        raise HTTPException(status_code=404, detail="Image not found. Upload or capture a photo first.")
    img_path = UPLOAD_DIR / rec["filename"]
    if not img_path.is_file():
        raise HTTPException(status_code=404, detail="Source image file missing on disk.")

    rgb = load_rgb_image(img_path, max_dim=1800)
    processed = apply_filter_pipeline(
        rgb,
        filter_name=payload.filter_name,
        intensity=payload.intensity,
        exposure=payload.exposure,
        contrast=payload.contrast,
        warmth=payload.warmth,
        vignette=payload.vignette,
        fade=payload.fade,
    )
    out_filename = f"edit_{payload.image_id[:8]}_{payload.filter_name}_{uuid.uuid4().hex[:6]}.jpg"
    save_rgb_image(processed, EDITED_DIR / out_filename, quality=93)

    if payload.session_id and db.get_chat_session(payload.session_id):
        db.update_session_memory(
            payload.session_id,
            active_image_id=payload.image_id,
            last_filter=payload.filter_name,
        )
    db.award_skill_xp("Editing", 5)

    return {
        "image_id": payload.image_id,
        "original_url": f"/media/uploads/{rec['filename']}",
        "edited_url": f"/media/edited/{out_filename}",
        "edited_filename": out_filename,
        "download_url": f"/api/filters/download/{out_filename}",
        "applied_params": payload.model_dump(),
    }


@app.get("/api/filters/download/{filename}")
def download_edited_image(filename: str) -> FileResponse:
    safe_name = Path(filename).name
    target = EDITED_DIR / safe_name
    if not target.is_file():
        raise HTTPException(status_code=404, detail="Edited photo not found.")
    return FileResponse(path=target, media_type="image/jpeg", filename=f"photomate_{safe_name}")


# ---------------- Chat & Session Memory ----------------

@app.get("/api/sessions")
def list_sessions() -> dict:
    sessions = db.list_chat_sessions()
    if not sessions:
        sessions = [db.create_chat_session("Studio Session ✨")]
    return {"sessions": sessions}


@app.post("/api/sessions")
def create_session(payload: NewSessionRequest) -> dict:
    return {"session": db.create_chat_session(payload.title.strip() or "New Studio Session")}


@app.get("/api/sessions/{session_id}")
def get_session_detail(session_id: str) -> dict:
    session = db.get_chat_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Chat session not found.")
    messages = db.get_chat_messages(session_id)
    active_image = None
    if session.get("active_image_id"):
        img = db.get_uploaded_image(session["active_image_id"])
        if img:
            active_image = {**img, "url": f"/media/uploads/{img['filename']}"}
    return {"session": session, "messages": messages, "active_image": active_image}


@app.post("/api/sessions/{session_id}/clear")
def clear_session(session_id: str) -> dict:
    if not db.get_chat_session(session_id):
        raise HTTPException(status_code=404, detail="Chat session not found.")
    db.clear_chat_messages(session_id)
    return {"status": "cleared"}


@app.delete("/api/sessions/{session_id}")
def delete_session(session_id: str) -> dict:
    if not db.get_chat_session(session_id):
        raise HTTPException(status_code=404, detail="Chat session not found.")
    db.delete_chat_session(session_id)
    return {"status": "deleted"}


@app.post("/api/chat")
def chat_endpoint(payload: ChatRequest) -> dict:
    session = db.get_chat_session(payload.session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Chat session not found.")

    if payload.image_id or payload.camera_gear:
        db.update_session_memory(
            payload.session_id,
            active_image_id=payload.image_id,
            camera_gear=payload.camera_gear,
        )
        session = db.get_chat_session(payload.session_id) or session

    history = db.get_chat_messages(payload.session_id)
    user_msg = db.add_chat_message(
        payload.session_id,
        "user",
        payload.message.strip(),
        image_id=payload.image_id,
    )

    # Auto-title first user prompt
    if len(history) == 0 and session.get("title", "").startswith(("New Studio", "Studio Session")):
        short_title = payload.message.strip()[:38]
        if len(payload.message.strip()) > 38:
            short_title += "…"
        db.update_session_memory(payload.session_id, title=short_title)

    structured = run_chat_turn(
        session=session,
        history=history,
        message=payload.message.strip(),
        mode=payload.mode,
        image_id=payload.image_id,
    )

    assistant_msg = db.add_chat_message(
        payload.session_id,
        "assistant",
        structured.get("reply", ""),
        structured_json=structured,
        image_id=structured.get("active_image_id"),
    )

    return {
        "user_message": user_msg,
        "assistant_message": assistant_msg,
        "session": db.get_chat_session(payload.session_id),
    }


# ---------------- Pose Studio, Stylist, Ideas, Challenges & Journal ----------------

@app.post("/api/poses/match")
def pose_match_endpoint(payload: PoseMatchRequest) -> dict:
    poses = match_poses(
        gender=payload.gender,
        style=payload.style,
        location=payload.location,
        occasion=payload.occasion,
        posture=payload.posture,
        query=payload.query,
    )
    return {"poses": poses, "count": len(poses)}


@app.post("/api/stylist")
def stylist_endpoint(payload: StylistRequest) -> dict:
    rec = build_stylist_recommendation(
        category=payload.category,
        occasion=payload.occasion,
        background=payload.background,
        skin_undertone=payload.skin_undertone,
        mood=payload.mood,
    )
    return rec


@app.get("/api/ideas")
def list_idea_packs() -> dict:
    packs = [{"id": k, "label": v["label"], "tagline": v["tagline"]} for k, v in PHOTO_IDEA_PACKS.items()]
    return {"packs": packs, "default": PHOTO_IDEA_PACKS["dreamy_aesthetic"]}


@app.post("/api/ideas")
def generate_ideas(payload: IdeaRequest) -> dict:
    pack = PHOTO_IDEA_PACKS.get(payload.mood_or_occasion, PHOTO_IDEA_PACKS["dreamy_aesthetic"])
    return {
        "mood_or_occasion": payload.mood_or_occasion,
        "subject": payload.subject,
        "gear": payload.gear,
        **pack,
    }


@app.get("/api/challenges")
def get_challenges() -> dict:
    progress = db.get_challenge_progress()
    return get_daily_challenge_bundle(progress)


@app.post("/api/challenges/complete")
def complete_challenge(payload: ChallengeCompleteRequest) -> dict:
    challenge = next((c for c in DAILY_CHALLENGES if c["id"] == payload.challenge_id), None)
    if not challenge:
        raise HTTPException(status_code=404, detail="Challenge not found.")

    saved_img_url = ""
    if payload.image_id:
        rec = db.get_uploaded_image(payload.image_id)
        if rec:
            saved_img_url = f"/media/uploads/{rec['filename']}"

    completion = db.record_challenge_completion(
        challenge_id=challenge["id"],
        skill_name=challenge["skill"],
        notes=payload.notes.strip(),
        image_path=saved_img_url,
        xp_awarded=challenge["xp"],
    )
    bundle = get_daily_challenge_bundle(db.get_challenge_progress())
    return {"completion": completion, **bundle}


@app.get("/api/journal")
def get_journal(album: Optional[str] = None) -> dict:
    return {
        "entries": db.list_journal_entries(album),
        "albums": db.list_albums(),
        "recipes": db.list_editing_recipes(),
        "progress": db.get_challenge_progress(),
    }


@app.post("/api/journal")
def add_journal_entry(payload: JournalCreateRequest) -> dict:
    journal_rel_url = ""
    source_path: Optional[Path] = None
    if payload.edited_filename:
        cand = EDITED_DIR / Path(payload.edited_filename).name
        if cand.is_file():
            source_path = cand
    elif payload.image_id:
        rec = db.get_uploaded_image(payload.image_id)
        if rec:
            cand = UPLOAD_DIR / rec["filename"]
            if cand.is_file():
                source_path = cand

    if source_path:
        dest_name = f"journal_{uuid.uuid4().hex[:10]}{source_path.suffix}"
        shutil.copy2(source_path, JOURNAL_DIR / dest_name)
        journal_rel_url = f"/media/journal/{dest_name}"

    entry = db.create_journal_entry(
        title=payload.title.strip(),
        caption=payload.caption.strip(),
        memory_note=payload.memory_note.strip(),
        album_name=payload.album_name.strip() or "Favorites",
        image_path=journal_rel_url,
        recipe_json=payload.recipe_json,
        mood_tag=payload.mood_tag.strip(),
    )
    return {"entry": entry}


@app.delete("/api/journal/{entry_id}")
def delete_journal(entry_id: str) -> dict:
    if not db.delete_journal_entry(entry_id):
        raise HTTPException(status_code=404, detail="Journal entry not found.")
    return {"status": "deleted"}


@app.get("/api/recipes")
def get_recipes() -> dict:
    return {"recipes": db.list_editing_recipes()}


@app.post("/api/recipes")
def save_recipe(payload: RecipeSaveRequest) -> dict:
    recipe = db.save_editing_recipe(
        name=payload.name.strip(),
        filter_name=payload.filter_name,
        intensity=payload.intensity,
        exposure=payload.exposure,
        contrast=payload.contrast,
        warmth=payload.warmth,
        vignette=payload.vignette,
        fade=payload.fade,
        notes=payload.notes.strip(),
    )
    return {"recipe": recipe}


@app.delete("/api/recipes/{recipe_id}")
def delete_recipe(recipe_id: str) -> dict:
    if not db.delete_editing_recipe(recipe_id):
        raise HTTPException(status_code=404, detail="Recipe not found.")
    return {"status": "deleted"}
