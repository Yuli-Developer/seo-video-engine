"""
YouTube Publisher — SEO Video Engine.
Uploads educational Shorts optimised for SEO keyword targeting.
"""

import re
import os
import pickle
import logging
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from config.settings import YOUTUBE_CLIENT_SECRETS, YOUTUBE_TOKEN_PATH

logger = logging.getLogger(__name__)

SCOPES = [
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube",
]

BASE_TAGS = [
    "how to", "explained", "guide", "tips", "facts",
    "learn", "education", "shorts", "viral facts",
]


def _trim_tags(tags: list) -> list:
    result, total = [], 0
    for t in tags:
        t = re.sub(r"[^a-zA-Z0-9 ._-]", "", t.replace("#", "")).strip()
        if not t or len(t) > 30:
            continue
        if total + len(t) + 1 <= 498:
            result.append(t)
            total += len(t) + 1
    return result


def _get_service():
    creds = None
    if os.path.exists(YOUTUBE_TOKEN_PATH):
        with open(YOUTUBE_TOKEN_PATH, "rb") as f:
            creds = pickle.load(f)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow  = InstalledAppFlow.from_client_secrets_file(YOUTUBE_CLIENT_SECRETS, SCOPES)
            creds = flow.run_local_server(port=0)
        with open(YOUTUBE_TOKEN_PATH, "wb") as f:
            pickle.dump(creds, f)
    return build("youtube", "v3", credentials=creds)


def _upload_video(youtube, video_path, body):
    media   = MediaFileUpload(video_path, mimetype="video/mp4", resumable=True, chunksize=10*1024*1024)
    request = youtube.videos().insert(part=",".join(body.keys()), body=body, media_body=media)
    response = None
    while response is None:
        status, response = request.next_chunk()
        if status:
            logger.info(f"Upload: {int(status.progress()*100)}%")
    return response["id"]


def _build_description(story: dict, is_shorts: bool = False) -> str:
    keyword = story.get("seo_keyword", story.get("keyword", ""))
    hook    = story.get("description_hook", story.get("hook", ""))
    url     = story.get("url", "")
    return f"""{hook}

If you found this helpful, search "{keyword}" to find more content like this.

{url}

---
New educational videos daily. Subscribe for more facts and guides.

#{keyword.replace(' ', '')} #Shorts #HowTo #Facts #Learn"""


def publish_shorts(story: dict, run_id: str) -> str | None:
    shorts_path = story.get("shorts_path")
    if not shorts_path or not os.path.exists(shorts_path):
        logger.warning("No Shorts file found")
        return None

    youtube  = _get_service()
    keyword  = story.get("seo_keyword", story.get("keyword", ""))
    title    = f"{story.get('youtube_title', story['title'])[:90]} #Shorts"
    # Build keyword-rich tags: exact keyword first (highest weight), then related
    kw_tags  = [keyword] + [w for w in keyword.split() if len(w) > 3]
    tags     = _trim_tags(kw_tags + story.get("tags", []) + BASE_TAGS)

    body = {
        "snippet": {
            "title":           title,
            "description":     _build_description(story, is_shorts=True),
            "tags":            tags,
            "categoryId":      "27",  # Education
            "defaultLanguage": "en",
        },
        "status": {
            "privacyStatus":           "public",
            "madeForKids":             False,
            "selfDeclaredMadeForKids": False,
        },
    }

    logger.info(f"Uploading SEO Short: {title}")
    video_id = _upload_video(youtube, shorts_path, body)
    logger.info(f"Uploaded: https://www.youtube.com/shorts/{video_id}")
    story["shorts_video_id"]  = video_id
    story["shorts_video_url"] = f"https://www.youtube.com/shorts/{video_id}"
    return video_id
