"""Outfit & Colour Stylist, Photo Idea Generator, Daily Challenges, and Badges."""

from __future__ import annotations

from datetime import datetime
from typing import Any

# ---------------- Photo Idea Generator ----------------

PHOTO_IDEA_PACKS: dict[str, dict[str, Any]] = {
    "dreamy_aesthetic": {
        "label": "Dreamy Aesthetic",
        "tagline": "Soft lavender haze, gentle highlights, and poetic stillness",
        "concepts": [
            {
                "title": "Twilight Curtain Glow",
                "pose": "Sit beside a sheer white curtain looking softly toward the window with fingers brushing the fabric.",
                "lighting": "Late-afternoon diffused window light; slightly overexpose (+0.3 EV) for airy highlights.",
                "background": "Minimal cream wall, sheer drapes, soft fairy lights out of focus.",
                "camera": "2x portrait lens, f/2.0, focus on the closer eye.",
                "editing": {"filter_name": "soft_aesthetic", "label": "Soft Aesthetic + Lavender Tint"},
            },
            {
                "title": "Prism & Lavender Reflections",
                "pose": "Close-up three-quarter portrait with relaxed chin and dreamy gaze.",
                "lighting": "Hold a glass bottle, CD, or crystal near the lens edge to cast subtle rainbow flare.",
                "background": "Simple blurred pastel backdrop or sunset wall.",
                "camera": "50mm–85mm focal length, shallow depth of field.",
                "editing": {"filter_name": "purple_aesthetic", "label": "Purple Aesthetic"},
            },
        ],
    },
    "traditional_elegance": {
        "label": "Traditional Elegance",
        "tagline": "Rich heritage silhouettes, jewelry detail & warm golden light",
        "concepts": [
            {
                "title": "Courtyard Pillar Portrait",
                "pose": "Stand angled near a stone arch or wooden pillar holding your dupatta or adjusting your cuff.",
                "lighting": "Open courtyard shade or warm 4 PM sun angled from the side.",
                "background": "Carved arches, terracotta walls, marigold garlands, or warm wood doors.",
                "camera": "Eye-level 50mm portrait, 12% headroom.",
                "editing": {"filter_name": "warm_tone", "label": "Warm Tone Heritage"},
            },
            {
                "title": "Diya & Evening Glow",
                "pose": "Hold a lit brass diya or lantern near chest height while looking gently down at the flame.",
                "lighting": "Expose for the warm glow on your face; keep ambient room dim for dramatic depth.",
                "background": "Dark warm interior with out-of-focus string lights.",
                "camera": "Fast aperture f/1.8–f/2.2, ISO 400–800, steady hands.",
                "editing": {"filter_name": "cinematic", "label": "Cinematic Warm Shadows"},
            },
        ],
    },
    "nature_photography": {
        "label": "Nature Photography",
        "tagline": "Organic textures, dappled canopy light & serene greens",
        "concepts": [
            {
                "title": "Framed Through Foliage",
                "pose": "Stand two steps behind soft leaves or wildflowers so petals blur in the foreground.",
                "lighting": "Backlit morning sun filtering through leaves.",
                "background": "Lush park greenery or misty garden path.",
                "camera": "2x–3x telephoto compression to melt foreground leaves into bokeh.",
                "editing": {"filter_name": "natural_look", "label": "Natural Look"},
            },
            {
                "title": "Dewdrop Macro Story",
                "pose": "Shoot low at leaf-level to capture morning droplets or tiny blooms against distant trees.",
                "lighting": "Early morning directional sunlight.",
                "background": "Soft dark green shadows to make bright droplets sparkle.",
                "camera": "Macro mode or closest focus distance + gentle crop.",
                "editing": {"filter_name": "cool_tone", "label": "Cool Crisp Morning"},
            },
        ],
    },
    "rainy_day": {
        "label": "Rainy-Day Photography",
        "tagline": "Moody reflections, umbrella silhouettes & cozy window droplets",
        "concepts": [
            {
                "title": "Puddle Mirror Reflection",
                "pose": "Walk past a rain puddle holding a clear or dark umbrella.",
                "lighting": "Overcast cool daylight or glowing evening streetlamps reflecting in water.",
                "background": "Wet asphalt, neon signs, or leafy avenue.",
                "camera": "Flip your phone upside down so the lens sits 2 cm above the puddle!",
                "editing": {"filter_name": "cool_tone", "label": "Cool Rainy Mood"},
            },
            {
                "title": "Raindrop Window Portrait",
                "pose": "Sit behind a rain-streaked glass window looking thoughtfully outside.",
                "lighting": "Soft overcast sky outside; no indoor flash.",
                "background": "Blurred rainy street lights outside.",
                "camera": "Focus manually on either the raindrops or your eyes for two distinct stories.",
                "editing": {"filter_name": "cinematic", "label": "Cinematic Moody Slate"},
            },
        ],
    },
    "sunset_photography": {
        "label": "Sunset Photography",
        "tagline": "Amber rim light, long shadows & glowing skies",
        "concepts": [
            {
                "title": "Golden Rim Silhouette",
                "pose": "Stand in crisp side profile so your nose, lashes, and hair outline cleanly against the sky.",
                "lighting": "Place the setting sun just behind your shoulder; lower exposure (-0.8 EV) for rich sky colour.",
                "background": "Open rooftop, hilltop, or beach horizon.",
                "camera": "Slightly low angle looking up toward the sky gradient.",
                "editing": {"filter_name": "warm_tone", "label": "Golden Hour Warmth"},
            },
            {
                "title": "Sunlit Cheek Strip",
                "pose": "Turn your face directly toward the last 10 minutes of sun while standing in building shadow.",
                "lighting": "Narrow warm beam of late sun across eyes.",
                "background": "Deep shaded doorway or dark wall behind you.",
                "camera": "Tight headshot, expose for the bright strip of skin.",
                "editing": {"filter_name": "portrait_glow", "label": "Portrait Glow"},
            },
        ],
    },
    "college_memories": {
        "label": "College Memories",
        "tagline": "Authentic campus frames, library light & carefree laughter",
        "concepts": [
            {
                "title": "Corridor Leading Lines",
                "pose": "Walk away then glance back over your shoulder down a sunlit college hallway.",
                "lighting": "Rhythmic window light along the corridor.",
                "background": "Symmetrical arches, lockers, or classroom doors creating leading lines.",
                "camera": "Centered 1x wide or 2x portrait lens.",
                "editing": {"filter_name": "retro", "label": "90s Retro Campus"},
            },
            {
                "title": "Library Desk Aesthetic",
                "pose": "Candid profile reading or writing with headphones on.",
                "lighting": "Soft table lamp + window daylight.",
                "background": "Stacked books and warm wooden shelves.",
                "camera": "Shoot from across the table through a shelf edge.",
                "editing": {"filter_name": "vintage", "label": "Vintage Film"},
            },
        ],
    },
    "festival_photography": {
        "label": "Festival Photography",
        "tagline": "Sparkling bokeh, vibrant fabrics & celebratory motion",
        "concepts": [
            {
                "title": "Fairy-Light Foreground Bokeh",
                "pose": "Smile gently while holding a string of warm fairy lights close to the camera lens.",
                "lighting": "Warm festival lights + soft fill light on face (avoid harsh phone flash).",
                "background": "Festive decor, lanterns, or night balcony.",
                "camera": "f/1.8–f/2.2 portrait mode so foreground lights turn into golden orbs.",
                "editing": {"filter_name": "purple_aesthetic", "label": "Purple Festive Glow"},
            },
            {
                "title": "Colour & Motion Freeze",
                "pose": "Spin gently in festive attire or toss confetti/flower petals upward.",
                "lighting": "Bright late afternoon sun for crisp colour saturation.",
                "background": "Clean neutral wall or open terrace.",
                "camera": "Shutter 1/640s or burst mode.",
                "editing": {"filter_name": "natural_look", "label": "Vibrant Natural"},
            },
        ],
    },
    "creative_portrait": {
        "label": "Creative Portrait Concepts",
        "tagline": "Editorial shadows, mirrors & expressive visual storytelling",
        "concepts": [
            {
                "title": "Venetian Blind / Leaf Shadow Art",
                "pose": "Close-up portrait with relaxed lips and hand resting near collarbone.",
                "lighting": "Direct afternoon sun passing through blinds, lace, or palm leaves onto the face.",
                "background": "Plain wall that catches matching shadow stripes.",
                "camera": "Expose for the brightest stripes on the skin.",
                "editing": {"filter_name": "black_and_white", "label": "Editorial Black & White"},
            },
            {
                "title": "Pocket Mirror Sky Frame",
                "pose": "Hold a small handheld mirror tilted to reflect your eye or the lavender sunset sky.",
                "lighting": "Open sky shade.",
                "background": "Soft meadow or neutral studio wall.",
                "camera": "Focus tightly on the reflection inside the mirror.",
                "editing": {"filter_name": "purple_aesthetic", "label": "Purple Aesthetic"},
            },
        ],
    },
}


# ---------------- Smart Photography Challenges & Badges ----------------

DAILY_CHALLENGES: list[dict[str, Any]] = [
    {
        "id": "ch_shadow",
        "title": "Capture a Beautiful Shadow",
        "prompt": "Find crisp afternoon sunlight passing through leaves, stairs, blinds, or a window frame and compose a shot where shadow becomes the main subject.",
        "skill": "Lighting",
        "xp": 35,
        "tip": "Tap the brightest highlight on your screen and slide exposure down slightly so shadows turn deep and velvety.",
        "badge_id": "badge_shadow",
    },
    {
        "id": "ch_reflection",
        "title": "Take a Creative Reflection Photo",
        "prompt": "Capture a person, building, or sky reflected in a puddle, mirror, sunglasses, coffee cup, or glass window.",
        "skill": "Composition",
        "xp": 35,
        "tip": "Place your lens very close to the reflective surface and lock focus on the reflection rather than the surface texture.",
        "badge_id": "badge_reflection",
    },
    {
        "id": "ch_nature",
        "title": "Capture a Nature-Inspired Photograph",
        "prompt": "Photograph leaves, petals, clouds, or trees using foreground framing or backlighting to reveal hidden texture.",
        "skill": "Lighting",
        "xp": 30,
        "tip": "Look for light shining *through* translucent leaves rather than flat front light.",
        "badge_id": "badge_nature",
    },
    {
        "id": "ch_angle",
        "title": "Try a New Camera Angle",
        "prompt": "Skip eye-level! Shoot from ground level looking up, or straight overhead (flat-lay / bird's-eye), to transform an ordinary scene.",
        "skill": "Angles",
        "xp": 35,
        "tip": "Use your gridlines to keep architectural or table edges intentionally aligned.",
        "badge_id": "badge_angle",
    },
    {
        "id": "ch_story",
        "title": "Create a Storytelling Photograph",
        "prompt": "Capture a single frame with a clear emotion or narrative—two coffee cups, hands holding an heirloom, or footsteps after rain.",
        "skill": "Storytelling",
        "xp": 40,
        "tip": "Include one foreground clue and one background context element without clutter.",
        "badge_id": "badge_story",
    },
    {
        "id": "ch_lavender_edit",
        "title": "Craft a Signature Colour Grade",
        "prompt": "Take a moody or twilight photo and grade it in Filter Studio using Purple Aesthetic or Cinematic, then save the recipe.",
        "skill": "Editing",
        "xp": 30,
        "tip": "Keep intensity around 85–100% and add a gentle 15–25% vignette to anchor the subject.",
        "badge_id": "badge_alchemist",
    },
]

BADGES: list[dict[str, Any]] = [
    {"id": "badge_shadow", "name": "Shadow Hunter", "icon": "🌗", "desc": "Completed the Beautiful Shadow challenge"},
    {"id": "badge_reflection", "name": "Reflection Artist", "icon": "🪞", "desc": "Completed the Creative Reflection challenge"},
    {"id": "badge_nature", "name": "Light & Leaf Whisperer", "icon": "🌿", "desc": "Completed the Nature-Inspired challenge"},
    {"id": "badge_angle", "name": "Angle Explorer", "icon": "📐", "desc": "Mastered a bold new camera perspective"},
    {"id": "badge_story", "name": "Visual Storyteller", "icon": "📖", "desc": "Captured a narrative storytelling frame"},
    {"id": "badge_alchemist", "name": "Filter Alchemist", "icon": "🎨", "desc": "Saved custom colour grading or completed editing challenge"},
    {"id": "badge_pro", "name": "PhotoMate Studio Pro", "icon": "✨", "desc": "Earned 150+ Studio XP across challenges & journal"},
]


def get_daily_challenge_bundle(progress: dict[str, Any]) -> dict[str, Any]:
    completed_ids = set(progress.get("completed_ids", []))
    day_index = datetime.now().timetuple().tm_yday % len(DAILY_CHALLENGES)
    featured = DAILY_CHALLENGES[day_index]

    unlocked_badges = []
    for badge in BADGES:
        if badge["id"] == "badge_pro":
            unlocked = progress.get("total_xp", 0) >= 150
        elif badge["id"] == "badge_alchemist":
            unlocked = ("ch_lavender_edit" in completed_ids) or (progress.get("recipe_count", 0) >= 2)
        else:
            matching_ch = next((c["id"] for c in DAILY_CHALLENGES if c["badge_id"] == badge["id"]), None)
            unlocked = matching_ch in completed_ids
        unlocked_badges.append({**badge, "unlocked": unlocked})

    challenges_out = [
        {**ch, "completed": ch["id"] in completed_ids, "is_today_pick": ch["id"] == featured["id"]}
        for ch in DAILY_CHALLENGES
    ]
    return {
        "today_challenge": {**featured, "completed": featured["id"] in completed_ids},
        "challenges": challenges_out,
        "badges": unlocked_badges,
        "progress": progress,
    }


# ---------------- Outfit & Colour Stylist ----------------

BACKGROUND_PALETTES: dict[str, dict[str, Any]] = {
    "garden": {
        "bg_label": "Lush Garden / Nature",
        "best_colours": [
            {"name": "Soft Lavender", "hex": "#c8b6ff"},
            {"name": "Ivory Cream", "hex": "#faf6ee"},
            {"name": "Terracotta Peach", "hex": "#e07a5f"},
            {"name": "Butter Yellow", "hex": "#f6d365"},
        ],
        "avoid": "Neon greens (clashes with foliage) or muddy camouflage tones.",
        "coordination_tip": "Lavender, cream, and warm terracotta pop cleanly against deep green leaves without overpowering skin tones.",
    },
    "cafe": {
        "bg_label": "Warm Café / Wooden Interior",
        "best_colours": [
            {"name": "Espresso Brown", "hex": "#4a3228"},
            {"name": "Lilac Mist", "hex": "#dcd0ff"},
            {"name": "Oatmeal Beige", "hex": "#e8dfd1"},
            {"name": "Charcoal Black", "hex": "#18181b"},
        ],
        "avoid": "Overly busy neon prints that fight cozy warm wood lighting.",
        "coordination_tip": "Monochrome neutrals or soft lilac create an effortless editorial look against warm wooden café tones.",
    },
    "heritage": {
        "bg_label": "Heritage / Sandstone / Temple",
        "best_colours": [
            {"name": "Deep Plum", "hex": "#4c1d95"},
            {"name": "Emerald Jewel", "hex": "#065f46"},
            {"name": "Crimson Rose", "hex": "#9f1239"},
            {"name": "Pearl White", "hex": "#f8fafc"},
        ],
        "avoid": "Dull beige that blends invisibly into sandstone walls.",
        "coordination_tip": "Rich jewel tones—deep plum, emerald, or ruby—create regal contrast against warm stone architecture.",
    },
    "beach": {
        "bg_label": "Beach / Sunset Horizon",
        "best_colours": [
            {"name": "Pure White", "hex": "#ffffff"},
            {"name": "Lavender Blue", "hex": "#a5b4fc"},
            {"name": "Coral Sunset", "hex": "#fb7185"},
            {"name": "Sky Linen", "hex": "#bae6fd"},
        ],
        "avoid": "Heavy black wool or stiff dark formal fabrics at midday.",
        "coordination_tip": "Flowy linen in white, lavender-blue, or soft coral catches sea breeze beautifully in sunset rim light.",
    },
    "studio": {
        "bg_label": "Minimal Studio / Urban Night",
        "best_colours": [
            {"name": "Jet Black", "hex": "#09090b"},
            {"name": "Electric Lavender", "hex": "#a78bfa"},
            {"name": "Crisp White", "hex": "#f9fafb"},
            {"name": "Slate Silver", "hex": "#94a3b8"},
        ],
        "avoid": "Tiny micro-stripes that can cause moiré patterns on digital sensors.",
        "coordination_tip": "Structured black + lavender accents look crisp and gallery-ready under studio key lights.",
    },
}

STYLE_GUIDES: dict[str, dict[str, Any]] = {
    "traditional": {
        "outfit_ideas": [
            "Flowy organza or chiffon saree / lehenga in pastel lavender or ivory with subtle zari border.",
            "Tailored silk kurta with textured stole or Nehru jacket for clean layered shoulders.",
            "Chikankari or embroidered cotton kurta paired with relaxed palazzo or straight trousers.",
        ],
        "accessories": [
            "Oxidized silver jhumkas or pearl studs (catches window light near cheekbones).",
            "Minimalist metallic watch or stacked glass bangles matching your accent colour.",
            "Embroidered mojris / kolhapuris for full-length poses.",
        ],
    },
    "western": {
        "outfit_ideas": [
            "Crisp oversized blazer over fitted monochrome tee and high-waist tailored trousers.",
            "Flowy midi slip dress or knit cardigan paired with ankle boots.",
            "Structured denim jacket layered over soft pastel ribbed top.",
        ],
        "accessories": [
            "Fine layered gold or silver chain necklace + small hoops.",
            "Retro rectangular sunglasses (great prop to hold or rest on head for candid frames).",
            "Structured mini bag in contrasting neutral tone.",
        ],
    },
    "college": {
        "outfit_ideas": [
            "Relaxed linen shirt (sleeves rolled to mid-forearm) over white tee and straight denim.",
            "Varsity / cropped hoodie with pleated skirt or wide-leg cargos and clean sneakers.",
            "Soft pastel knit vest layered over crisp collared shirt for timeless campus aesthetic.",
        ],
        "accessories": [
            "Over-ear headphones or canvas tote bag as natural hand props.",
            "Minimalist analog wristwatch and scrunchies/claw clip.",
            "Clean white or monochrome sneakers (keeps full-body framing tidy).",
        ],
    },
    "festival": {
        "outfit_ideas": [
            "Jewel-toned velvet or silk ensemble (deep purple, wine, or emerald) with metallic accents.",
            "Indo-western draped skirt with mirror-work or sequined crop blouse.",
            "Bandhani or foil-print kurta paired with warm ivory dhoti/churidar.",
        ],
        "accessories": [
            "Statement chandbalis, potli clutch, or ornate brooch.",
            "Warm fairy lights or brass diya prop for evening glow portraits.",
            "Subtle shimmer highlighter on cheekbones and collarbone.",
        ],
    },
}


def build_stylist_recommendation(
    *,
    category: str,
    occasion: str,
    background: str,
    skin_undertone: str,
    mood: str,
) -> dict[str, Any]:
    bg_data = BACKGROUND_PALETTES.get(background, BACKGROUND_PALETTES["garden"])
    style_data = STYLE_GUIDES.get(category, STYLE_GUIDES["traditional"])

    undertone_tip = {
        "warm": "Warm gold jewelry, terracotta, olive, mustard, and warm cream make warm undertones glow.",
        "cool": "Silver/pearl jewelry, lavender, icy blue, emerald, and crisp white flatter cool undertones.",
        "neutral": "Both gold and silver work effortlessly—try lavender + charcoal or ivory + plum for editorial contrast.",
    }.get(skin_undertone, "Balanced tones like soft lavender, ivory, and deep purple photograph beautifully on every skin tone.")

    return {
        "headline": f"{category.title()} Styling for {bg_data['bg_label']}",
        "occasion": occasion,
        "mood": mood,
        "colour_palette": bg_data["best_colours"],
        "avoid_note": bg_data["avoid"],
        "background_coordination": bg_data["coordination_tip"],
        "undertone_note": undertone_tip,
        "outfit_ideas": style_data["outfit_ideas"],
        "accessories": style_data["accessories"],
        "recommended_filter": "purple_aesthetic" if mood in ("dreamy", "moody") else "warm_tone" if mood == "golden" else "natural_look",
    }
