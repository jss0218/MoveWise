from typing import Dict, List

import xml.etree.ElementTree as ET

import requests

from data_sources.geocode import geocode_location


GDELT_NEWS_ENDPOINT = "https://api.gdeltproject.org/api/v2/doc/doc"
GOOGLE_NEWS_RSS = "https://news.google.com/rss/search"


def _news_terms(location: str) -> List[str]:
    point = geocode_location(location)
    if not point:
        return [location]

    address = point.get("address", {}) or {}
    city = (
        address.get("city")
        or address.get("town")
        or address.get("village")
        or address.get("municipality")
        or address.get("county")
        or ""
    )
    state = address.get("state") or ""
    neighborhood = address.get("suburb") or address.get("neighbourhood") or ""

    terms = []
    if neighborhood and city:
        terms.append(f"{neighborhood} {city} local news")
    if city and state:
        terms.append(f"{city} {state} local news")
    if city:
        terms.append(f"{city} housing development zoning transit crime")
    if city and state:
        terms.append(f"{city} {state} city council planning")
    county = address.get("county") or ""
    if county and state:
        terms.append(f"{county} {state} local news")
    if city:
        terms.append(f"{city} neighborhood updates")

    unique_terms = []
    seen = set()
    for term in terms:
        cleaned = term.strip()
        if not cleaned:
            continue
        if cleaned in seen:
            continue
        seen.add(cleaned)
        unique_terms.append(cleaned)
    return unique_terms[:6]


def get_local_news(location: str) -> Dict:
    try:
        highlights = []
        seen_urls = set()

        for term in _news_terms(location):
            response = requests.get(
                GDELT_NEWS_ENDPOINT,
                params={
                    "query": term,
                    "mode": "artlist",
                    "format": "json",
                    "maxrecords": 8,
                    "sort": "DateDesc",
                },
                timeout=10,
            )
            response.raise_for_status()
            data = response.json()
            articles = data.get("articles", [])

            for article in articles:
                title = (article.get("title") or "").strip()
                url = article.get("url") or ""
                domain = article.get("domain") or "News"
                if not title or not url:
                    continue
                if url in seen_urls:
                    continue
                seen_urls.add(url)
                highlights.append(
                    {
                        "headline": title,
                        "url": url,
                        "source": f"GDELT/{domain}",
                    }
                )

        if highlights:
            return {"highlights": highlights[:3]}
    except Exception:
        pass

    # No-key live fallback: Google News RSS by location-level terms.
    try:
        query = " OR ".join(_news_terms(location)[:4])
        rss_response = requests.get(
            GOOGLE_NEWS_RSS,
            params={
                "q": query,
                "hl": "en-US",
                "gl": "US",
                "ceid": "US:en",
            },
            timeout=10,
        )
        rss_response.raise_for_status()

        root = ET.fromstring(rss_response.text)
        items = root.findall("./channel/item")

        highlights = []
        for item in items[:8]:
            title = (item.findtext("title") or "").strip()
            link = (item.findtext("link") or "").strip()
            if not title or not link:
                continue
            highlights.append(
                {
                    "headline": title,
                    "url": link,
                    "source": "GoogleNewsRSS",
                }
            )

        if highlights:
            return {"highlights": highlights[:3]}
    except Exception:
        pass

    return {
        "highlights": [],
        "source": "unavailable",
    }
