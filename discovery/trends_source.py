"""
Google Trends validator.
Checks if a keyword is trending UP — filters out dying topics.
Uses pytrends (free, no API key needed).
"""

import logging
import time
from pytrends.request import TrendReq

logger = logging.getLogger(__name__)

_pytrends = None

def _get_pytrends():
    global _pytrends
    if _pytrends is None:
        _pytrends = TrendReq(hl="en-US", tz=360, timeout=(10, 25))
    return _pytrends


def get_trend_score(keyword: str) -> int:
    """
    Returns 0-100 trend interest score for the keyword.
    100 = peak popularity, 0 = no interest.
    Also returns whether it's trending UP (True/False).
    """
    try:
        pt = _get_pytrends()
        pt.build_payload([keyword], cat=0, timeframe="today 3-m", geo="US")
        data = pt.interest_over_time()

        if data.empty or keyword not in data.columns:
            return 0

        values = data[keyword].tolist()
        if not values:
            return 0

        current_score = int(values[-1])

        # Check trend direction: compare last 2 weeks vs previous 2 weeks
        if len(values) >= 4:
            recent   = sum(values[-2:]) / 2
            previous = sum(values[-4:-2]) / 2
            is_trending_up = recent > previous * 1.05
        else:
            is_trending_up = False

        logger.debug(f"Trends '{keyword}': score={current_score}, up={is_trending_up}")
        time.sleep(1)  # be polite to Google Trends
        return current_score if is_trending_up else max(0, current_score - 30)

    except Exception as e:
        logger.debug(f"Trends error for '{keyword}': {e}")
        return 0


def validate_keywords_with_trends(keywords: list[dict], min_score: int = 20) -> list[dict]:
    """
    Adds trend_score to each keyword dict, filters out declining topics.
    Processes in batches of 5 to avoid rate limits.
    """
    validated = []
    for i, kw in enumerate(keywords):
        score = get_trend_score(kw["keyword"])
        kw["trend_score"] = score
        kw["opportunity_score"] = round(kw.get("opportunity_score", 1) * (1 + score / 100), 2)

        if score >= min_score:
            validated.append(kw)
            logger.info(f"  ✅ '{kw['keyword']}' trend={score} pos={kw['position']} opp={kw['opportunity_score']}")
        else:
            logger.debug(f"  ❌ '{kw['keyword']}' trend={score} — too low, skipping")

        # Rate limit: pause every 5 keywords
        if (i + 1) % 5 == 0:
            time.sleep(3)

    validated.sort(key=lambda x: x["opportunity_score"], reverse=True)
    logger.info(f"Trends validation: {len(validated)}/{len(keywords)} keywords passed")
    return validated
