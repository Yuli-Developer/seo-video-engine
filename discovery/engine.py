"""
SEO Video Engine — discovery engine.
Combines Search Console + Google Trends to find the best keyword opportunities.
Falls back to trending topic research if no GSC domain is set.
"""

import logging
from datetime import datetime
from discovery.searchconsole_source import fetch_keyword_opportunities
from discovery.trends_source import validate_keywords_with_trends, get_trend_score
from config.settings import TARGET_DOMAIN, MIN_TREND_INTEREST

logger = logging.getLogger(__name__)

# Fallback evergreen topics when no GSC domain is available
FALLBACK_TOPICS = [
    "how to invest in index funds",
    "best passive income ideas 2025",
    "how to start a youtube channel",
    "ai tools for small business",
    "how to save money fast",
    "best credit cards for beginners",
    "how to pay off debt quickly",
    "real estate investing for beginners",
    "how to make money online",
    "stock market basics for beginners",
    "best budgeting apps 2025",
    "how to build an emergency fund",
    "side hustle ideas from home",
    "crypto investing explained",
    "how to negotiate salary",
]


def run_discovery() -> list[dict]:
    """
    Main discovery: GSC opportunities → Trends validated → ranked by score.
    Falls back to trending topic research if no domain configured.
    """
    stories = []

    if TARGET_DOMAIN:
        logger.info(f"Step 1: Fetching GSC opportunities for {TARGET_DOMAIN}...")
        raw_keywords = fetch_keyword_opportunities()
        logger.info(f"GSC: {len(raw_keywords)} raw opportunities")

        if raw_keywords:
            logger.info("Step 2: Validating with Google Trends...")
            validated = validate_keywords_with_trends(
                raw_keywords[:30],  # top 30 by opportunity score
                min_score=MIN_TREND_INTEREST
            )
            for kw in validated:
                stories.append(_keyword_to_story(kw))
    else:
        logger.info("No TARGET_DOMAIN set — using trending topic research mode")

    # Always supplement with trending topic research
    if len(stories) < 5:
        logger.info("Supplementing with trending topic research...")
        for topic in FALLBACK_TOPICS:
            score = get_trend_score(topic)
            if score >= MIN_TREND_INTEREST:
                stories.append({
                    "title":            f"The Complete Guide: {topic.title()}",
                    "url":              f"https://trends.google.com/trends/explore?q={topic.replace(' ', '+')}",
                    "summary":          f"Trending keyword with {score}/100 Google Trends interest: {topic}",
                    "source":           "Google Trends",
                    "keyword":          topic,
                    "position":         None,
                    "trend_score":      score,
                    "opportunity_score": score / 10,
                    "impressions":      0,
                    "category":         "seo",
                    "fetched_at":       datetime.utcnow().isoformat(),
                })

    # Deduplicate and rank
    seen = set()
    unique = []
    for s in stories:
        k = s["keyword"]
        if k not in seen:
            seen.add(k)
            unique.append(s)

    unique.sort(key=lambda x: x.get("opportunity_score", 0), reverse=True)
    logger.info(f"Discovery complete: {len(unique)} keyword opportunities")
    return unique


def _keyword_to_story(kw: dict) -> dict:
    return {
        "title":            f"The Truth About: {kw['keyword'].title()}",
        "url":              f"https://trends.google.com/trends/explore?q={kw['keyword'].replace(' ', '+')}",
        "summary":          f"Keyword ranking position {kw['position']} with {kw['impressions']} monthly impressions. Trend score: {kw.get('trend_score', 0)}/100",
        "source":           "Google Search Console",
        "keyword":          kw["keyword"],
        "position":         kw["position"],
        "trend_score":      kw.get("trend_score", 0),
        "opportunity_score": kw["opportunity_score"],
        "impressions":      kw["impressions"],
        "category":         "seo",
        "fetched_at":       datetime.utcnow().isoformat(),
    }
