import random
from typing import Dict


def get_property_signals(location: str) -> Dict:
    seed = sum(ord(ch) for ch in location.lower()) + 131
    random.seed(seed)

    tax_rate = round(random.uniform(1.4, 3.1), 2)
    trend = round(random.uniform(-4.5, 12.5), 1)
    direction = "appreciating" if trend >= 0 else "declining"

    return {
        "estimated_property_tax_rate_percent": tax_rate,
        "value_trend_12m_percent": trend,
        "direction": direction,
        "source": "fallback",
    }
