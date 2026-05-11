"""
Google Search Console source.
Finds keywords ranking position 8-35 with decent impressions.
These are "almost page 1" keywords — best video targets.
"""

import os
import pickle
import logging
from datetime import datetime, timedelta
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from config.settings import (
    YOUTUBE_CLIENT_SECRETS, GSC_TOKEN_PATH,
    TARGET_DOMAIN, MIN_POSITION, MAX_POSITION,
    MIN_IMPRESSIONS, DAYS_LOOKBACK
)

logger = logging.getLogger(__name__)

GSC_SCOPES = ["https://www.googleapis.com/auth/webmasters.readonly"]


def _get_gsc_service():
    creds = None
    if os.path.exists(GSC_TOKEN_PATH):
        with open(GSC_TOKEN_PATH, "rb") as f:
            creds = pickle.load(f)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                YOUTUBE_CLIENT_SECRETS, GSC_SCOPES
            )
            creds = flow.run_local_server(port=0)
        with open(GSC_TOKEN_PATH, "wb") as f:
            pickle.dump(creds, f)
    return build("searchconsole", "v1", credentials=creds)


def fetch_keyword_opportunities(domain: str = None) -> list[dict]:
    """
    Fetch keywords from GSC that rank position 8-35.
    These are the best candidates — close to page 1 but not there yet.
    """
    site = domain or TARGET_DOMAIN
    if not site:
        logger.warning("No TARGET_DOMAIN set — skipping Search Console")
        return []

    try:
        service  = _get_gsc_service()
        end_date = datetime.utcnow().strftime("%Y-%m-%d")
        start_date = (datetime.utcnow() - timedelta(days=DAYS_LOOKBACK)).strftime("%Y-%m-%d")

        response = service.searchanalytics().query(
            siteUrl=site,
            body={
                "startDate": start_date,
                "endDate": end_date,
                "dimensions": ["query"],
                "rowLimit": 500,
                "dimensionFilterGroups": [{
                    "filters": [{
                        "dimension": "query",
                        "operator": "notContains",
                        "expression": "site:"
                    }]
                }]
            }
        ).execute()

        opportunities = []
        for row in response.get("rows", []):
            keyword    = row["keys"][0]
            clicks     = row.get("clicks", 0)
            impressions = row.get("impressions", 0)
            ctr        = row.get("ctr", 0)
            position   = row.get("position", 100)

            # Only keywords in the "almost page 1" zone
            if not (MIN_POSITION <= position <= MAX_POSITION):
                continue
            if impressions < MIN_IMPRESSIONS:
                continue
            # Skip brand keywords and navigational queries
            if len(keyword.split()) < 2:
                continue

            opportunities.append({
                "keyword":     keyword,
                "position":    round(position, 1),
                "impressions": int(impressions),
                "clicks":      int(clicks),
                "ctr":         round(ctr * 100, 2),
                "opportunity_score": round(
                    (impressions / 100) * (MAX_POSITION - position) / MAX_POSITION, 2
                ),
            })

        # Sort by opportunity score
        opportunities.sort(key=lambda x: x["opportunity_score"], reverse=True)
        logger.info(f"GSC: {len(opportunities)} keyword opportunities found for {site}")
        return opportunities[:50]

    except Exception as e:
        logger.error(f"Search Console error: {e}")
        return []
