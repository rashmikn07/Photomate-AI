# PhotoMate AI — Personal Photography & Creative Studio

> **Capture Your Mood. Create Your Story.**

PhotoMate AI is a full-stack Python + Web photography companion and creative studio built with **FastAPI**, **OpenCV**, **Pillow**, **MediaPipe (optional)**, and **SQLite**.

---

## Features Built In

- **AI Photography Companion**: Conversational photography mentor with **Session Memory** (remembers your active uploaded photo, last applied filter, and gear), **Creative Director Mode**, **Lighting Doctor**, **Caption & Story Creator**, **Voice Input** (Chrome/Edge Web Speech API), **Image Upload**, and **WebRTC Camera Capture**.
- **Smart Pose Studio & Pose Match Assistant**: Filter poses by gender (Girls/Boys/Unisex), style (Solo, Traditional, Casual, College, Natural Candid, Mirror Selfie), location (Outdoor/Indoor), and posture (Standing/Sitting/Walking/Mirror), complete with vector pose framing guides and camera angle tips.
- **AI Photo Analysis & Lighting Doctor**: Real OpenCV + Pillow computer-vision analysis across **Lighting**, **Background**, **Composition**, **Camera Angle**, **Image Clarity**, and **Colour Balance**, plus **Photo Mood Detector** and **One Photo, Five Looks**.
- **Smart Filter Studio**: 10 real OpenCV/Pillow colour grades (*Natural Look*, *Purple Aesthetic*, *Vintage*, *Cinematic*, *Soft Aesthetic*, *Black & White*, *Warm Tone*, *Cool Tone*, *Portrait Glow*, *Retro*), fine sliders, interactive **Before/After slider**, direct download, and recipe saving.
- **Outfit & Colour Stylist**: Harmonious hex colour palettes, accessory tips, and backdrop coordination for Traditional, Western, College, and Festival shoots.
- **Photo Idea Generator**: 8 mood/occasion packs with pose, lighting, backdrop, camera settings, and editing concepts.
- **Smart Photography Challenges & Skill Tracker**: Daily creative missions, XP across 5 photography skills, and unlockable badges.
- **Personal Photo Journal**: SQLite-backed gallery of saved photos, albums, captions, memories, and reusable editing recipes.

---

## Beginner Setup & Execution Steps

### 1. Open the project folder
```bash
cd photomate
```

### 2. Install Python dependencies
Make sure you have Python 3.10+ installed, then run:
```bash
pip install -r requirements.txt
```

### 3. (Optional) Configure an External AI API Key
PhotoMate AI works **out of the box** without any API key using its **Smart Offline Studio Engine** (OpenCV + Pillow + built-in photography knowledge engine).

If you want cloud multimodal AI responses (Google Gemini or OpenAI):
1. Copy `.env.example` to `.env`:
   ```bash
   copy .env.example .env
   ```
2. Open `.env` and add **either** `GEMINI_API_KEY=...` or `OPENAI_API_KEY=...`.
3. Never commit `.env` or hardcode keys in source files.

### 4. Start PhotoMate AI
Run:
```bash
python run.py
```
This starts the local studio server at `http://127.0.0.1:8000` and automatically opens it in your browser.

---

## Local vs External API Features

| Feature | Works Locally (No API Key) | Enhanced with `GEMINI_API_KEY` / `OPENAI_API_KEY` |
|---|---|---|
| 10 Image Filters & Before/After Slider | Yes (OpenCV + Pillow) | — |
| 6-Pillar Photo Analysis & Lighting Doctor | Yes (OpenCV + Pillow + optional MediaPipe) | — |
| Photo Mood Detector & One Photo Five Looks | Yes (OpenCV + Pillow) | — |
| Smart Pose Studio, Stylist, Ideas, Challenges, Journal | Yes (Python + SQLite) | — |
| AI Photography Companion & Creative Director Chat | Yes (Smart Offline Photography Engine) | Yes (Free-form multimodal vision + custom LLM guidance) |

---

## Run Automated Tests
```bash
python tests/test_photomate.py
```

# Photomate-AI
AI-powered photography chatbot and creative studio
