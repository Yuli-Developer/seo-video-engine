"""
SEO Video Engine — configuration.
Finds keywords ranking position 11-30 (page 2), validates with Google Trends,
auto-generates YouTube videos to push them to page 1.
"""

import os
from dotenv import load_dotenv
load_dotenv()

# ── Google APIs ──────────────────────────────────────────────────────────────
GEMINI_API_KEY        = os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL          = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
YOUTUBE_CLIENT_SECRETS = os.getenv("YOUTUBE_CLIENT_SECRETS", "client_secrets.json")
YOUTUBE_TOKEN_PATH    = os.getenv("YOUTUBE_TOKEN_PATH", "token_seo.pickle")

# Search Console OAuth (same client_secrets.json, separate token)
GSC_TOKEN_PATH        = os.getenv("GSC_TOKEN_PATH", "token_gsc.pickle")

# ── Target website ───────────────────────────────────────────────────────────
# The domain connected to Google Search Console
TARGET_DOMAIN         = os.getenv("TARGET_DOMAIN", "")  # e.g. "https://yourdomain.com"

# ── Keyword opportunity filters ──────────────────────────────────────────────
MIN_POSITION          = float(os.getenv("MIN_POSITION", "8"))    # rank worse than 8
MAX_POSITION          = float(os.getenv("MAX_POSITION", "35"))   # rank better than 35
MIN_IMPRESSIONS       = int(os.getenv("MIN_IMPRESSIONS", "50"))  # at least 50 monthly impressions
MIN_TREND_INTEREST    = int(os.getenv("MIN_TREND_INTEREST", "20")) # Google Trends score 0-100

# ── Pipeline ─────────────────────────────────────────────────────────────────
VIDEOS_PER_RUN        = int(os.getenv("VIDEOS_PER_RUN", "1"))
DAYS_LOOKBACK         = int(os.getenv("DAYS_LOOKBACK", "90"))     # GSC data window
MIN_VIRAL_SCORE       = float(os.getenv("MIN_VIRAL_SCORE", "1.5"))

# ── Rendering ────────────────────────────────────────────────────────────────
VIDEO_DIR             = "output/videos"
SHORTS_DIR            = "output/shorts"
IMAGES_DIR            = "output/images"
THUMB_DIR             = "output/thumbnails"
FPS                   = 30
VIDEO_WIDTH           = 1920
VIDEO_HEIGHT          = 1080
SHORTS_WIDTH          = 1080
SHORTS_HEIGHT         = 1920
VIDEO_BITRATE         = "6000k"
AUDIO_BITRATE         = "192k"
SHORTS_ONLY           = True   # produce Shorts by default
SCENES_PER_VIDEO      = 4

# ── Image generation ─────────────────────────────────────────────────────────
USE_COMFYUI           = False
COMFYUI_URL           = os.getenv("COMFYUI_URL", "http://127.0.0.1:8188")
IMAGE_TIER            = "pollinations"
PEXELS_API_KEY        = os.getenv("PEXELS_API_KEY", "")

# ── Storage ───────────────────────────────────────────────────────────────────
DB_PATH               = os.getenv("DB_PATH", "data/seo_engine.db")

# ── Channel style ─────────────────────────────────────────────────────────────
DEFAULT_STYLE         = "educational"
NARRATOR_STYLES       = ["educational", "conversational", "enthusiastic"]
TOP_STORIES_POOL      = 5

# ── Music ─────────────────────────────────────────────────────────────────────
MUSIC_DIR             = os.getenv("MUSIC_DIR", "../breaking-weird-v2/assets/music")

NEWSAPI_KEY           = os.getenv("NEWSAPI_KEY", "")
REDDIT_CLIENT_ID      = os.getenv("REDDIT_CLIENT_ID", "")
REDDIT_CLIENT_SECRET  = os.getenv("REDDIT_CLIENT_SECRET", "")
REDDIT_USER_AGENT     = os.getenv("REDDIT_USER_AGENT", "seo-video-engine")
VIRAL_WEIGHTS         = {"keyword": 0.5, "trend": 0.3, "competition": 0.2}
