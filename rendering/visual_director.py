"""
Visual Director — SEO Video Engine.
Style: Clean educational infographic — charts, data, clean environments.
No human faces. Think MrBeast educational + Kurzgesagt clean aesthetic.
"""

import os
import time
import random
import logging
import urllib.parse
import requests
from config.settings import IMAGES_DIR, USE_COMFYUI, COMFYUI_URL, IMAGE_TIER, SCENES_PER_VIDEO

logger = logging.getLogger(__name__)

CHANNEL_STYLE_BASE = (
    "clean modern educational infographic aesthetic, "
    "crisp professional data visualization, "
    "minimalist flat design with bold accent colors, "
    "floating charts, graphs, and statistics on clean backgrounds, "
    "Kurzgesagt-inspired educational visual style, "
    "bright blue and white color palette with orange accents, "
    "3D rendered data charts floating in space, "
    "clean sans-serif typography graphics, "
    "modern motion graphics aesthetic, "
    "professional corporate explainer video style, "
    "sharp focus, clean composition, high contrast, "
    "8k UHD clean render, studio lighting, "
    "Bloomberg data visualization aesthetic"
)

CHANNEL_NEGATIVE = (
    "human face, person, people, portrait, face, man, woman, human, "
    "distorted anatomy, ugly face, deformed hands, "
    "dark, gloomy, scary, horror, grunge, dirty, messy, "
    "low quality, blurry, cartoon cute, childish, "
    "watermark, logo, text errors, typo, pixelated, "
    "stock image quality, boring, flat boring image, cheap render, "
    "anime, manga, painting, sketch"
)

CAMERA_ANGLES = [
    "wide shot of floating 3D bar charts on clean white background",
    "overhead view of data dashboard with colorful metrics",
    "dramatic low angle of rising graph arrow pointing upward",
    "wide cinematic shot of financial data visualization in space",
    "clean top-down flat lay of infographic elements",
    "wide shot of interconnected concept nodes on dark background",
    "dramatic perspective of ascending staircase made of dollar coins",
    "clean wide shot of pie charts and statistics floating",
    "aerial view of organized data grid with glowing cells",
    "wide shot of 3D rendered growth chart against clean backdrop",
]

LIGHTING = [
    "bright clean studio lighting with soft shadows",
    "cool blue tech lighting with white highlights",
    "warm orange accent lighting on clean white background",
    "dramatic spotlight on floating data charts",
    "soft diffused professional studio lighting",
    "gradient blue to white background lighting",
    "cinematic side lighting on 3D data elements",
    "clean flat lighting for infographic clarity",
    "high contrast bold lighting for impact",
    "natural bright daylight on clean modern surface",
]

MOODS = [
    "exciting educational discovery",
    "clear and empowering knowledge",
    "surprising data revelation",
    "actionable financial insight",
    "mind-blowing statistic unveiled",
    "simple truth made clear",
    "powerful information revealed",
    "game-changing knowledge shared",
    "essential fact everyone needs",
    "hidden truth finally explained",
]

BOOSTERS = [
    "Kurzgesagt visual style", "Bloomberg data visualization",
    "clean motion graphics aesthetic", "professional explainer video",
    "MrBeast educational thumbnail style", "Vox media visual quality",
    "clean corporate infographic", "modern data journalism",
    "award-winning educational design", "crisp 8k render quality",
    "minimalist bold design", "professional broadcast graphics",
    "TED talk visual aesthetic", "clean YouTube educational style",
]


def _build_prompt(scene: dict, portrait: bool = False) -> str:
    scene_num = scene.get("scene_number", 1)
    desc      = scene.get("storyboard_description", scene.get("narration_segment", ""))
    narration = scene.get("narration_segment", "")
    keyword   = scene.get("seo_keyword", "")

    headline = narration.split(".")[0].strip().upper()[:60]

    camera   = CAMERA_ANGLES[(scene_num - 1) % len(CAMERA_ANGLES)]
    light    = LIGHTING[(scene_num - 1) % len(LIGHTING)]
    mood     = MOODS[(scene_num - 1) % len(MOODS)]
    rng      = random.Random(scene_num * 11)
    boosters = ", ".join(rng.sample(BOOSTERS, 4))

    composition = (
        "VERTICAL 9:16 PORTRAIT COMPOSITION, tall narrow frame, "
        "centered content, optimized for mobile full screen, "
    ) if portrait else ""

    return (
        f"{CHANNEL_STYLE_BASE}, "
        f"{composition}"
        f'TOPIC: "{headline}", '
        f"scene showing {desc}, "
        f"clean educational data visualization, charts and infographics, "
        f"NO human faces, NO people, data and environments only, "
        f"camera: {camera}, lighting: {light}, mood: {mood}, "
        f"crisp clean render, professional quality, {boosters}"
    )


def _pollinations_generate(prompt, path, width, height, seed, negative=""):
    encoded   = urllib.parse.quote(prompt)
    neg_param = f"&negative={urllib.parse.quote(negative)}" if negative else ""
    url = f"https://image.pollinations.ai/prompt/{encoded}?width={width}&height={height}&nologo=true&model=flux&seed={seed}{neg_param}"
    for attempt, wait in enumerate([30, 60, 90]):
        try:
            r = requests.get(url, timeout=120)
            r.raise_for_status()
            if len(r.content) < 5000:
                raise ValueError(f"Too small")
            with open(path, "wb") as f:
                f.write(r.content)
            return True
        except Exception as e:
            logger.warning(f"Pollinations {attempt+1}/3: {e} — waiting {wait}s")
            if attempt < 2:
                time.sleep(wait)
    return False


def _gradient_fallback(path, scene_num, width, height):
    from PIL import Image, ImageDraw
    img = Image.new("RGB", (width, height), "#0066CC")
    ImageDraw.Draw(img).text((width//2, height//2), f"Scene {scene_num}", fill="#FFFFFF", anchor="mm")
    img.save(path)


def generate_scene_image(scene, run_id, characters="", width=1792, height=1024, style="seo_educational", portrait=False):
    os.makedirs(IMAGES_DIR, exist_ok=True)
    scene_num = scene["scene_number"]
    path = os.path.join(IMAGES_DIR, f"{run_id}_scene_{scene_num:02d}.png")
    logger.info(f"Scene {scene_num}: seo-educational clean infographic {'[portrait]' if portrait else ''}")
    if not _pollinations_generate(_build_prompt(scene, portrait), path, width, height, scene_num * 42, CHANNEL_NEGATIVE):
        _gradient_fallback(path, scene_num, width, height)
    return path


def generate_all_images(story, run_id, width=1792, height=1024):
    portrait = False
    if story.get("shorts_only"):
        width, height, portrait = 1080, 1920, True
    image_paths = []
    for scene in story["scenes"]:
        scene["seo_keyword"] = story.get("seo_keyword", "")
        image_paths.append(generate_scene_image(scene, run_id, "", width, height, portrait=portrait))
        time.sleep(15)
    story["image_paths"] = image_paths
    logger.info(f"Generated {len(image_paths)} images [seo-educational style]")
    return image_paths
