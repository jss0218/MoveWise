import re
import random
from typing import Dict

import requests


NOMINATIM_URL = "https://nominatim.openstreetmap.org/search"
OVERPASS_URL = "https://overpass-api.de/api/interpreter"


def _fallback_school_ratings(location: str) -> Dict:
    # Deterministic fallback keeps demo reliability when external lookups fail.
    seed = sum(ord(ch) for ch in location.lower()) + 51
    random.seed(seed)
    return {
        "elementary": random.randint(4, 10),
        "middle": random.randint(3, 10),
        "high": random.randint(4, 10),
        "scale": "1-10",
        "source": "fallback",
    }


def _score_from_count(count: int, base: int) -> int:
    return max(1, min(10, base + min(count, 5)))


def _extract_level_counts(names: list[str]) -> tuple[int, int, int]:
    elementary = 0
    middle = 0
    high = 0

    for name in names:
        lowered = name.lower()
        if re.search(r"elementary|primary|k-5|k-6", lowered):
            elementary += 1
        if re.search(r"middle|intermediate|junior high|jhs", lowered):
            middle += 1
        if re.search(r"high school|secondary|senior high", lowered):
            high += 1

    return elementary, middle, high


def get_school_ratings(location: str) -> Dict:
    try:
        geocode = requests.get(
            NOMINATIM_URL,
            params={
                "q": location,
                "format": "json",
                "limit": 1,
                "countrycodes": "us",
            },
            headers={"User-Agent": "movewise/0.1"},
            timeout=8,
        )
        geocode.raise_for_status()
        candidates = geocode.json()
        if not candidates:
            return _fallback_school_ratings(location)

        lat = float(candidates[0]["lat"])
        lon = float(candidates[0]["lon"])

        query = f"""
        [out:json][timeout:25];
        (
          node["amenity"="school"](around:5000,{lat},{lon});
          way["amenity"="school"](around:5000,{lat},{lon});
          relation["amenity"="school"](around:5000,{lat},{lon});
        );
        out tags center;
        """

        overpass = requests.post(
            OVERPASS_URL,
            data=query,
            headers={"User-Agent": "movewise/0.1"},
            timeout=15,
        )
        overpass.raise_for_status()
        elements = overpass.json().get("elements", [])

        school_names = [
            item.get("tags", {}).get("name", "")
            for item in elements
            if item.get("tags", {}).get("name")
        ]
        total = len(school_names)

        if total == 0:
            return _fallback_school_ratings(location)

        elementary_count, middle_count, high_count = _extract_level_counts(school_names)

        # If level names are sparse, distribute total schools as a neutral proxy.
        if elementary_count == 0 and middle_count == 0 and high_count == 0:
            elementary_count = max(1, total // 3)
            middle_count = max(1, total // 3)
            high_count = max(1, total // 3)

        return {
            "elementary": _score_from_count(elementary_count, base=4),
            "middle": _score_from_count(middle_count, base=3),
            "high": _score_from_count(high_count, base=4),
            "scale": "1-10",
            "source": "OpenStreetMap school density proxy",
            "schools_found_5km": total,
        }
    except Exception:
        return _fallback_school_ratings(location)
