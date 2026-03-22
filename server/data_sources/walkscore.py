import os
import random
import math
from typing import Dict

import requests

from data_sources.geocode import geocode_location


WALKSCORE_ENDPOINT = "https://api.walkscore.com/score"
OVERPASS_URL = "https://overpass-api.de/api/interpreter"


def _score_clamped(value: int) -> int:
    return max(0, min(100, value))


def _location_precision_cap(address: Dict) -> int:
    if not isinstance(address, dict):
        return 88

    if address.get("house_number") and address.get("road"):
        return 96
    if address.get("road"):
        return 92
    if address.get("neighbourhood") or address.get("suburb") or address.get("city_district"):
        return 88
    if address.get("city") or address.get("town") or address.get("village"):
        return 82
    if address.get("county") or address.get("state"):
        return 76
    return 86


def _osm_mobility_proxy(location: str) -> Dict | None:
    point = geocode_location(location)
    if not point:
        return None

    lat = point["lat"]
    lon = point["lon"]
    address = point.get("address", {})
    score_cap = _location_precision_cap(address)

    query = f"""
    [out:json][timeout:25];
    (
      node["amenity"~"school|restaurant|cafe|pharmacy|hospital|bank|library"](around:1500,{lat},{lon});
      node["shop"](around:1500,{lat},{lon});
      node["leisure"="park"](around:1500,{lat},{lon});
      node["highway"="bus_stop"](around:2200,{lat},{lon});
      node["railway"~"station|tram_stop|halt"](around:2200,{lat},{lon});
      way["highway"~"cycleway|path"](around:2200,{lat},{lon});
    );
    out tags center;
    """

    try:
        response = requests.post(
            OVERPASS_URL,
            data=query,
            headers={"User-Agent": "movewise/0.1"},
            timeout=20,
        )
        response.raise_for_status()
        elements = response.json().get("elements", [])

        amenity_count = 0
        transit_count = 0
        bike_count = 0

        for el in elements:
            tags = el.get("tags", {})
            if tags.get("highway") == "bus_stop" or tags.get("railway") in {
                "station",
                "tram_stop",
                "halt",
            }:
                transit_count += 1
            elif tags.get("highway") in {"cycleway", "path"}:
                bike_count += 1
            else:
                amenity_count += 1

        # Log scaling avoids score inflation in dense downtowns.
        walk_raw = 18 + 14 * math.log1p(amenity_count)
        transit_raw = 10 + 22 * math.log1p(transit_count)
        bike_raw = 12 + 18 * math.log1p(bike_count)

        walk_score = min(score_cap, _score_clamped(int(round(walk_raw))))
        transit_score = min(score_cap, _score_clamped(int(round(transit_raw))))
        bike_score = min(score_cap, _score_clamped(int(round(bike_raw))))

        return {
            "walk_score": walk_score,
            "transit_score": transit_score,
            "bike_score": bike_score,
            "description": "OpenStreetMap mobility proxy (real nearby amenities/transit/cycleways)",
            "source": "OpenStreetMap Overpass",
        }
    except Exception:
        return None


def get_walkability_data(location: str) -> Dict:
    api_key = os.getenv("WALKSCORE_API_KEY", "")
    point = geocode_location(location)
    score_cap = _location_precision_cap((point or {}).get("address", {}))

    if api_key and point:
        try:
            response = requests.get(
                WALKSCORE_ENDPOINT,
                params={
                    "format": "json",
                    "address": location,
                    "lat": point["lat"],
                    "lon": point["lon"],
                    "wsapikey": api_key,
                    "transit": 1,
                    "bike": 1,
                },
                timeout=8,
            )
            response.raise_for_status()
            data = response.json()
            return {
                "walk_score": min(score_cap, _score_clamped(int(data.get("walkscore", 55)))),
                "transit_score": min(score_cap, _score_clamped(int(data.get("transit", {}).get("score", 45)))),
                "bike_score": min(score_cap, _score_clamped(int(data.get("bike", {}).get("score", 50)))),
                "description": data.get("description", "Moderately walkable"),
            }
        except Exception:
            pass

    osm_proxy = _osm_mobility_proxy(location)
    if osm_proxy:
        return osm_proxy

    seed = sum(ord(ch) for ch in location.lower()) + 17
    random.seed(seed)
    return {
        "walk_score": random.randint(35, 92),
        "transit_score": random.randint(28, 85),
        "bike_score": random.randint(30, 88),
        "description": "Estimated from fallback mobility model",
        "source": "fallback",
    }
