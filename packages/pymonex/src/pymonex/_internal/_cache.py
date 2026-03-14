"""TieredCache: memory → disk (JSON + TTL) → network fetch.

Ported from pyjpx-etf. Used for auxiliary data like JPX master list.
"""

from __future__ import annotations

import json
import logging
import time
from pathlib import Path
from typing import Any, Callable

logger = logging.getLogger(__name__)


class TieredCache:
    """Memory + disk cache with TTL, backed by a fetch function.

    Lookup order: memory → disk (JSON with timestamp) → network fetch.
    Gracefully degrades to empty dict on fetch failure.
    """

    def __init__(
        self,
        disk_path: Path,
        ttl: int,
        key: str,
        fetcher: Callable[[], Any],
    ) -> None:
        self._disk_path = disk_path
        self._ttl = ttl
        self._key = key
        self._fetcher = fetcher
        self._memory: Any | None = None

    def get(self, *, refresh: bool = False) -> Any:
        """Return cached data. Pass refresh=True to skip caches."""
        if not refresh and self._memory is not None:
            return self._memory

        if not refresh:
            disk = self._load_disk()
            if disk is not None:
                self._memory = disk
                return self._memory

        try:
            data = self._fetcher()
            self._memory = data
            self._save_disk(data)
            return self._memory
        except Exception:
            logger.debug("TieredCache fetch failed for %s", self._key, exc_info=True)
            if self._memory is None:
                disk = self._load_disk()
                if disk is not None:
                    self._memory = disk
                    return self._memory
                self._memory = {}
            return self._memory

    def _load_disk(self) -> Any | None:
        try:
            raw = json.loads(self._disk_path.read_text(encoding="utf-8"))
            if time.time() - raw.get("timestamp", 0) < self._ttl:
                return raw[self._key]
        except Exception:
            pass
        return None

    def _save_disk(self, data: Any) -> None:
        try:
            self._disk_path.parent.mkdir(parents=True, exist_ok=True)
            payload = {"timestamp": time.time(), self._key: data}
            self._disk_path.write_text(
                json.dumps(payload, ensure_ascii=False), encoding="utf-8"
            )
        except Exception:
            pass
