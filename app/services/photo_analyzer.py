"""Real OpenCV + Pillow + optional MediaPipe photography quality & pose analysis."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import cv2
import numpy as np

from app.config import MEDIAPIPE_POSE_MODEL
from app.services.image_processor import detect_photo_mood, load_rgb_image


def _extract_dominant_palette(rgb: np.ndarray, k: int = 5) -> list[str]:
    small = cv2.resize(rgb, (96, 96), interpolation=cv2.INTER_AREA)
    pixels = small.reshape(-1, 3).astype(np.float32)
    criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 15, 1.0)
    _, labels, centers = cv2.kmeans(pixels, k, None, criteria, 3, cv2.KMEANS_PP_CENTERS)
    counts = np.bincount(labels.flatten())
    order = np.argsort(-counts)
    hex_colors = []
    for idx in order:
        r, g, b = [int(max(0, min(255, c))) for c in centers[idx]]
        hex_colors.append(f"#{r:02x}{g:02x}{b:02x}")
    return hex_colors


def get_pose_engine_status() -> dict[str, Any]:
    """Report whether MediaPipe PoseLandmarker model file is present or using OpenCV fallback."""
    model_path = Path(MEDIAPIPE_POSE_MODEL)
    model_present = model_path.is_file()
    return {
        "mediapipe_model_present": model_present,
        "model_path": str(model_path),
        "active_engine": "MediaPipe PoseLandmarker + OpenCV" if model_present else "OpenCV Subject & Framing Detector (Fallback)",
    }


def _detect_subject_and_pose(rgb: np.ndarray) -> dict[str, Any]:
    """Detect faces/subjects via OpenCV Haar cascades + optional MediaPipe PoseLandmarker."""
    h, w = rgb.shape[:2]
    gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)

    face_cascade = cv2.CascadeClassifier(
        cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
    )
    faces = face_cascade.detectMultiScale(gray, scaleFactor=1.12, minNeighbors=5, minSize=(40, 40))

    pose_landmarks_count = 0
    pose_engine = "OpenCV Subject & Framing Detector"
    mp_headroom_pct: float | None = None
    mp_center_x: float | None = None
    mp_shoulder_tilt_deg: float | None = None
    mp_posture_hint = ""

    # Optional MediaPipe PoseLandmarker if a .task model file exists
    model_path = Path(MEDIAPIPE_POSE_MODEL)
    if model_path.is_file():
        try:
            import mediapipe as mp
            from mediapipe.tasks import python as mp_python
            from mediapipe.tasks.python import vision as mp_vision

            base_options = mp_python.BaseOptions(model_asset_path=str(model_path))
            options = mp_vision.PoseLandmarkerOptions(
                base_options=base_options,
                running_mode=mp_vision.RunningMode.IMAGE,
                num_poses=1,
            )
            with mp_vision.PoseLandmarker.create_from_options(options) as landmarker:
                mp_img = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
                res = landmarker.detect(mp_img)
                if res.pose_landmarks:
                    lms = res.pose_landmarks[0]
                    pose_landmarks_count = len(lms)
                    pose_engine = "MediaPipe PoseLandmarker + OpenCV"
                    # Landmarks: 0=nose, 11=left_shoulder, 12=right_shoulder, 23=left_hip, 24=right_hip
                    nose = lms[0]
                    l_sh, r_sh = lms[11], lms[12]
                    mp_headroom_pct = max(0.0, (nose.y - 0.06) * 100.0)
                    mp_center_x = (l_sh.x + r_sh.x) / 2.0
                    dx = (l_sh.x - r_sh.x) * w
                    dy = (l_sh.y - r_sh.y) * h
                    if abs(dx) > 5:
                        mp_shoulder_tilt_deg = float(np.degrees(np.arctan2(dy, dx)))
                    if mp_shoulder_tilt_deg is not None and abs(mp_shoulder_tilt_deg) > 8:
                        mp_posture_hint = f" Dynamic {abs(mp_shoulder_tilt_deg):.0f}° shoulder angle adds editorial movement."
                    else:
                        mp_posture_hint = " Balanced shoulder posture detected via MediaPipe landmarks."
        except Exception:
            pass

    if len(faces) > 0 or pose_landmarks_count > 0:
        if len(faces) > 0:
            x, y, fw, fh = max(faces, key=lambda box: box[2] * box[3])
            face_cx = (x + fw / 2.0) / w
            headroom_pct = (y / h) * 100.0
            face_area_pct = (fw * fh) / (w * h) * 100.0
        else:
            face_cx = mp_center_x if mp_center_x is not None else 0.5
            headroom_pct = mp_headroom_pct if mp_headroom_pct is not None else 14.0
            face_area_pct = 12.0

        if headroom_pct < 6:
            angle_note = "Tight crop at the top—give 10–15% headroom above the subject."
        elif headroom_pct > 36:
            angle_note = "Generous headroom—consider tilting slightly down or stepping closer."
        else:
            angle_note = "Balanced eye-level headroom and natural portrait framing."

        if mp_posture_hint:
            angle_note = f"{angle_note}{mp_posture_hint}"

        return {
            "subject_detected": True,
            "faces_count": int(len(faces)),
            "pose_landmarks": pose_landmarks_count,
            "shoulder_tilt_deg": round(mp_shoulder_tilt_deg, 1) if mp_shoulder_tilt_deg is not None else None,
            "engine": pose_engine,
            "face_center_x": round(face_cx, 2),
            "headroom_pct": round(headroom_pct, 1),
            "subject_scale_pct": round(face_area_pct, 1),
            "angle_feedback": angle_note,
        }

    return {
        "subject_detected": False,
        "faces_count": 0,
        "pose_landmarks": 0,
        "shoulder_tilt_deg": None,
        "engine": pose_engine,
        "angle_feedback": "No frontal face or pose skeleton detected—frame evaluated as environmental, silhouette, or object shot.",
    }


def analyze_photograph(image_path: Path) -> dict[str, Any]:
    """Run full 6-pillar photography analysis + Lighting Doctor + Mood Detector."""
    rgb = load_rgb_image(image_path, max_dim=1400)
    h, w = rgb.shape[:2]
    gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)
    lab = cv2.cvtColor(rgb, cv2.COLOR_RGB2LAB)

    # 1. LIGHTING
    mean_lum = float(np.mean(gray))
    std_lum = float(np.std(gray))
    clipped_highlights = float(np.mean(gray > 245)) * 100.0
    crushed_shadows = float(np.mean(gray < 15)) * 100.0

    left_lum = float(np.mean(gray[:, : w // 2]))
    right_lum = float(np.mean(gray[:, w // 2 :]))
    lr_diff = abs(left_lum - right_lum)

    if mean_lum < 72:
        light_status = "Underexposed / Low Light"
        light_score = max(45, int(68 - (72 - mean_lum) * 0.4))
        light_tip = "Lift exposure by +0.5 EV, face toward a soft window or diffused key light, and avoid heavy backlighting."
    elif mean_lum > 192 or clipped_highlights > 12:
        light_status = "Overexposed / Bright Highlights"
        light_score = max(52, int(74 - clipped_highlights * 0.8))
        light_tip = "Tap to focus on highlights and drag exposure down (-0.3 to -0.7 EV) to protect sky and skin detail."
    elif std_lum < 32:
        light_status = "Flat / Low Contrast Lighting"
        light_score = 72
        light_tip = "Angle your subject 45° to a directional light source to create gentle cheek shadows and depth."
    else:
        light_status = "Well-Balanced Exposure"
        light_score = min(96, int(82 + min(14, std_lum / 5.0)))
        light_tip = "Great tonal range! You can add subtle warmth or soft vignette to guide attention to the center."

    if lr_diff > 28:
        direction_note = f"Strong directional light from the {'left' if left_lum > right_lum else 'right'} side (dramatic side-lighting)."
    else:
        direction_note = "Even illumination across left and right halves."

    # 2. BACKGROUND
    edges = cv2.Canny(gray, 70, 160)
    cy1, cy2 = int(h * 0.2), int(h * 0.8)
    cx1, cx2 = int(w * 0.25), int(w * 0.75)
    center_mask = np.zeros_like(edges, dtype=bool)
    center_mask[cy1:cy2, cx1:cx2] = True
    bg_edge_density = float(np.mean(edges[~center_mask] > 0)) * 100.0
    center_edge_density = float(np.mean(edges[center_mask] > 0)) * 100.0

    if bg_edge_density > 11.5 and bg_edge_density > center_edge_density * 1.15:
        bg_status = "Busy / Distracting Background"
        bg_score = 64
        bg_tip = "Step away from cluttered lines, switch to Portrait/f1.8–f2.8 blur, or angle toward a clean wall/foliage."
    elif bg_edge_density < 4.5:
        bg_status = "Clean Minimal Background"
        bg_score = 92
        bg_tip = "Clean backdrop gives strong subject separation. Great for editorial or pastel aesthetics!"
    else:
        bg_status = "Balanced Contextual Background"
        bg_score = 82
        bg_tip = "Nice sense of environment without overwhelming the frame."

    # 3. COMPOSITION (Rule of thirds + horizon tilt)
    # Energy around 1/3 and 2/3 power intersections
    thirds_pts = [(w // 3, h // 3), (2 * w // 3, h // 3), (w // 3, 2 * h // 3), (2 * w // 3, 2 * h // 3)]
    box_r = max(12, min(h, w) // 14)
    thirds_energy = max(
        float(np.mean(edges[max(0, py - box_r) : min(h, py + box_r), max(0, px - box_r) : min(w, px + box_r)] > 0))
        for px, py in thirds_pts
    )
    lines = cv2.HoughLinesP(edges, 1, np.pi / 180, threshold=80, minLineLength=max(40, w // 5), maxLineGap=15)
    tilt_deg = 0.0
    if lines is not None:
        near_horiz = []
        for line in lines.reshape(-1, 4)[:25]:
            x1, y1, x2, y2 = line
            ang = np.degrees(np.arctan2(y2 - y1, x2 - x1))
            if abs(ang) < 12:
                near_horiz.append(ang)
        if near_horiz:
            tilt_deg = float(np.median(near_horiz))

    comp_score = 78
    if thirds_energy > 0.06:
        comp_score += 10
    if abs(tilt_deg) > 2.2:
        comp_score -= 9
        comp_tip = f"Slight {abs(tilt_deg):.1f}° horizon tilt detected—straighten in edit or enable your camera grid."
    else:
        comp_tip = "Level framing! Try aligning eyes or focal elements near the upper rule-of-thirds intersections."

    # 4. CAMERA ANGLE & POSE
    pose_info = _detect_subject_and_pose(rgb)
    angle_score = 84 if pose_info["subject_detected"] else 78
    if pose_info.get("headroom_pct", 15) < 6:
        angle_score -= 8

    # 5. IMAGE CLARITY
    lap_var = float(cv2.Laplacian(gray, cv2.CV_64F).var())
    if lap_var < 65:
        clarity_status = "Soft / Slight Motion Blur"
        clarity_score = 62
        clarity_tip = "Stabilize your elbows, tap to lock focus before shooting, and ensure shutter speed >= 1/125s."
    elif lap_var < 180:
        clarity_status = "Good Everyday Sharpness"
        clarity_score = 81
        clarity_tip = "Clean detail! A tiny touch of contrast or Natural Look filter will make textures pop."
    else:
        clarity_status = "Crisp High-Detail Focus"
        clarity_score = 94
        clarity_tip = "Tack-sharp focus! Ideal for cropping or high-resolution journal prints."

    # 6. COLOUR BALANCE
    a_shift = float(np.mean(lab[..., 1])) - 128.0
    b_shift = float(np.mean(lab[..., 2])) - 128.0
    sat_mean = float(np.mean(hsv[..., 1])) / 255.0 * 100.0
    palette = _extract_dominant_palette(rgb, k=5)

    if b_shift > 14:
        colour_status = "Warm Golden Cast"
        colour_tip = "Rich warm tones—great for sunset shots; dial warmth down slightly (-6) if skin looks overly orange."
        colour_score = 82
    elif b_shift < -10:
        colour_status = "Cool Blue Cast"
        colour_tip = "Cool ambient light detected—add +8 warmth for flattering skin tones or lean into Cool/Purple Aesthetic."
        colour_score = 79
    else:
        colour_status = "Neutral & Harmonious Balance"
        colour_tip = "Clean white balance and pleasing colour harmony across the frame."
        colour_score = 90

    overall_score = int(
        round(
            light_score * 0.22
            + bg_score * 0.16
            + comp_score * 0.18
            + angle_score * 0.14
            + clarity_score * 0.16
            + colour_score * 0.14
        )
    )

    mood = detect_photo_mood(rgb)

    # Lighting Doctor specific fixes
    lighting_doctor = {
        "diagnosis": f"{light_status} ({direction_note})",
        "practical_fixes": [
            light_tip,
            "Avoid mixing warm indoor bulbs with cool daylight—stand near one primary light source.",
            "Use a white wall, notebook, or light outfit as a natural bounce reflector under the chin."
            if mean_lum < 120
            else "Turn slightly away from direct midday sun so light wraps softly across cheekbones.",
        ],
        "recommended_camera_settings": (
            "Smartphone: Tap face to lock AE/AF, slide brightness slightly up (+0.3 EV), use 2x portrait focal length."
            if mean_lum < 110
            else "DSLR/Mirrorless: f/2.2–f/2.8, 1/250s, ISO 100–400, Auto White Balance or Daylight."
        ),
    }

    return {
        "overall_score": overall_score,
        "dimensions": {"width": w, "height": h, "aspect_ratio": f"{w}:{h}"},
        "mood": mood,
        "palette": palette,
        "pose_and_angle": pose_info,
        "lighting_doctor": lighting_doctor,
        "pillars": [
            {
                "key": "lighting",
                "title": "Lighting",
                "score": light_score,
                "status": light_status,
                "metrics": f"Brightness {mean_lum/2.55:.0f}% • Clipped {clipped_highlights:.1f}% • Shadows {crushed_shadows:.1f}%",
                "suggestion": light_tip,
            },
            {
                "key": "background",
                "title": "Background",
                "score": bg_score,
                "status": bg_status,
                "metrics": f"Backdrop edge density {bg_edge_density:.1f}% vs subject {center_edge_density:.1f}%",
                "suggestion": bg_tip,
            },
            {
                "key": "composition",
                "title": "Composition",
                "score": comp_score,
                "status": "Balanced Thirds" if abs(tilt_deg) <= 2.2 else "Needs Straightening",
                "metrics": f"Horizon tilt {tilt_deg:+.1f}° • Thirds energy {thirds_energy*100:.1f}%",
                "suggestion": comp_tip,
            },
            {
                "key": "camera_angle",
                "title": "Camera Angle",
                "score": angle_score,
                "status": "Subject Framed" if pose_info["subject_detected"] else "Scene / Wide Angle",
                "metrics": (
                    f"Headroom {pose_info['headroom_pct']}% • {pose_info['faces_count']} face(s)"
                    + (f" • {pose_info['pose_landmarks']} pose landmarks" if pose_info.get("pose_landmarks") else "")
                    if pose_info["subject_detected"]
                    else pose_info["engine"]
                ),
                "suggestion": pose_info["angle_feedback"],
            },
            {
                "key": "clarity",
                "title": "Image Clarity",
                "score": clarity_score,
                "status": clarity_status,
                "metrics": f"Sharpness index {lap_var:.0f}",
                "suggestion": clarity_tip,
            },
            {
                "key": "colour",
                "title": "Colour Balance",
                "score": colour_score,
                "status": colour_status,
                "metrics": f"Warmth {b_shift:+.1f} • Tint {a_shift:+.1f} • Saturation {sat_mean:.0f}%",
                "suggestion": colour_tip,
            },
        ],
    }
