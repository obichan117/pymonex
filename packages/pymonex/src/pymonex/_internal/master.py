"""JPX listed securities master data.

Downloads and caches the 東証上場銘柄一覧 XLS file from JPX.
Provides lookup of all actively traded stock codes with metadata.
"""

from __future__ import annotations

import io
from pathlib import Path

import httpx
import pandas as pd

from pymonex._internal._cache import TieredCache

_JPX_MASTER_URL = (
    "https://www.jpx.co.jp/markets/statistics-equities/misc/"
    "tvdivq0000001vg2-att/data_j.xls"
)

_CACHE_DIR = Path.home() / ".cache" / "pymonex"


def _fetch_and_parse() -> list[dict]:
    """Fetch JPX master XLS and parse into list of dicts."""
    resp = httpx.get(_JPX_MASTER_URL, timeout=30, follow_redirects=True)
    resp.raise_for_status()

    df = pd.read_excel(
        io.BytesIO(resp.content),
        header=None,
        dtype=str,
        engine="xlrd",
    )

    # Columns: 日付, コード, 銘柄名, 市場・商品区分, 33業種コード, 33業種区分,
    #          17業種コード, 17業種区分, 規模コード, 規模区分
    records: list[dict] = []
    for _, row in df.iterrows():
        code = str(row.iloc[1]).strip().rstrip(".0")
        name = str(row.iloc[2]).strip()
        market = str(row.iloc[3]).strip()

        if not code or code == "nan" or not name or name == "nan":
            continue

        # Filter to domestic equities only
        if "内国株式" not in market:
            continue

        # Clean market name: "プライム（内国株式）" → "プライム"
        clean_market = market.replace("（内国株式）", "").strip()

        sector_33 = str(row.iloc[5]).strip()
        sector_17 = str(row.iloc[7]).strip()
        scale = str(row.iloc[9]).strip()

        records.append({
            "code": code,
            "name": name,
            "market": clean_market,
            "sector_33": sector_33 if sector_33 != "-" and sector_33 != "nan" else None,
            "sector_17": sector_17 if sector_17 != "-" and sector_17 != "nan" else None,
            "scale": scale if scale != "-" and scale != "nan" else None,
        })

    return records


_cache = TieredCache(
    disk_path=_CACHE_DIR / "master.json",
    ttl=7 * 24 * 3600,  # 7 days
    key="securities",
    fetcher=_fetch_and_parse,
)


def get_master(*, refresh: bool = False) -> list[dict]:
    """Get all listed domestic equities from JPX master data.

    Returns list of dicts with keys: code, name, market, sector_33, sector_17, scale.
    Cached for 7 days.
    """
    return _cache.get(refresh=refresh)


def list_stocks(*, refresh: bool = False) -> pd.DataFrame:
    """Get all actively traded domestic equities as a DataFrame.

    Columns: コード, 銘柄名, 市場区分, 33業種区分, 17業種区分, 規模区分
    """
    records = get_master(refresh=refresh)
    if not records:
        return pd.DataFrame(
            columns=["コード", "銘柄名", "市場区分", "33業種区分", "17業種区分", "規模区分"]
        )
    df = pd.DataFrame(records)
    df = df.rename(columns={
        "code": "コード",
        "name": "銘柄名",
        "market": "市場区分",
        "sector_33": "33業種区分",
        "sector_17": "17業種区分",
        "scale": "規模区分",
    })
    return df
