"""
Cache Service

Implements a TTL cache mechanism to improve data access performance.
"""

import time
from typing import Any, Optional
from threading import Lock


class CacheService:
    """Cache Service Class"""

    def __init__(self):
        """Initializes the cache service."""
        self._cache = {}
        self._timestamps = {}
        self._lock = Lock()

    def get(self, key: str, ttl: int = 900) -> Optional[Any]:
        """
        Gets cached data.

        Args:
            key: The cache key.
            ttl: Time to live in seconds, default 15 minutes.

        Returns:
            The cached value, or None if it does not exist or has expired.
        """
        with self._lock:
            if key in self._cache:
                # Check if expired
                if time.time() - self._timestamps[key] < ttl:
                    return self._cache[key]
                else:
                    # Expired, delete from cache
                    del self._cache[key]
                    del self._timestamps[key]
        return None

    def set(self, key: str, value: Any) -> None:
        """
        Sets cached data.

        Args:
            key: The cache key.
            value: The value to cache.
        """
        with self._lock:
            self._cache[key] = value
            self._timestamps[key] = time.time()

    def delete(self, key: str) -> bool:
        """
        Deletes from the cache.

        Args:
            key: The cache key.

        Returns:
            Whether the deletion was successful.
        """
        with self._lock:
            if key in self._cache:
                del self._cache[key]
                del self._timestamps[key]
                return True
        return False

    def clear(self) -> None:
        """Clears the entire cache."""
        with self._lock:
            self._cache.clear()
            self._timestamps.clear()

    def cleanup_expired(self, ttl: int = 900) -> int:
        """
        Cleans up expired cache entries.

        Args:
            ttl: Time to live in seconds.

        Returns:
            The number of cleared entries.
        """
        with self._lock:
            current_time = time.time()
            expired_keys = [
                key for key, timestamp in self._timestamps.items()
                if current_time - timestamp >= ttl
            ]

            for key in expired_keys:
                del self._cache[key]
                del self._timestamps[key]

            return len(expired_keys)

    def get_stats(self) -> dict:
        """
        Gets cache statistics.

        Returns:
            A dictionary of statistics.
        """
        with self._lock:
            return {
                "total_entries": len(self._cache),
                "oldest_entry_age": (
                    time.time() - min(self._timestamps.values())
                    if self._timestamps else 0
                ),
                "newest_entry_age": (
                    time.time() - max(self._timestamps.values())
                    if self._timestamps else 0
                )
            }


# Global cache instance
_global_cache = None


def get_cache() -> CacheService:
    """
    Gets the global cache instance.

    Returns:
        The global cache service instance.
    """
    global _global_cache
    if _global_cache is None:
        _global_cache = CacheService()
    return _global_cache
