from typing import Dict, Optional

import requests


NOMINATIM_URL = "https://nominatim.openstreetmap.org/search"


def _pick_city(address: Dict) -> tuple[str, str]:
    strong = (
        address.get("city")
        or address.get("town")
        or address.get("village")
        or address.get("hamlet")
        or address.get("municipality")
    )
    if strong:
        return str(strong), "strong"

    weak = (
        address.get("suburb")
        or address.get("neighbourhood")
        or address.get("city_district")
        or address.get("borough")
    )
    if weak:
        return str(weak), "weak"

    county = address.get("county")
    if county:
        return str(county), "fallback"

    return "", "none"


def _query_city_hint(query: str) -> str:
    parts = [segment.strip() for segment in (query or "").split(",") if segment.strip()]
    if len(parts) < 2:
        return ""

    # Typical input: "street, city, state, zip"
    candidate = parts[1]
    if any(ch.isdigit() for ch in candidate):
        return ""
    return candidate


def _format_state(address: Dict) -> str:
    iso_lvl4 = (address.get("ISO3166-2-lvl4") or "").strip()
    if iso_lvl4.startswith("US-") and len(iso_lvl4) == 5:
        return iso_lvl4.split("-")[-1]
    return (address.get("state") or "").strip()


def _format_us_label(item: Dict, query: str = "") -> str:
    address = item.get("address", {}) or {}

    house_number = (address.get("house_number") or "").strip()
    road = (address.get("road") or address.get("pedestrian") or address.get("footway") or "").strip()
    city, city_quality = _pick_city(address)
    city = city.strip()
    state = _format_state(address)
    postcode = (address.get("postcode") or "").strip()

    city_hint = _query_city_hint(query).strip()
    if city_hint and city_quality != "strong":
        city = city_hint

    street = " ".join(part for part in [house_number, road] if part).strip()
    parts = [street, city, state, postcode]
    formatted = ", ".join(part for part in parts if part)

    if formatted:
        return formatted

    display_name = (item.get("display_name") or "").strip()
    if not display_name:
        return "Unknown address"

    # Fallback: keep only first few meaningful segments for readability.
    segments = [segment.strip() for segment in display_name.split(",") if segment.strip()]
    return ", ".join(segments[:4])


def suggest_locations(query: str, limit: int = 5) -> list[Dict]:
    cleaned = (query or "").strip()
    if len(cleaned) < 3:
        return []

    try:
        response = requests.get(
            NOMINATIM_URL,
            params={
                "q": cleaned,
                "format": "json",
                "limit": max(1, min(limit, 8)),
                "countrycodes": "us",
                "addressdetails": 1,
            },
            headers={"User-Agent": "movewise/0.1"},
            timeout=8,
        )
        response.raise_for_status()
        rows = response.json()

        suggestions = []
        for item in rows:
            label = _format_us_label(item, query=cleaned)
            lat = item.get("lat")
            lon = item.get("lon")
            if not label or lat is None or lon is None:
                continue
            suggestions.append(
                {
                    "label": label,
                    "lat": float(lat),
                    "lon": float(lon),
                }
            )
        return suggestions
    except Exception:
        return []


def geocode_location(location: str) -> Optional[Dict]:
    try:
        response = requests.get(
            NOMINATIM_URL,
            params={
                "q": location,
                "format": "json",
                "limit": 1,
                "countrycodes": "us",
                "addressdetails": 1,
            },
            headers={"User-Agent": "movewise/0.1"},
            timeout=8,
        )
        response.raise_for_status()
        rows = response.json()
        if not rows:
            return None

        first = rows[0]
        return {
            "lat": float(first["lat"]),
            "lon": float(first["lon"]),
            "address": first.get("address", {}),
            "display_name": first.get("display_name", location),
        }
    except Exception:
        return None
