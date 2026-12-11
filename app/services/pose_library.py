"""Smart Pose Studio library and Pose Match Assistant."""

from __future__ import annotations

from typing import Any

POSE_LIBRARY: list[dict[str, Any]] = [
    {
        "id": "pose_golden_glance",
        "title": "Over-the-Shoulder Golden Glance",
        "gender": "girls",
        "categories": ["solo", "outdoor", "standing", "natural_candid", "casual"],
        "posture": "standing",
        "environment": "outdoor",
        "occasion": "casual",
        "svg_pose": "over_shoulder",
        "instructions": [
            "Stand angled 45° away from the camera with weight on your back foot.",
            "Gently turn your chin toward your front shoulder and soften your gaze.",
            "Let one hand tuck a strand of hair behind your ear or hold your sleeve."
        ],
        "camera_angle": "Eye-level or 5° slightly above eye-line, 2x portrait zoom (50mm–85mm).",
        "lighting_note": "Backlight from golden hour sun creates a soft rim glow around hair.",
        "vibe": "Effortless, dreamy & candid",
    },
    {
        "id": "pose_traditional_dupatta",
        "title": "Traditional Twirl & Dupatta Drape",
        "gender": "girls",
        "categories": ["solo", "traditional", "outdoor", "indoor", "standing"],
        "posture": "standing",
        "environment": "both",
        "occasion": "traditional",
        "svg_pose": "traditional_drape",
        "instructions": [
            "Hold the edge of your dupatta or saree pallu softly between thumb and forefinger.",
            "Step one foot slightly forward to create an S-curve silhouette.",
            "Look slightly past the lens toward the light source with a relaxed smile."
        ],
        "camera_angle": "Chest-level straight-on shot, leave 12% headroom to show full hair/jewelry.",
        "lighting_note": "Soft side window light or courtyard shade keeps embroidery textures crisp.",
        "vibe": "Regal, graceful & festive",
    },
    {
        "id": "pose_boy_jacket_lean",
        "title": "Architectural Wall Lean",
        "gender": "boys",
        "categories": ["solo", "casual", "college", "outdoor", "standing"],
        "posture": "standing",
        "environment": "outdoor",
        "occasion": "college",
        "svg_pose": "wall_lean",
        "instructions": [
            "Rest one shoulder lightly against a textured wall, pillar, or railing.",
            "Keep one hand relaxed in a pocket and bend the front knee naturally.",
            "Look away from the camera at a 30° angle for strong jawline definition."
        ],
        "camera_angle": "Slightly low angle (waist-to-chest height) to add confident stature.",
        "lighting_note": "Open shade or overcast daylight avoids harsh under-eye shadows.",
        "vibe": "Confident, street-editorial",
    },
    {
        "id": "pose_boy_kurta_cuff",
        "title": "Traditional Kurta Cuff Fix",
        "gender": "boys",
        "categories": ["solo", "traditional", "indoor", "outdoor", "standing", "natural_candid"],
        "posture": "standing",
        "environment": "both",
        "occasion": "traditional",
        "svg_pose": "cuff_adjust",
        "instructions": [
            "Turn torso 35° toward the light while adjusting your watch or kurta sleeve cuff.",
            "Keep shoulders relaxed and chin slightly forward and down.",
            "Capture mid-motion so the expression looks completely unforced."
        ],
        "camera_angle": "Eye-level 50mm framing from mid-thigh up.",
        "lighting_note": "Warm tungsten lanterns or late-afternoon sun amplifies festive fabrics.",
        "vibe": "Sharp, timeless & candid",
    },
    {
        "id": "pose_college_stairs",
        "title": "Campus Steps Relaxed Sit",
        "gender": "unisex",
        "categories": ["solo", "college", "casual", "outdoor", "sitting"],
        "posture": "sitting",
        "environment": "outdoor",
        "occasion": "college",
        "svg_pose": "stairs_sit",
        "instructions": [
            "Sit on campus steps with one knee raised and the other leg extended down a step.",
            "Rest your forearm casually on the raised knee; lean slightly forward.",
            "Place a backpack, notebook, or iced coffee nearby for authentic campus storytelling."
        ],
        "camera_angle": "Three-quarter front angle from two steps lower to add depth.",
        "lighting_note": "Dappled shade under trees or late afternoon campus glow.",
        "vibe": "Nostalgic, youthful & approachable",
    },
    {
        "id": "pose_cafe_sitting",
        "title": "Café Window Chin-Rest",
        "gender": "girls",
        "categories": ["solo", "indoor", "sitting", "casual", "natural_candid"],
        "posture": "sitting",
        "environment": "indoor",
        "occasion": "casual",
        "svg_pose": "cafe_sit",
        "instructions": [
            "Sit beside a café window with your torso angled toward the glass.",
            "Rest your cheek or chin lightly on the back of one curved hand—never press hard.",
            "Place a ceramic cup or open book in the foreground for layered depth."
        ],
        "camera_angle": "Table-level across the cup using portrait blur (f/2.0–f/2.8).",
        "lighting_note": "Window key light illuminates eyes with natural catchlights.",
        "vibe": "Cozy, intimate & aesthetic",
    },
    {
        "id": "pose_walking_stride",
        "title": "Mid-Stride Street Walk",
        "gender": "unisex",
        "categories": ["solo", "walking", "outdoor", "casual", "college", "natural_candid"],
        "posture": "walking",
        "environment": "outdoor",
        "occasion": "casual",
        "svg_pose": "walking_stride",
        "instructions": [
            "Walk slowly toward or diagonally past the camera in short natural steps.",
            "Swing arms gently and glance toward a shopfront or look down smiling.",
            "Use burst mode so the photographer catches the cleanest foot placement."
        ],
        "camera_angle": "Low-to-hip level tracking shot with 1/500s shutter speed.",
        "lighting_note": "Soft sunset backlight or bright street bounce light.",
        "vibe": "Dynamic, effortless lifestyle",
    },
    {
        "id": "pose_mirror_selfie_fit",
        "title": "Editorial Mirror Fit Check",
        "gender": "unisex",
        "categories": ["solo", "mirror_selfie", "indoor", "casual", "college"],
        "posture": "mirror",
        "environment": "indoor",
        "occasion": "casual",
        "svg_pose": "mirror_selfie",
        "instructions": [
            "Hold the phone slightly off to the side of your chest (never blocking your face).",
            "Pop one hip or step one foot slightly forward toward the mirror.",
            "Look at your reflection in the mirror—or down at the screen—with relaxed shoulders."
        ],
        "camera_angle": "1x or 1.5x lens straight to the mirror glass; avoid tilting the phone downward.",
        "lighting_note": "Face a window or warm lamp behind you/beside the mirror; turn off harsh overhead ceiling bulbs.",
        "vibe": "Clean, modern aesthetic",
    },
    {
        "id": "pose_boy_sitting_chair",
        "title": "Forward-Lean Studio Chair",
        "gender": "boys",
        "categories": ["solo", "indoor", "sitting", "casual"],
        "posture": "sitting",
        "environment": "indoor",
        "occasion": "casual",
        "svg_pose": "chair_lean",
        "instructions": [
            "Sit on the front edge of a stool or wooden chair with knees apart.",
            "Rest elbows on thighs and clasp hands loosely together.",
            "Keep your spine tall and look directly into the lens for strong eye contact."
        ],
        "camera_angle": "Eye-level or slightly above eye-level for clean shoulder framing.",
        "lighting_note": "45° soft key light creates sculpted shadows on one cheek.",
        "vibe": "Editorial, focused & grounded",
    },
    {
        "id": "pose_traditional_jhumka",
        "title": "Classic Earring / Jhumka Touch",
        "gender": "girls",
        "categories": ["solo", "traditional", "indoor", "outdoor", "natural_candid"],
        "posture": "standing",
        "environment": "both",
        "occasion": "traditional",
        "svg_pose": "jhumka_touch",
        "instructions": [
            "Turn your face three-quarters toward the light.",
            "Raise one hand gracefully with relaxed fingers to lightly touch your earring.",
            "Drop the opposite shoulder slightly and tilt your chin subtly upward."
        ],
        "camera_angle": "Tight portrait (shoulders up) at 2x–3x zoom.",
        "lighting_note": "Soft warm window light highlights jewelry sparkle and skin glow.",
        "vibe": "Poetic, festive & timeless",
    },
    {
        "id": "pose_candid_laugh",
        "title": "Genuine Motion Candid",
        "gender": "unisex",
        "categories": ["solo", "natural_candid", "outdoor", "college", "walking"],
        "posture": "walking",
        "environment": "outdoor",
        "occasion": "college",
        "svg_pose": "candid_laugh",
        "instructions": [
            "Walk toward the camera, look down at your feet, then look up with a natural laugh.",
            "Keep hands occupied—holding sunglasses, a jacket over your shoulder, or headphones.",
            "Shoot 5–8 frames continuously to catch the most genuine micro-expression."
        ],
        "camera_angle": "Waist-up tracking angle at 50mm.",
        "lighting_note": "Open sky or golden hour sun behind your shoulder.",
        "vibe": "Joyful, unscripted memory",
    },
    {
        "id": "pose_indoor_window_sit",
        "title": "Floor Window Silhouette",
        "gender": "unisex",
        "categories": ["solo", "indoor", "sitting", "casual", "natural_candid"],
        "posture": "sitting",
        "environment": "indoor",
        "occasion": "casual",
        "svg_pose": "window_sit",
        "instructions": [
            "Sit cross-legged or with knees tucked on a sunlit rug beside a large window.",
            "Turn your profile toward the window light so light traces your nose and cheekbones.",
            "Rest hands softly on your ankle or hold a mug/camera."
        ],
        "camera_angle": "Low floor-level angle matching your seated eye height.",
        "lighting_note": "Tap to expose for the bright side of your face for moody contrast.",
        "vibe": "Quiet, poetic & introspective",
    },
]


def match_poses(
    *,
    gender: str = "all",
    style: str = "all",
    location: str = "all",
    occasion: str = "all",
    posture: str = "all",
    query: str = "",
) -> list[dict[str, Any]]:
    """Filter and rank poses for Smart Pose Studio & Pose Match Assistant."""
    g = gender.lower().strip()
    s = style.lower().strip()
    loc = location.lower().strip()
    occ = occasion.lower().strip()
    pos = posture.lower().strip()
    q = query.lower().strip()

    scored: list[tuple[int, dict[str, Any]]] = []
    for pose in POSE_LIBRARY:
        score = 0
        # Hard filter on gender unless all
        if g not in ("all", ""):
            if pose["gender"] != g and pose["gender"] != "unisex":
                continue
            if pose["gender"] == g:
                score += 3
            else:
                score += 1

        if s not in ("all", ""):
            if s in pose["categories"]:
                score += 4
            else:
                continue

        if loc not in ("all", ""):
            if pose["environment"] in (loc, "both"):
                score += 3
            else:
                continue

        if occ not in ("all", ""):
            if pose["occasion"] == occ or occ in pose["categories"]:
                score += 3
            else:
                continue

        if pos not in ("all", ""):
            if pose["posture"] == pos or pos in pose["categories"]:
                score += 3
            else:
                continue

        if q:
            haystack = " ".join(
                [
                    pose["title"],
                    pose["vibe"],
                    pose["camera_angle"],
                    " ".join(pose["categories"]),
                    " ".join(pose["instructions"]),
                ]
            ).lower()
            if q not in haystack:
                continue
            score += 2

        scored.append((score, pose))

    scored.sort(key=lambda item: item[0], reverse=True)
    return [p for _, p in scored]
