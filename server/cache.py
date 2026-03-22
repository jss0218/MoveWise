import os
import time
from typing import Any, Dict, Optional, Tuple

try:
    import redis
except ImportError:
    redis = None


class CacheClient:
    def __init__(self) -> None:
        self._memory: Dict[str, Tuple[float, Any]] = {}
        self._default_ttl = int(os.getenv("CACHE_TTL_SECONDS", "1800"))
        self._redis = None

        redis_url = os.getenv("REDIS_URL", "")
        if redis and redis_url:
            try:
                self._redis = redis.from_url(redis_url, decode_responses=True)
                self._redis.ping()
            except Exception:
                self._redis = None

    def _is_expired(self, expires_at: float) -> bool:
        return time.time() > expires_at

    def get(self, key: str) -> Optional[Any]:
        if self._redis:
            try:
                value = self._redis.get(key)
                if value is not None:
                    import json

                    return json.loads(value)
            except Exception:
                pass

        entry = self._memory.get(key)
        if not entry:
            return None

        expires_at, value = entry
        if self._is_expired(expires_at):
            del self._memory[key]
            return None
        return value

    def set(self, key: str, value: Any, ttl_seconds: Optional[int] = None) -> None:
        ttl = ttl_seconds or self._default_ttl

        if self._redis:
            try:
                import json

                self._redis.setex(key, ttl, json.dumps(value))
                return
            except Exception:
                pass

        self._memory[key] = (time.time() + ttl, value)
