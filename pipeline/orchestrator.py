"""
SEO Video Engine — Pipeline Orchestrator.
discover keywords → validate trends → script → images → voice → compose → upload
"""

import logging
from datetime import datetime
from discovery.engine          import run_discovery
from ai.script_generator       import generate_script
from rendering.visual_director import generate_all_images
from rendering.kling_engine    import generate_all_kling_videos
from rendering.caption_engine  import prepare_voiceover
from rendering.audio_engine    import get_music_track
from rendering.video_composer  import compose_shorts
from thumbnails.thumbnail_engine import generate_thumbnails
from publishing.youtube_publisher import publish_shorts
from storage.database          import init_db, save_story, mark_used, save_run, update_run
from config.settings           import DEFAULT_STYLE

logger = logging.getLogger(__name__)


def run_pipeline(upload: bool = True) -> dict:
    run_id = datetime.now().strftime("%Y%m%d_%H%M%S")
    logger.info(f"{'='*60}")
    logger.info(f"SEO Video Engine — run: {run_id}")
    logger.info(f"{'='*60}")

    init_db()

    # 1. Discover keyword opportunities
    logger.info("Step 1: Finding keyword opportunities...")
    stories = run_discovery()
    if not stories:
        logger.error("No keyword opportunities found.")
        return {"error": "no_stories"}

    story = stories[0]
    save_story(story)
    save_run(run_id, story_title=story["title"],
             narrator_style=DEFAULT_STYLE,
             viral_score=story.get("opportunity_score", 0),
             status="running")
    logger.info(f"Target keyword: [{story.get('opportunity_score',0):.1f}] {story['keyword']}")

    try:
        # 2. Generate SEO script
        logger.info(f"Step 2: Generating SEO script for '{story['keyword']}'...")
        story = generate_script(story, style=DEFAULT_STYLE)
        story["shorts_only"] = True

        # 3. Generate images
        logger.info("Step 3: Generating educational images...")
        generate_all_images(story, run_id)
        generate_all_kling_videos(story, run_id)

        # 4. Voiceover
        logger.info("Step 4: Generating voiceover...")
        audio, _, chunks = prepare_voiceover(story["narration"], run_id, suffix="_shorts")
        story["shorts_audio_path"]     = audio
        story["shorts_caption_chunks"] = chunks

        # 5. Music
        logger.info("Step 5: Getting background music...")
        music = get_music_track()

        # 6. Compose Shorts
        logger.info("Step 6: Composing Short...")
        compose_shorts(story, audio, music, run_id)

        # 7. Thumbnail
        logger.info("Step 7: Generating thumbnail...")
        generate_thumbnails(story, run_id)

        result = {
            "run_id":   run_id,
            "keyword":  story["keyword"],
            "title":    story.get("youtube_title", story["title"]),
            "score":    story.get("opportunity_score", 0),
            "trend":    story.get("trend_score", 0),
            "position": story.get("position"),
        }

        # 8. Upload
        if upload and story.get("shorts_path"):
            logger.info("Step 8: Uploading to YouTube...")
            vid_id = publish_shorts(story, run_id)
            if vid_id:
                result["shorts_url"] = story.get("shorts_video_url")
                result["youtube_id"] = vid_id

        mark_used(story["url"])
        update_run(run_id, shorts_url=result.get("shorts_url",""),
                   finished_at=datetime.utcnow().isoformat(), status="done")

        logger.info(f"{'='*60}")
        logger.info(f"Done: {result.get('shorts_url','no upload')}")
        logger.info(f"{'='*60}")
        return result

    except Exception as e:
        import traceback
        logger.error(f"Pipeline failed: {e}\n{traceback.format_exc()}")
        update_run(run_id, status="failed", error=str(e),
                   finished_at=datetime.utcnow().isoformat())
        raise
