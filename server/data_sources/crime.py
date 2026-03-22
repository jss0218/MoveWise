import random
from typing import Dict


def get_crime_data(location: str) -> Dict:
    seed = sum(ord(ch) for ch in location.lower())
    random.seed(seed)

    city_avg = 42
    area_rate = random.randint(20, 68)
    city_avg = max(1, int(city_avg))
    area_rate = max(0, int(area_rate))

    if area_rate <= city_avg * 0.85:
        risk = "low"
    elif area_rate <= city_avg * 1.15:
        risk = "moderate"
    else:
        risk = "high"

    return {
        "city_average_per_1000": city_avg,
        "area_per_1000": area_rate,
        "relative_percent": round(area_rate / 10.0, 1),
        "city_average_percent": round(city_avg / 10.0, 1),
        "risk_level": risk,
        "source": "fallback",
    }
