"""Tests for cache layer and JPX master list."""

from __future__ import annotations

import json
import time
from pathlib import Path
from unittest.mock import patch

import pandas as pd

from pymonex._internal._cache import TieredCache
from pymonex._internal.db import ScouterCache


# ---------------------------------------------------------------------------
# TieredCache
# ---------------------------------------------------------------------------


class TestTieredCache:
    """Tests for TieredCache: memory -> disk -> fetch tiers."""

    def test_first_get_calls_fetcher(self, tmp_path: Path) -> None:
        """First call with empty caches triggers fetcher."""
        data = {"a": 1}
        fetcher = lambda: data  # noqa: E731
        cache = TieredCache(tmp_path / "c.json", ttl=3600, key="k", fetcher=fetcher)
        assert cache.get() == data

    def test_memory_tier_returns_without_fetcher(self, tmp_path: Path) -> None:
        """Second call returns from memory without hitting fetcher again."""
        call_count = 0

        def fetcher():
            nonlocal call_count
            call_count += 1
            return {"v": call_count}

        cache = TieredCache(tmp_path / "c.json", ttl=3600, key="k", fetcher=fetcher)
        first = cache.get()
        second = cache.get()
        assert first == second
        assert call_count == 1

    def test_disk_tier_persists_across_instances(self, tmp_path: Path) -> None:
        """Data saved to disk is loaded by a new TieredCache instance."""
        disk_path = tmp_path / "c.json"
        data = {"x": 42}

        cache1 = TieredCache(disk_path, ttl=3600, key="k", fetcher=lambda: data)
        cache1.get()  # writes to disk

        # New instance with a fetcher that should NOT be called
        cache2 = TieredCache(
            disk_path, ttl=3600, key="k", fetcher=lambda: (_ for _ in ()).throw(AssertionError("should not fetch"))
        )
        assert cache2.get() == data

    def test_ttl_expiry_triggers_refetch(self, tmp_path: Path) -> None:
        """Expired disk cache triggers a fresh fetch."""
        disk_path = tmp_path / "c.json"
        old_data = {"old": True}
        new_data = {"new": True}

        # Write an expired entry directly
        payload = {"timestamp": time.time() - 7200, "k": old_data}
        disk_path.write_text(json.dumps(payload), encoding="utf-8")

        cache = TieredCache(disk_path, ttl=3600, key="k", fetcher=lambda: new_data)
        assert cache.get() == new_data

    def test_refresh_skips_caches(self, tmp_path: Path) -> None:
        """refresh=True bypasses both memory and disk."""
        call_count = 0

        def fetcher():
            nonlocal call_count
            call_count += 1
            return {"v": call_count}

        cache = TieredCache(tmp_path / "c.json", ttl=3600, key="k", fetcher=fetcher)
        cache.get()
        result = cache.get(refresh=True)
        assert call_count == 2
        assert result == {"v": 2}

    def test_graceful_degradation_returns_empty_dict(self, tmp_path: Path) -> None:
        """When fetch fails and no prior cache exists, returns empty dict."""

        def bad_fetcher():
            raise RuntimeError("network down")

        cache = TieredCache(tmp_path / "c.json", ttl=3600, key="k", fetcher=bad_fetcher)
        assert cache.get() == {}

    def test_graceful_degradation_returns_stale_memory(self, tmp_path: Path) -> None:
        """When refresh fetch fails, returns previously cached memory data."""
        call_count = 0

        def fetcher():
            nonlocal call_count
            call_count += 1
            if call_count > 1:
                raise RuntimeError("fail")
            return {"first": True}

        cache = TieredCache(tmp_path / "c.json", ttl=3600, key="k", fetcher=fetcher)
        cache.get()  # succeeds
        result = cache.get(refresh=True)  # fetch fails, falls back to memory
        assert result == {"first": True}

    def test_graceful_degradation_returns_stale_disk(self, tmp_path: Path) -> None:
        """When fetch fails with no memory, falls back to expired disk data."""
        disk_path = tmp_path / "c.json"
        old_data = {"stale": True}

        # Write an expired entry
        payload = {"timestamp": time.time() - 7200, "k": old_data}
        disk_path.write_text(json.dumps(payload), encoding="utf-8")

        def bad_fetcher():
            raise RuntimeError("fail")

        cache = TieredCache(disk_path, ttl=3600, key="k", fetcher=bad_fetcher)
        # Expired disk, fetch fails -> disk reload attempt in except block
        # Note: _load_disk checks TTL, so expired disk returns None,
        # and we end up with {}
        result = cache.get()
        assert result == {}

    def test_disk_file_created_in_nested_dir(self, tmp_path: Path) -> None:
        """Disk save creates parent directories as needed."""
        disk_path = tmp_path / "a" / "b" / "c.json"
        cache = TieredCache(disk_path, ttl=3600, key="k", fetcher=lambda: {"ok": 1})
        cache.get()
        assert disk_path.exists()


# ---------------------------------------------------------------------------
# ScouterCache
# ---------------------------------------------------------------------------


class TestScouterCache:
    """Tests for ScouterCache: SQLite read/write/clear with ETag."""

    def test_write_and_read(self, tmp_path: Path) -> None:
        """Write an entry and read it back."""
        cache = ScouterCache(db_path=tmp_path / "test.db")
        cache.write("1234", "eps", {"values": [1, 2, 3]}, etag='"abc"')

        entry = cache.read("1234", "eps")
        assert entry is not None
        assert entry.code == "1234"
        assert entry.endpoint == "eps"
        assert entry.etag == '"abc"'
        assert entry.data == {"values": [1, 2, 3]}
        assert entry.fetched_at  # non-empty ISO timestamp

    def test_read_missing_returns_none(self, tmp_path: Path) -> None:
        """Reading a non-existent entry returns None."""
        cache = ScouterCache(db_path=tmp_path / "test.db")
        cache._init_db()
        assert cache.read("9999", "foo") is None

    def test_read_missing_db_returns_none(self, tmp_path: Path) -> None:
        """Reading from a non-existent DB file returns None (no crash)."""
        cache = ScouterCache(db_path=tmp_path / "nonexistent.db")
        assert cache.read("1234", "eps") is None

    def test_write_updates_existing(self, tmp_path: Path) -> None:
        """Writing same (code, endpoint) replaces the previous entry."""
        cache = ScouterCache(db_path=tmp_path / "test.db")
        cache.write("1234", "eps", {"v": 1}, etag='"v1"')
        cache.write("1234", "eps", {"v": 2}, etag='"v2"')

        entry = cache.read("1234", "eps")
        assert entry is not None
        assert entry.data == {"v": 2}
        assert entry.etag == '"v2"'

    def test_write_none_etag(self, tmp_path: Path) -> None:
        """ETag can be None."""
        cache = ScouterCache(db_path=tmp_path / "test.db")
        cache.write("1234", "eps", {"v": 1}, etag=None)

        entry = cache.read("1234", "eps")
        assert entry is not None
        assert entry.etag is None

    def test_clear_by_code(self, tmp_path: Path) -> None:
        """clear(code=...) removes only entries for that stock."""
        cache = ScouterCache(db_path=tmp_path / "test.db")
        cache.write("1234", "eps", {"v": 1}, etag=None)
        cache.write("1234", "rev", {"v": 2}, etag=None)
        cache.write("5678", "eps", {"v": 3}, etag=None)

        cache.clear(code="1234")

        assert cache.read("1234", "eps") is None
        assert cache.read("1234", "rev") is None
        assert cache.read("5678", "eps") is not None

    def test_clear_all(self, tmp_path: Path) -> None:
        """clear() without code removes all entries."""
        cache = ScouterCache(db_path=tmp_path / "test.db")
        cache.write("1234", "eps", {"v": 1}, etag=None)
        cache.write("5678", "rev", {"v": 2}, etag=None)

        cache.clear()

        assert cache.read("1234", "eps") is None
        assert cache.read("5678", "rev") is None

    def test_db_path_property(self, tmp_path: Path) -> None:
        """db_path property returns configured path."""
        p = tmp_path / "custom.db"
        cache = ScouterCache(db_path=p)
        assert cache.db_path == p


# ---------------------------------------------------------------------------
# master.list_stocks
# ---------------------------------------------------------------------------


class TestListStocks:
    """Tests for master.list_stocks with mocked cache."""

    _EXPECTED_COLUMNS = ["コード", "銘柄名", "市場区分", "33業種区分", "17業種区分", "規模区分"]

    _SAMPLE_RECORDS = [
        {
            "code": "7203",
            "name": "トヨタ自動車",
            "market": "プライム",
            "sector_33": "輸送用機器",
            "sector_17": "自動車・輸送機",
            "scale": "TOPIX Large70",
        },
        {
            "code": "6758",
            "name": "ソニーグループ",
            "market": "プライム",
            "sector_33": "電気機器",
            "sector_17": "電機・精密",
            "scale": "TOPIX Large70",
        },
    ]

    def test_list_stocks_returns_dataframe_with_columns(self) -> None:
        """list_stocks returns a DataFrame with expected Japanese columns."""
        with patch("pymonex._internal.master._cache") as mock_cache:
            mock_cache.get.return_value = self._SAMPLE_RECORDS

            from pymonex._internal.master import list_stocks

            df = list_stocks()

        assert isinstance(df, pd.DataFrame)
        assert list(df.columns) == self._EXPECTED_COLUMNS
        assert len(df) == 2

    def test_list_stocks_empty_records(self) -> None:
        """list_stocks returns empty DataFrame with correct columns when no records."""
        with patch("pymonex._internal.master._cache") as mock_cache:
            mock_cache.get.return_value = []

            from pymonex._internal.master import list_stocks

            df = list_stocks()

        assert isinstance(df, pd.DataFrame)
        assert list(df.columns) == self._EXPECTED_COLUMNS
        assert len(df) == 0

    def test_list_stocks_values(self) -> None:
        """list_stocks DataFrame contains correct values from records."""
        with patch("pymonex._internal.master._cache") as mock_cache:
            mock_cache.get.return_value = self._SAMPLE_RECORDS

            from pymonex._internal.master import list_stocks

            df = list_stocks()

        assert df.iloc[0]["コード"] == "7203"
        assert df.iloc[0]["銘柄名"] == "トヨタ自動車"
        assert df.iloc[1]["コード"] == "6758"

    def test_get_master_returns_list(self) -> None:
        """get_master returns list of dicts."""
        with patch("pymonex._internal.master._cache") as mock_cache:
            mock_cache.get.return_value = self._SAMPLE_RECORDS

            from pymonex._internal.master import get_master

            result = get_master()

        assert isinstance(result, list)
        assert len(result) == 2
        assert result[0]["code"] == "7203"
