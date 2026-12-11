"""AI Photography Companion, Creative Director, Lighting Doctor & Caption Engine.

Uses Gemini (google-genai) or OpenAI if API keys are set in environment variables,
and falls back cleanly to a domain-specialized Photography Intelligence Engine when offline.
"""

from __future__ import annotations

import base64
import json
from pathlib import Path
from typing import Any, Optional

from app.config import GEMINI_API_KEY, GEMINI_MODEL, OPENAI_API_KEY, OPENAI_MODEL, UPLOAD_DIR
from app.database import get_uploaded_image
from app.services.photo_analyzer import analyze_photograph

SYSTEM_PROMPT = """You are PhotoMate AI — "Your Personal Photography & Creative Studio" (tagline: "Capture Your Mood. Create Your Story.").
You are NOT a generic chatbot. You are an inspiring, warm, practical photography mentor, creative director, lighting doctor, and stylist.

Always respond in JSON matching this schema:
{
  "headline": "Short evocative title (4-8 words)",
  "reply": "Warm, concise photography mentor response (2-4 sentences)",
  "cards": [
    {"title": "Camera & Settings", "items": ["...", "..."]},
    {"title": "Lighting & Angle", "items": ["...", "..."]},
    {"title": "Pose & Styling", "items": ["...", "..."]}
  ],
  "quick_action": {"label": "Optional studio action", "tab": "poses|filters|analysis|stylist|ideas|challenges", "filter_name": "optional_filter_id"},
  "follow_ups": ["Short next prompt 1", "Short next prompt 2"]
}
Remember the user's active photo session context when provided."""


def get_ai_status() -> dict[str, Any]:
    if GEMINI_API_KEY:
        return {
            "mode": "cloud_gemini",
            "provider": "Google Gemini",
            "model": GEMINI_MODEL,
            "connected": True,
            "message": f"Connected to Gemini ({GEMINI_MODEL}) with local OpenCV vision backup.",
        }
    if OPENAI_API_KEY:
        return {
            "mode": "cloud_openai",
            "provider": "OpenAI",
            "model": OPENAI_MODEL,
            "connected": True,
            "message": f"Connected to OpenAI ({OPENAI_MODEL}) with local OpenCV vision backup.",
        }
    return {
        "mode": "smart_offline",
        "provider": "PhotoMate Local Studio Engine",
        "model": "OpenCV + Pillow + Photography Knowledge Engine",
        "connected": False,
        "message": "Running in Smart Offline Studio Mode (no external API key set in .env). Image analysis, filters, poses, styling, and studio advice work locally!",
    }


def _safe_parse_json(text: str) -> Optional[dict[str, Any]]:
    cleaned = text.strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.split("\n", 1)[-1]
        if cleaned.endswith("```"):
            cleaned = cleaned.rsplit("```", 1)[0]
    try:
        data = json.loads(cleaned.strip())
        if isinstance(data, dict) and "reply" in data:
            return data
    except Exception:
        pass
    return None


def _build_session_context_text(session: dict[str, Any], analysis: Optional[dict[str, Any]]) -> str:
    parts = [f"Session title: {session.get('title')}"]
    if session.get("camera_gear"):
        parts.append(f"User's gear: {session['camera_gear']}")
    if session.get("last_filter"):
        parts.append(f"Last filter used in this editing session: {session['last_filter']}")
    if analysis:
        parts.append(
            f"Active photo metrics: Score {analysis['overall_score']}/100, Mood '{analysis['mood']['mood']}', "
            f"Lighting: {analysis['pillars'][0]['status']}, Clarity: {analysis['pillars'][4]['status']}, "
            f"Colour: {analysis['pillars'][5]['status']}."
        )
    if session.get("context_summary"):
        parts.append(f"Previous context: {session['context_summary']}")
    return "\n".join(parts)


def _call_gemini(
    prompt: str,
    history: list[dict[str, Any]],
    image_path: Optional[Path],
) -> Optional[dict[str, Any]]:
    if not GEMINI_API_KEY:
        return None
    try:
        from google import genai
        from google.genai import types

        client = genai.Client(api_key=GEMINI_API_KEY)
        contents: list[Any] = [SYSTEM_PROMPT]
        for msg in history[-6:]:
            role = "User" if msg["role"] == "user" else "PhotoMate"
            contents.append(f"{role}: {msg['content']}")
        contents.append(prompt)

        if image_path and image_path.is_file():
            mime = "image/png" if image_path.suffix.lower() == ".png" else "image/jpeg"
            contents.append(types.Part.from_bytes(data=image_path.read_bytes(), mime_type=mime))

        resp = client.models.generate_content(
            model=GEMINI_MODEL,
            contents=contents,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                temperature=0.7,
            ),
        )
        return _safe_parse_json(resp.text or "")
    except Exception:
        return None


def _call_openai(
    prompt: str,
    history: list[dict[str, Any]],
    image_path: Optional[Path],
) -> Optional[dict[str, Any]]:
    if not OPENAI_API_KEY:
        return None
    try:
        from openai import OpenAI

        client = OpenAI(api_key=OPENAI_API_KEY)
        messages: list[dict[str, Any]] = [{"role": "system", "content": SYSTEM_PROMPT}]
        for msg in history[-6:]:
            messages.append({"role": msg["role"], "content": msg["content"]})

        user_content: Any
        if image_path and image_path.is_file():
            b64 = base64.b64encode(image_path.read_bytes()).decode("utf-8")
            mime = "image/png" if image_path.suffix.lower() == ".png" else "image/jpeg"
            user_content = [
                {"type": "text", "text": prompt},
                {"type": "image_url", "image_url": {"url": f"data:{mime};base64,{b64}"}},
            ]
        else:
            user_content = prompt
        messages.append({"role": "user", "content": user_content})

        resp = client.chat.completions.create(
            model=OPENAI_MODEL,
            messages=messages,
            response_format={"type": "json_object"},
            temperature=0.7,
        )
        return _safe_parse_json(resp.choices[0].message.content or "")
    except Exception:
        return None


def _smart_offline_reply(
    *,
    message: str,
    mode: str,
    session: dict[str, Any],
    analysis: Optional[dict[str, Any]],
) -> dict[str, Any]:
    """Rich, photography-specific structured studio guidance when no external LLM key is active."""
    text = message.lower().strip()
    gear = session.get("camera_gear") or "Smartphone / Mirrorless"
    last_filter = session.get("last_filter")

    # 1. Creative Director Mode
    if mode == "creative_director" or any(k in text for k in ("photoshoot", "creative director", "plan a shoot", "shoot plan", "concept")):
        theme = message.strip().rstrip("?!.")
        return {
            "headline": f"Creative Director Blueprint: {theme[:38]}",
            "reply": (
                f"Let's turn \"{theme}\" into a cohesive editorial shoot for your {gear}. "
                "Follow this 3-part studio blueprint—each element is tuned to work together on camera."
            ),
            "cards": [
                {
                    "title": "Scene, Lighting & Backdrop",
                    "items": [
                        "Shoot 45 minutes before sunset or beside a large diffused window for wrap-around skin light.",
                        "Choose a clean backdrop with 2–3 steps of depth behind your subject so foreground pops.",
                        "Angle your subject 45° to the light source for natural cheek definition.",
                    ],
                },
                {
                    "title": "Poses & Camera Angles",
                    "items": [
                        "Frame 1 (Hero): Over-the-shoulder glance at eye-level (2x portrait zoom).",
                        "Frame 2 (Motion): Slow mid-stride walk shot from slightly below chest height.",
                        "Frame 3 (Detail): Tight hands/accessory or candid laugh crop with 12% headroom.",
                    ],
                },
                {
                    "title": "Styling & Colour Grade",
                    "items": [
                        "Pair soft lavender, ivory, or deep plum solids—avoid busy micro-patterns.",
                        "Grade in Filter Studio with Purple Aesthetic or Soft Aesthetic at 90% intensity.",
                    ],
                },
            ],
            "quick_action": {"label": "Open Smart Pose Studio", "tab": "poses"},
            "follow_ups": [
                "Suggest 3 poses for this exact shoot",
                "What outfit colours match a sunset garden?",
                "Give me captions for this photoshoot",
            ],
        }

    # 2. Active photo analysis or Lighting Doctor or Caption Creator
    if analysis and (
        mode in ("lighting_doctor", "caption_creator")
        or any(k in text for k in ("analyze", "photo", "lighting", "fix", "edit", "filter", "caption", "mood", "current"))
    ):
        mood = analysis["mood"]
        doc = analysis["lighting_doctor"]
        rec_filter = mood["recommended_filters"][0]

        if mode == "caption_creator" or "caption" in text or "story" in text:
            captions = generate_captions_for_mood(mood["mood"], message)
            return {
                "headline": f"Captions & Stories • {mood['mood']}",
                "reply": f"Based on your active photo's '{mood['mood']}' atmosphere, here are original captions tailored to the frame.",
                "cards": [
                    {"title": "Short Aesthetic Captions", "items": captions["short"]},
                    {"title": "Storytelling Micro-Captions", "items": captions["story"]},
                ],
                "quick_action": {"label": "Save to Photo Journal", "tab": "journal"},
                "follow_ups": [
                    "Try One Photo, Five Looks on this image",
                    "How can I improve the lighting in this photo?",
                ],
            }

        return {
            "headline": f"Studio Feedback • Score {analysis['overall_score']}/100",
            "reply": (
                f"I reviewed your active photo ({analysis['dimensions']['width']}×{analysis['dimensions']['height']})! "
                f"Its visual mood reads as **{mood['mood']}**."
                + (f" (Remembering your last edit: {last_filter.replace('_', ' ').title()}.)" if last_filter else "")
            ),
            "cards": [
                {
                    "title": "Lighting Doctor Diagnosis",
                    "items": [doc["diagnosis"], *doc["practical_fixes"][:2]],
                },
                {
                    "title": "Composition & Clarity Check",
                    "items": [
                        f"{analysis['pillars'][2]['title']}: {analysis['pillars'][2]['suggestion']}",
                        f"{analysis['pillars'][4]['title']}: {analysis['pillars'][4]['status']} — {analysis['pillars'][4]['suggestion']}",
                    ],
                },
                {
                    "title": "Recommended Next Edit",
                    "items": [
                        f"Try '{rec_filter.replace('_', ' ').title()}' in Filter Studio ({mood['vibe_summary']})",
                        doc["recommended_camera_settings"],
                    ],
                },
            ],
            "quick_action": {
                "label": f"Apply {rec_filter.replace('_', ' ').title()}",
                "tab": "filters",
                "filter_name": rec_filter,
            },
            "follow_ups": [
                "Write captions matching this photo's mood",
                "Show me 5 different looks for this photo",
                "Which pose suits this lighting best?",
            ],
        }

    # 3. Pose questions
    if any(k in text for k in ("pose", "hand", "stand", "sit", "selfie", "mirror", "candid", "girl", "boy", "college")):
        return {
            "headline": "Pose & Framing Direction",
            "reply": "Great posing is all about creating natural angles in your joints and giving your hands a subtle purpose.",
            "cards": [
                {
                    "title": "3 Instant Posing Rules",
                    "items": [
                        "Angle your torso 35–45° away from the lens instead of standing flat-on.",
                        "Keep a tiny gap between your arms and waist so your silhouette stays crisp.",
                        "Give hands a job: lightly touch hair/earring, hold a sleeve cuff, coffee cup, or pocket edge.",
                    ],
                },
                {
                    "title": "Camera Angle & Settings",
                    "items": [
                        "Use 2x portrait zoom (50mm–85mm equivalent) to prevent wide-angle facial distortion.",
                        "Keep lens at eye-level for intimate portraits, or waist-level for confident full-length shots.",
                    ],
                },
            ],
            "quick_action": {"label": "Browse Smart Pose Studio", "tab": "poses"},
            "follow_ups": [
                "Recommend traditional poses for girls",
                "Recommend college outdoor poses for boys",
                "How do I take a clean mirror selfie?",
            ],
        }

    # 4. Outfit / Colour questions
    if any(k in text for k in ("outfit", "wear", "dress", "colour", "color", "kurta", "saree", "western", "accessory", "style")):
        return {
            "headline": "Outfit & Colour Coordination",
            "reply": "On camera, colour harmony between your outfit and your backdrop matters even more than trends.",
            "cards": [
                {
                    "title": "High-Impact Camera Palettes",
                    "items": [
                        "Against green gardens: Soft Lavender (#C8B6FF), Ivory Cream, or Terracotta.",
                        "Against sandstone/heritage walls: Deep Plum (#4C1D95), Emerald, or Pearl White.",
                        "Against urban night / café wood: Charcoal Black, Oatmeal, or Lilac Mist.",
                    ],
                },
                {
                    "title": "Photogenic Details",
                    "items": [
                        "Choose matte, textured fabrics (linen, cotton, silk, knit) over shiny synthetic glare.",
                        "Add one light-catching accessory near the face—jhumkas, hoops, or sleek frames.",
                    ],
                },
            ],
            "quick_action": {"label": "Open Outfit & Colour Stylist", "tab": "stylist"},
            "follow_ups": [
                "Style a traditional outfit for golden hour",
                "College outfit colour ideas for warm café",
            ],
        }

    # 5. Camera settings / lighting / composition questions
    if any(k in text for k in ("setting", "iso", "shutter", "aperture", "blur", "bokeh", "night", "low light", "sunset", "golden hour", "angle", "rule of thirds")):
        return {
            "headline": "Camera Settings & Light Mastery",
            "reply": f"Here is a practical studio cheat-sheet tailored for {gear}" + (f" (remembering your last edit: {last_filter})" if last_filter else "") + ".",
            "cards": [
                {
                    "title": "Quick Exposure Recipes",
                    "items": [
                        "Golden Hour Portrait: f/1.8–f/2.8, 1/250s, ISO 100–200 (Smartphone: 2x lens, tap face, -0.3 EV).",
                        "Moving / Walking Candid: 1/500s+, burst mode on, continuous AF.",
                        "Cozy Night / Indoor: f/1.8, 1/80s–1/125s, ISO 800–1600, brace elbows steady.",
                    ],
                },
                {
                    "title": "Composition & Light Check",
                    "items": [
                        "Place the subject's closer eye along the upper rule-of-thirds line.",
                        "Avoid overhead midday light; turn toward open sky or a bright wall reflector.",
                    ],
                },
            ],
            "quick_action": {"label": "Analyze a Photo Now", "tab": "analysis"},
            "follow_ups": [
                "How do I fix harsh shadows on my face?",
                "Give me rainy-day photography ideas",
            ],
        }

    # 6. General photography companion greeting / idea prompt
    return {
        "headline": "PhotoMate Studio Companion",
        "reply": (
            "I'm tuned in to your creative vision! Tell me what you're shooting today—or upload/capture a photo so I can inspect its lighting, mood, pose, and colour balance."
            + (f" (Active session filter: {last_filter.replace('_', ' ').title()}.)" if last_filter else "")
        ),
        "cards": [
            {
                "title": "Ways We Can Create Together",
                "items": [
                    "Upload a photo for real 6-pillar analysis, Lighting Doctor tips, and One Photo, Five Looks.",
                    "Ask me to act as your Creative Director for a complete photoshoot blueprint.",
                    "Explore 10 custom filters, daily challenges, and pose illustrations in the sidebar.",
                ],
            }
        ],
        "quick_action": {"label": "Generate Photo Ideas", "tab": "ideas"},
        "follow_ups": [
            "Plan a dreamy sunset rooftop photoshoot",
            "Suggest solo college poses",
            "How do I get crisp portrait bokeh on a phone?",
        ],
    }


def generate_captions_for_mood(mood_name: str, context_hint: str = "") -> dict[str, list[str]]:
    """Caption & Story Creator: original mood-matched captions and micro-stories."""
    m = mood_name.lower()
    if "golden" in m or "warm" in m:
        short = [
            "Chasing the last warm minutes of daylight.",
            "Amber light, quiet heart.",
            "Wrapped in golden hour and soft memories.",
        ]
        story = [
            "Some evenings slow down just enough for the sun to paint everything in honey and nostalgia.",
            "Standing where the light softens—no rush, just warmth and a frame worth keeping.",
        ]
    elif "noir" in m or "moody" in m or "shadow" in m:
        short = [
            "Speaking softly in light and shadow.",
            "Where the quiet corners hold the story.",
            "After-hours frame, unfiltered mood.",
        ]
        story = [
            "Even in deep shadow, a single edge of light is enough to reveal the whole mood.",
            "Built from contrast, stillness, and the calm between busy frames.",
        ]
    elif "lavender" in m or "twilight" in m or "cool" in m:
        short = [
            "Dusk in lavender hues.",
            "Between twilight blue and soft violet.",
            "Captured in my purple-hour state of mind.",
        ]
        story = [
            "Twilight turns ordinary streets into velvet—cool air, soft lavender skies, and quiet focus.",
            "A frame tinted like a late-evening daydream you don't want to wake up from.",
        ]
    elif "pastel" in m or "airy" in m:
        short = [
            "Soft light, lighter mind.",
            "Breathing room in pastel tones.",
            "Gentle mornings framed simply.",
        ]
        story = [
            "Nothing forced—just window breeze, airy highlights, and a calm moment captured cleanly.",
            "Minimal clutter, soft edges, and space for the memory to breathe.",
        ]
    else:
        short = [
            "Captured my mood, created my story.",
            "Frames I'll want to remember years from now.",
            "Natural light and an honest moment.",
        ]
        story = [
            "Every photograph holds two things: what stood before the lens, and how the moment felt.",
            "Simple framing, true colours, and a small piece of today saved forever.",
        ]

    if context_hint and len(context_hint.strip()) > 3 and "caption" not in context_hint.lower():
        story.append(f"{context_hint.strip().capitalize()} — frozen in the exact light of this moment.")

    return {"short": short, "story": story}


def run_chat_turn(
    *,
    session: dict[str, Any],
    history: list[dict[str, Any]],
    message: str,
    mode: str = "companion",
    image_id: Optional[str] = None,
) -> dict[str, Any]:
    """Generate a structured PhotoMate AI response using Gemini/OpenAI or Smart Offline Engine."""
    effective_image_id = image_id or session.get("active_image_id")
    image_path: Optional[Path] = None
    analysis: Optional[dict[str, Any]] = None

    if effective_image_id:
        img_rec = get_uploaded_image(effective_image_id)
        if img_rec:
            candidate = UPLOAD_DIR / img_rec["filename"]
            if candidate.is_file():
                image_path = candidate
                analysis = analyze_photograph(candidate)

    context_block = _build_session_context_text(session, analysis)
    full_prompt = (
        f"[Mode: {mode}]\n"
        f"[Session Memory]\n{context_block}\n\n"
        f"[User Request]\n{message}\n"
        "Respond strictly in valid JSON following the studio schema."
    )

    ai_json = _call_gemini(full_prompt, history, image_path) or _call_openai(
        full_prompt, history, image_path
    )
    source = "ai_api"
    if not ai_json:
        ai_json = _smart_offline_reply(
            message=message,
            mode=mode,
            session=session,
            analysis=analysis,
        )
        source = "smart_offline"

    ai_json["engine_source"] = source
    ai_json["active_image_id"] = effective_image_id
    return ai_json
