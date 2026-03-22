import random
from typing import Dict


def get_311_complaints(location: str) -> Dict:
    seed = sum(ord(ch) for ch in location.lower()) + 149
    random.seed(seed)

    noise = random.randint(2, 24)
    pest = random.randint(0, 14)
    infra = random.randint(1, 18)
    code = random.randint(0, 9)

    return {
        "last_90_days": {
            "noise": noise,
            "pest": pest,
            "infrastructure": infra,
            "code_violations": code,
        },
        "summary": "Most complaints are routine quality-of-life issues; check block-level variation before purchase.",
        "source": "fallback",
    }
