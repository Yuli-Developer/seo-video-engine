"""
SEO-optimised script generator.
Creates educational YouTube Short scripts targeting specific keywords.
Naturally weaves the keyword into title, hook, and narration for SEO.
"""

import os
import json
import logging
from google import genai
from config.settings import GEMINI_API_KEY, GEMINI_MODEL, SCENES_PER_VIDEO

logger = logging.getLogger(__name__)
client = genai.Client(api_key=GEMINI_API_KEY)

SCRIPT_PROMPT = """You are a YouTube SEO expert creating a viral educational Short.

TARGET KEYWORD: "{keyword}"
TOPIC: "{title}"
CONTEXT: {summary}

Create a script that:
1. NATURALLY uses the exact keyword "{keyword}" in the first 3 seconds (hook)
2. Delivers 3-5 genuinely useful facts a viewer would search for
3. Ends with a reason to visit the website/channel for more

Return ONLY valid JSON:
{{
  "youtube_title": "60-char SEO title containing the exact keyword",
  "hook": "First sentence — contains the keyword, creates curiosity, under 15 words",
  "narration": "Full 60-80 word script. Natural, conversational, educational. Keyword appears 2-3 times.",
  "shorts_narration": "Same as narration (used for Shorts)",
  "scenes": [
    {{
      "scene_number": 1,
      "narration_segment": "sentence for this scene",
      "storyboard_description": "visual description — NO people, focus on data/charts/environments",
      "motion_effect": "ken_burns_zoom_in"
    }}
  ],
  "tags": ["keyword phrase", "related term 1", "related term 2"],
  "title_variants": [
    "Title variant 1 with keyword",
    "Title variant 2 with keyword",
    "Title variant 3 with keyword",
    "Title variant 4 with keyword"
  ],
  "description_hook": "2-sentence video description starting with the keyword",
  "visual_style": "seo_educational",
  "characters": "",
  "seo_keyword": "{keyword}"
}}

Rules:
- scenes array must have exactly {n_scenes} items
- motion_effect must be one of: ken_burns_zoom_in, ken_burns_zoom_out, pan_right, pan_left
- NO human faces in storyboard descriptions
- Keep narration under 85 words total
"""


def generate_script(story: dict, style: str = "educational") -> dict:
    keyword = story.get("keyword", story["title"])
    prompt  = SCRIPT_PROMPT.format(
        keyword=keyword,
        title=story["title"],
        summary=story.get("summary", "")[:300],
        n_scenes=SCENES_PER_VIDEO,
    )

    try:
        resp = client.models.generate_content(model=GEMINI_MODEL, contents=prompt)
        raw  = resp.text.strip()
        if raw.startswith("```"):
            raw = raw.split("```")[1]
            if raw.startswith("json"):
                raw = raw[4:]
        data = json.loads(raw.strip())
    except Exception as e:
        logger.error(f"Script generation failed: {e}")
        # Minimal fallback
        data = {
            "youtube_title":    story["title"][:60],
            "hook":             f"Here's what you need to know about {keyword}.",
            "narration":        f"If you've been searching for {keyword}, here are the key facts. {story.get('summary', '')[:200]}",
            "shorts_narration": f"If you've been searching for {keyword}, here are the key facts.",
            "scenes":           [{"scene_number": i+1, "narration_segment": f"Fact {i+1} about {keyword}.", "storyboard_description": f"Data visualization about {keyword}", "motion_effect": "ken_burns_zoom_in"} for i in range(SCENES_PER_VIDEO)],
            "tags":             [keyword, "how to", "guide"],
            "title_variants":   [story["title"][:60]] * 4,
            "description_hook": f"{keyword.title()} explained simply.",
            "visual_style":     "seo_educational",
            "characters":       "",
            "seo_keyword":      keyword,
        }

    story.update(data)
    story["narration"]        = data.get("narration", "")
    story["shorts_narration"] = data.get("shorts_narration", data.get("narration", ""))
    story["scenes"]           = data.get("scenes", [])
    story["seo_keyword"]      = keyword

    logger.info(f"Script ready [{style}]: {len(story['scenes'])} scenes | keyword: {keyword}")
    return story
