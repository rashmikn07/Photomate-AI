"""OpenCV + Pillow image processing, 10 artistic filters, Mood Detector & One Photo Five Looks."""

from __future__ import annotations

import uuid
from pathlib import Path
from typing import Any

import cv2
import numpy as np
from PIL import Image, ImageOps

from app.config import EDITED_DIR

FILTER_CATALOG: list[dict[str, Any]] = [
    {
        "id": "natural_look",
        "name": "Natural Look",
        "tagline": "Crisp auto-balanced clarity & true-to-life skin tones",
        "swatch": ["#e9e4f5", "#c8b6ff"],
        "defaults": {"intensity": 0.85, "exposure": 2, "contrast": 6, "warmth": 2, "vignette": 0.05, "fade": 0.0},
    },
    {
        "id": "purple_aesthetic",
        "name": "Purple Aesthetic",
        "tagline": "Signature lavender highlights & deep plum studio shadows",
        "swatch": ["#c8b6ff", "#5b21b6"],
        "defaults": {"intensity": 1.0, "exposure": 2, "contrast": 10, "warmth": -6, "vignette": 0.22, "fade": 0.12},
    },
    {
        "id": "vintage",
        "name": "Vintage",
        "tagline": "Warm faded film curve with gentle sepia-amber grain",
        "swatch": ["#d6b88d", "#6d5238"],
        "defaults": {"intensity": 1.0, "exposure": 0, "contrast": -4, "warmth": 14, "vignette": 0.25, "fade": 0.28},
    },
    {
        "id": "cinematic",
        "name": "Cinematic",
        "tagline": "Teal-amber split toning with dramatic contrast",
        "swatch": ["#2b5876", "#d99b52"],
        "defaults": {"intensity": 1.0, "exposure": -2, "contrast": 16, "warmth": 6, "vignette": 0.30, "fade": 0.05},
    },
    {
        "id": "soft_aesthetic",
        "name": "Soft Aesthetic",
        "tagline": "Airy pastel glow, lifted shadows & dreamy bloom",
        "swatch": ["#f3e8ff", "#d8b4fe"],
        "defaults": {"intensity": 0.95, "exposure": 8, "contrast": -8, "warmth": 4, "vignette": 0.08, "fade": 0.22},
    },
    {
        "id": "black_and_white",
        "name": "Black & White",
        "tagline": "Editorial monochrome with silver-halide contrast",
        "swatch": ["#f8fafc", "#0f172a"],
        "defaults": {"intensity": 1.0, "exposure": 0, "contrast": 18, "warmth": 0, "vignette": 0.24, "fade": 0.06},
    },
    {
        "id": "warm_tone",
        "name": "Warm Tone",
        "tagline": "Golden-hour sunshine & radiant amber skin warmth",
        "swatch": ["#fbbf24", "#b45309"],
        "defaults": {"intensity": 1.0, "exposure": 4, "contrast": 6, "warmth": 22, "vignette": 0.12, "fade": 0.04},
    },
    {
        "id": "cool_tone",
        "name": "Cool Tone",
        "tagline": "Crisp twilight slate blues & clean airy whites",
        "swatch": ["#bae6fd", "#312e81"],
        "defaults": {"intensity": 1.0, "exposure": 2, "contrast": 8, "warmth": -22, "vignette": 0.14, "fade": 0.05},
    },
    {
        "id": "portrait_glow",
        "name": "Portrait Glow",
        "tagline": "Radiant skin-softening bloom & gentle peach luminance",
        "swatch": ["#fde4cf", "#a855f7"],
        "defaults": {"intensity": 0.95, "exposure": 6, "contrast": 4, "warmth": 10, "vignette": 0.15, "fade": 0.08},
    },
    {
        "id": "retro",
        "name": "Retro",
        "tagline": "90s analog print vibe with matte blacks & nostalgia",
        "swatch": ["#f472b6", "#4c1d95"],
        "defaults": {"intensity": 1.0, "exposure": 0, "contrast": 6, "warmth": 10, "vignette": 0.20, "fade": 0.24},
    },
]

FILTER_MAP = {f["id"]: f for f in FILTER_CATALOG}


def load_rgb_image(path: Path, max_dim: int = 1800) -> np.ndarray:
    """Load an image respecting EXIF orientation and resize if oversized."""
    with Image.open(path) as pil_img:
        pil_img = ImageOps.exif_transpose(pil_img).convert("RGB")
        if max(pil_img.size) > max_dim:
            pil_img.thumbnail((max_dim, max_dim), Image.Resampling.LANCZOS)
        return np.asarray(pil_img, dtype=np.uint8)


def save_rgb_image(rgb: np.ndarray, dest: Path, quality: int = 92) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8)).save(dest, quality=quality)


def _apply_tone_curve(img_f: np.ndarray, xp: list[float], fp: list[float]) -> np.ndarray:
    lut = np.interp(np.linspace(0.0, 1.0, 256), xp, fp).astype(np.float32)
    idx = np.clip((img_f * 255.0).astype(np.int32), 0, 255)
    return lut[idx]


def _split_tone(
    img_f: np.ndarray,
    shadow_rgb: tuple[float, float, float],
    highlight_rgb: tuple[float, float, float],
    strength: float = 0.25,
) -> np.ndarray:
    lum = 0.299 * img_f[..., 0] + 0.587 * img_f[..., 1] + 0.114 * img_f[..., 2]
    shadow_mask = np.clip(1.0 - lum * 1.4, 0.0, 1.0)[..., None]
    high_mask = np.clip((lum - 0.35) * 1.4, 0.0, 1.0)[..., None]
    s_col = np.array(shadow_rgb, dtype=np.float32)
    h_col = np.array(highlight_rgb, dtype=np.float32)
    tinted = img_f + strength * (shadow_mask * (s_col - 0.5) + high_mask * (h_col - 0.5))
    return np.clip(tinted, 0.0, 1.0)


def _add_film_grain(img_f: np.ndarray, amount: float = 0.03) -> np.ndarray:
    rng = np.random.default_rng(42)
    noise = rng.normal(0.0, amount, size=(img_f.shape[0], img_f.shape[1], 1)).astype(np.float32)
    return np.clip(img_f + noise, 0.0, 1.0)


def _apply_named_filter(rgb: np.ndarray, filter_name: str) -> np.ndarray:
    img_f = rgb.astype(np.float32) / 255.0

    if filter_name == "vintage":
        out = _apply_tone_curve(img_f, [0.0, 0.25, 0.65, 1.0], [0.07, 0.28, 0.69, 0.94])
        # Gentle desaturation + warm amber shift
        gray = np.mean(out, axis=2, keepdims=True)
        out = out * 0.78 + gray * 0.22
        out[..., 0] = np.clip(out[..., 0] * 1.07 + 0.02, 0.0, 1.0)
        out[..., 1] = np.clip(out[..., 1] * 1.02 + 0.01, 0.0, 1.0)
        out[..., 2] = np.clip(out[..., 2] * 0.86, 0.0, 1.0)
        out = _add_film_grain(out, 0.024)

    elif filter_name == "cinematic":
        # S-curve contrast + teal shadows / golden highlights
        out = _apply_tone_curve(img_f, [0.0, 0.2, 0.5, 0.8, 1.0], [0.02, 0.16, 0.50, 0.84, 0.98])
        out = _split_tone(out, (0.18, 0.52, 0.64), (0.92, 0.72, 0.44), strength=0.34)

    elif filter_name == "soft_aesthetic":
        # Airy bloom + lifted shadows + gentle lavender-pink cream
        blurred = cv2.GaussianBlur(img_f, (0, 0), sigmaX=12)
        out = np.clip(img_f * 0.76 + blurred * 0.24, 0.0, 1.0)
        out = _apply_tone_curve(out, [0.0, 0.3, 0.7, 1.0], [0.08, 0.36, 0.75, 0.97])
        out = _split_tone(out, (0.56, 0.46, 0.68), (0.98, 0.92, 0.98), strength=0.22)

    elif filter_name == "black_and_white":
        lum = 0.32 * img_f[..., 0] + 0.56 * img_f[..., 1] + 0.12 * img_f[..., 2]
        lum = _apply_tone_curve(lum[..., None], [0.0, 0.22, 0.5, 0.78, 1.0], [0.02, 0.17, 0.52, 0.85, 0.98])
        out = np.repeat(lum, 3, axis=2)

    elif filter_name == "warm_tone":
        out = img_f.copy()
        out[..., 0] = np.clip(out[..., 0] * 1.12 + 0.02, 0.0, 1.0)
        out[..., 1] = np.clip(out[..., 1] * 1.04 + 0.01, 0.0, 1.0)
        out[..., 2] = np.clip(out[..., 2] * 0.84, 0.0, 1.0)
        out = _split_tone(out, (0.58, 0.44, 0.32), (1.0, 0.86, 0.58), strength=0.20)

    elif filter_name == "cool_tone":
        out = img_f.copy()
        out[..., 0] = np.clip(out[..., 0] * 0.88, 0.0, 1.0)
        out[..., 1] = np.clip(out[..., 1] * 0.99, 0.0, 1.0)
        out[..., 2] = np.clip(out[..., 2] * 1.14 + 0.03, 0.0, 1.0)
        out = _split_tone(out, (0.34, 0.42, 0.68), (0.82, 0.92, 1.0), strength=0.22)

    elif filter_name == "portrait_glow":
        # Edge-preserving smoothing for radiant skin + warm bloom
        uint_img = np.clip(img_f * 255.0, 0, 255).astype(np.uint8)
        smooth = cv2.bilateralFilter(uint_img, d=9, sigmaColor=42, sigmaSpace=42).astype(np.float32) / 255.0
        bloom = cv2.GaussianBlur(smooth, (0, 0), sigmaX=9)
        out = np.clip(img_f * 0.48 + smooth * 0.36 + bloom * 0.16, 0.0, 1.0)
        out = _split_tone(out, (0.58, 0.46, 0.48), (1.0, 0.90, 0.82), strength=0.20)

    elif filter_name == "retro":
        out = _apply_tone_curve(img_f, [0.0, 0.25, 0.75, 1.0], [0.09, 0.27, 0.77, 0.93])
        out = _split_tone(out, (0.42, 0.25, 0.50), (0.98, 0.86, 0.58), strength=0.30)
        out = _add_film_grain(out, 0.028)

    elif filter_name == "purple_aesthetic":
        # Deep plum shadows + dreamy lavender highlights
        out = _apply_tone_curve(img_f, [0.0, 0.22, 0.55, 0.85, 1.0], [0.04, 0.20, 0.54, 0.87, 0.98])
        out = _split_tone(out, (0.36, 0.16, 0.58), (0.88, 0.78, 1.0), strength=0.38)
        out[..., 0] = np.clip(out[..., 0] * 1.03, 0.0, 1.0)
        out[..., 2] = np.clip(out[..., 2] * 1.08 + 0.02, 0.0, 1.0)

    else:  # natural_look
        # Gentle LAB contrast & clean balance
        uint_img = np.clip(img_f * 255.0, 0, 255).astype(np.uint8)
        lab = cv2.cvtColor(uint_img, cv2.COLOR_RGB2LAB)
        l_ch, a_ch, b_ch = cv2.split(lab)
        clahe = cv2.createCLAHE(clipLimit=1.6, tileGridSize=(8, 8))
        l_eq = clahe.apply(l_ch)
        l_blend = cv2.addWeighted(l_ch, 0.65, l_eq, 0.35, 0)
        balanced = cv2.cvtColor(cv2.merge([l_blend, a_ch, b_ch]), cv2.COLOR_LAB2RGB)
        out = balanced.astype(np.float32) / 255.0

    return np.clip(out * 255.0, 0, 255).astype(np.uint8)


def apply_filter_pipeline(
    rgb: np.ndarray,
    *,
    filter_name: str = "natural_look",
    intensity: float = 1.0,
    exposure: float = 0.0,
    contrast: float = 0.0,
    warmth: float = 0.0,
    vignette: float = 0.0,
    fade: float = 0.0,
) -> np.ndarray:
    """Apply selected named filter blended by intensity plus fine studio sliders."""
    if filter_name not in FILTER_MAP:
        filter_name = "natural_look"

    filtered = _apply_named_filter(rgb, filter_name).astype(np.float32)
    orig = rgb.astype(np.float32)

    # Blend original and filtered by intensity (0..1.5)
    alpha = max(0.0, min(1.5, intensity))
    if alpha <= 1.0:
        out = orig * (1.0 - alpha) + filtered * alpha
    else:
        out = filtered + (filtered - orig) * (alpha - 1.0) * 0.5

    # Exposure (-50..50)
    if exposure != 0.0:
        out = out + exposure * 1.1

    # Contrast (-50..50)
    if contrast != 0.0:
        factor = 1.0 + (contrast / 65.0)
        out = (out - 127.5) * factor + 127.5

    # Warmth (-50..50)
    if warmth != 0.0:
        w = warmth * 0.85
        out[..., 0] += w
        out[..., 1] += w * 0.25
        out[..., 2] -= w

    # Matte fade (0..1)
    if fade > 0.0:
        lift = fade * 32.0
        out = out * (1.0 - fade * 0.14) + lift

    # Radial vignette (0..1)
    if vignette > 0.0:
        h, w = out.shape[:2]
        y, x = np.ogrid[:h, :w]
        cx, cy = w / 2.0, h / 2.0
        dist_sq = ((x - cx) / max(cx, 1.0)) ** 2 + ((y - cy) / max(cy, 1.0)) ** 2
        mask = 1.0 - np.clip(dist_sq * 0.55 * vignette, 0.0, 0.72)
        out = out * mask[..., None]

    return np.clip(out, 0, 255).astype(np.uint8)


def detect_photo_mood(rgb: np.ndarray) -> dict[str, Any]:
    """Photo Mood Detector: classify visual mood from real colour, luminance & contrast."""
    hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)
    lab = cv2.cvtColor(rgb, cv2.COLOR_RGB2LAB)

    mean_v = float(np.mean(hsv[..., 2])) / 255.0
    mean_s = float(np.mean(hsv[..., 1])) / 255.0
    contrast_std = float(np.std(lab[..., 0])) / 128.0
    warmth_bias = float(np.mean(lab[..., 2])) - 128.0  # + warm yellow, - cool blue
    tint_bias = float(np.mean(lab[..., 1])) - 128.0    # + magenta, - green

    if mean_v < 0.36 and contrast_std > 0.30:
        mood = "Moody Noir & Dramatic Shadow"
        recommended = ["cinematic", "black_and_white", "purple_aesthetic"]
        vibe = "Deep contrast and rich shadows create cinematic intrigue."
    elif warmth_bias > 9.0 and mean_v >= 0.42:
        mood = "Golden Hour Warmth"
        recommended = ["warm_tone", "vintage", "portrait_glow"]
        vibe = "Sun-drenched amber tones ideal for nostalgic storytelling."
    elif mean_v > 0.62 and mean_s < 0.32:
        mood = "Airy Pastel Dream"
        recommended = ["soft_aesthetic", "portrait_glow", "natural_look"]
        vibe = "Light, breathable luminance with delicate pastel serenity."
    elif warmth_bias < -6.0 or tint_bias > 5.0:
        mood = "Twilight Lavender & Cool Editorial"
        recommended = ["purple_aesthetic", "cool_tone", "cinematic"]
        vibe = "Cool atmospheric undertones that pair effortlessly with lavender grading."
    elif mean_s > 0.44:
        mood = "Vibrant & Expressive Story"
        recommended = ["natural_look", "retro", "cinematic"]
        vibe = "Bold colour energy suited for festival, street, or editorial frames."
    else:
        mood = "Timeless Balanced Elegance"
        recommended = ["natural_look", "portrait_glow", "soft_aesthetic"]
        vibe = "Clean, versatile tonal balance ready for subtle editorial grading."

    return {
        "mood": mood,
        "vibe_summary": vibe,
        "recommended_filters": recommended,
        "metrics": {
            "brightness": round(mean_v * 100, 1),
            "saturation": round(mean_s * 100, 1),
            "warmth_index": round(warmth_bias, 1),
            "contrast_index": round(contrast_std * 100, 1),
        },
    }


def generate_five_looks(rgb: np.ndarray, image_id: str) -> list[dict[str, Any]]:
    """One Photo, Five Looks: generate 5 distinct rendered editing concepts."""
    mood_info = detect_photo_mood(rgb)
    # Resize preview for fast side-by-side rendering
    h, w = rgb.shape[:2]
    scale = min(1.0, 640.0 / max(h, w))
    preview_rgb = (
        cv2.resize(rgb, (max(1, int(w * scale)), max(1, int(h * scale))), interpolation=cv2.INTER_AREA)
        if scale < 1.0
        else rgb
    )

    curated_recipes = [
        ("purple_aesthetic", "Lavender Studio Editorial", "Dreamy violet depth & luminous highlights"),
        ("cinematic", "Silver Screen Story", "Teal-amber split tone for dramatic cinema vibes"),
        ("soft_aesthetic", "Cloud Pastel Dream", "Airy lifted blacks & soft angelic glow"),
        ("warm_tone", "Golden Hour Memories", "Rich sun-kissed amber & flattering warmth"),
        ("black_and_white", "Timeless Monochrome", "High-contrast gallery black & white"),
    ]
    # Prioritize mood's top recommendation first if not already first
    top_rec = mood_info["recommended_filters"][0]
    if top_rec not in {r[0] for r in curated_recipes}:
        curated_recipes[0] = (top_rec, f"{FILTER_MAP[top_rec]['name']} Signature", FILTER_MAP[top_rec]["tagline"])

    looks: list[dict[str, Any]] = []
    for fid, title, desc in curated_recipes:
        defaults = FILTER_MAP[fid]["defaults"]
        processed = apply_filter_pipeline(preview_rgb, filter_name=fid, **defaults)
        out_name = f"look_{image_id[:8]}_{fid}_{uuid.uuid4().hex[:6]}.jpg"
        save_rgb_image(processed, EDITED_DIR / out_name, quality=88)
        looks.append(
            {
                "filter_name": fid,
                "filter_label": FILTER_MAP[fid]["name"],
                "title": title,
                "description": desc,
                "preview_url": f"/media/edited/{out_name}",
                "params": defaults,
            }
        )
    return looks
