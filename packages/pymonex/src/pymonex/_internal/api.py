"""High-level API returning pandas DataFrames."""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any, Callable

import httpx
import pandas as pd
from pymonex_core import ScouterAuth, ScouterClient
from pymonex_core._internal.parsers.html import (
    parse_analyst,
    parse_company_info,
    parse_karte,
    parse_stock_summary,
    parse_valuation,
)
from pymonex_core._internal.parsers.jsonp import (
    map_annual_financials,
    map_balance_sheets,
    map_cash_flows,
    map_dividends,
    map_employee_data,
    map_quarterly_cumulative,
    map_quarterly_financials,
    map_segment_data,
)

from pymonex._internal.db import ScouterCache

logger = logging.getLogger(__name__)

# Japanese column labels mirroring 銘柄スカウター website
_FY_COLUMNS = {
    "fiscal_period": "決算期",
    "accounting_standard": "会計基準",
    "revenue": "売上高",
    "revenue_yoy": "売上高前期比(%)",
    "operating_profit": "営業利益",
    "operating_profit_yoy": "営業利益前期比(%)",
    "recurring_profit": "経常利益",
    "recurring_profit_yoy": "経常利益前期比(%)",
    "net_income": "当期利益",
    "net_income_yoy": "当期利益前期比(%)",
    "eps": "EPS",
    "bps": "BPS",
}

_Q_COLUMNS = {
    "fiscal_period": "決算期",
    "quarter": "四半期",
    "revenue": "売上高",
    "revenue_yoy": "売上高前年比(%)",
    "operating_profit": "営業利益",
    "operating_profit_yoy": "営業利益前年比(%)",
    "recurring_profit": "経常利益",
    "recurring_profit_yoy": "経常利益前年比(%)",
    "net_income": "当期利益",
    "net_income_yoy": "当期利益前年比(%)",
    "eps": "EPS",
}

_CF_COLUMNS = {
    "fiscal_period": "決算期",
    "operating_cf": "営業CF",
    "investing_cf": "投資CF",
    "financing_cf": "財務CF",
    "free_cf": "フリーCF",
    "cash_equivalents": "現金同等物",
}

_BS_COLUMNS = {
    "fiscal_period": "決算期",
    "total_assets": "総資産",
    "current_assets": "流動資産",
    "cash": "現金",
    "receivables": "売上債権",
    "inventory": "棚卸資産",
    "fixed_assets": "固定資産",
    "tangible_assets": "有形固定資産",
    "intangible_assets": "無形固定資産",
    "investments": "投資その他",
    "total_liabilities": "負債合計",
    "current_liabilities": "流動負債",
    "payables": "仕入債務",
    "long_term_liabilities": "固定負債",
    "equity": "純資産",
    "shareholders_equity": "自己資本",
}

_EMP_COLUMNS = {
    "fiscal_period": "決算期",
    "headcount": "従業員数",
    "revenue_per_employee": "売上高/人",
    "op_per_employee": "営業利益/人",
    "rp_per_employee": "経常利益/人",
    "ni_per_employee": "当期利益/人",
}

_SEG_COLUMNS = {
    "fiscal_period": "決算期",
    "segment_name": "セグメント",
    "revenue": "売上高",
    "revenue_yoy": "売上高前期比(%)",
    "profit": "利益",
    "profit_yoy": "利益前期比(%)",
    "profit_pct": "利益率(%)",
}

_DPS_COLUMNS = {
    "fiscal_period": "決算期",
    "dps": "1株配当(円)",
}


def _models_to_df(models: list, columns: dict[str, str]) -> pd.DataFrame:
    """Convert a list of Pydantic models to a DataFrame with Japanese columns."""
    if not models:
        return pd.DataFrame(columns=list(columns.values()))
    rows = [m.model_dump() for m in models]
    df = pd.DataFrame(rows)
    available = [c for c in columns if c in df.columns]
    df = df[available]
    df = df.rename(columns={k: v for k, v in columns.items() if k in available})
    return df


def _fetch_json_safe(
    client: ScouterClient, data_type: str, code: str, **kwargs: Any
) -> dict[str, Any] | list | None:
    """Fetch JSONP data, returning None on 403/404."""
    try:
        return client.fetch_json(data_type, code, **kwargs)
    except httpx.HTTPStatusError as e:
        if e.response.status_code in (403, 404):
            logger.debug("No %s data for %s: %s", data_type, code, e.response.status_code)
            return None
        raise


def _fetch_json_cached(
    client: ScouterClient,
    cache: ScouterCache,
    data_type: str,
    code: str,
    *,
    live: bool = False,
) -> dict[str, Any] | list | None:
    """Fetch JSONP data with cache + ETag conditional request.

    When live=True, always fetches from network and updates cache.
    When live=False, checks cache first, then does conditional fetch.
    Returns None on 403/404.
    """
    if live:
        # Bypass cache read, fetch fresh, update cache
        try:
            result = client.fetch_json_conditional(data_type, code)
            if result.data is not None:
                cache.write(code, data_type, result.data, result.etag)
            return result.data
        except httpx.HTTPStatusError as e:
            if e.response.status_code in (403, 404):
                return None
            raise

    # Cache-first path
    entry = cache.read(code, data_type)

    if entry is not None:
        # Conditional fetch with ETag
        try:
            result = client.fetch_json_conditional(
                data_type, code, if_none_match=entry.etag
            )
            if result.not_modified:
                return entry.data
            # Data changed — update cache
            if result.data is not None:
                cache.write(code, data_type, result.data, result.etag)
                return result.data
        except httpx.HTTPStatusError as e:
            if e.response.status_code in (403, 404):
                return None
            raise

    # No cache entry — full fetch
    try:
        result = client.fetch_json_conditional(data_type, code)
        if result.data is not None:
            cache.write(code, data_type, result.data, result.etag)
        return result.data
    except httpx.HTTPStatusError as e:
        if e.response.status_code in (403, 404):
            return None
        raise


def _jsonp_to_df(
    client: ScouterClient,
    data_type: str,
    code: str,
    mapper: Callable,
    columns: dict[str, str],
    *,
    cache: ScouterCache | None = None,
    live: bool = False,
) -> pd.DataFrame:
    """Fetch JSONP → map to models → DataFrame."""
    if cache is not None:
        data = _fetch_json_cached(client, cache, data_type, code, live=live)
    else:
        data = _fetch_json_safe(client, data_type, code)

    if data is None:
        return pd.DataFrame(columns=list(columns.values()))
    models = mapper(data)
    return _models_to_df(models, columns)


class Scouter:
    """High-level interface to Monex 銘柄スカウター.

    Usage::

        from pymonex import Scouter

        s = Scouter()
        s.login()  # Opens browser for passkey auth

        df = s.financials("7203")
        df = s.quarterly("7203")

    With caching (ETag-based, SQLite-backed)::

        s = Scouter(cache=True)
        s.login()

        df = s.financials("7203")              # cache-first + conditional fetch
        df = s.financials("7203", live=True)   # force fresh, update cache
    """

    def __init__(
        self,
        cookie_path: Path | None = None,
        *,
        cache: bool = False,
        cache_path: Path | None = None,
    ) -> None:
        kwargs = {"cookie_path": cookie_path} if cookie_path else {}
        self._auth = ScouterAuth(**kwargs)
        self._client: ScouterClient | None = None
        self._cache: ScouterCache | None = None
        if cache:
            self._cache = ScouterCache(cache_path) if cache_path else ScouterCache()

    def login(self, *, headless: bool = False) -> None:
        """Open browser for manual passkey authentication."""
        self._auth.login(headless=headless)
        self._client = ScouterClient(self._auth.cookies)

    def restore_session(self) -> bool:
        """Try to restore a previous session from saved cookies.

        Returns:
            True if session was restored and is valid.
        """
        if self._auth.load_cookies() and self._auth.validate_cookies():
            self._client = ScouterClient(self._auth.cookies)
            return True
        return False

    @property
    def _c(self) -> ScouterClient:
        if self._client is None:
            if not self.restore_session():
                raise RuntimeError("Not authenticated. Call login() first or restore_session().")
        return self._client

    def clear_cache(self, code: str | None = None) -> None:
        """Clear cached data. If code is given, clear only that stock."""
        if self._cache:
            self._cache.clear(code)

    # ── JSONP-backed methods ─────────────────────────────────────

    def financials(self, code: str, *, live: bool = False) -> pd.DataFrame:
        """通期業績推移 — Annual financials matching the website table layout."""
        return _jsonp_to_df(
            self._c, "zaimu_fy_all", code, map_annual_financials, _FY_COLUMNS,
            cache=self._cache, live=live,
        )

    def quarterly(self, code: str, *, cumulative: bool = False, live: bool = False) -> pd.DataFrame:
        """四半期業績推移 — Quarterly financials."""
        if cumulative:
            return _jsonp_to_df(
                self._c, "zaimu_4q_acc", code, map_quarterly_cumulative, _Q_COLUMNS,
                cache=self._cache, live=live,
            )
        return _jsonp_to_df(
            self._c, "zaimu_4q_all", code, map_quarterly_financials, _Q_COLUMNS,
            cache=self._cache, live=live,
        )

    def cash_flow(self, code: str, *, live: bool = False) -> pd.DataFrame:
        """キャッシュフロー推移."""
        return _jsonp_to_df(
            self._c, "zaimu_fy_all", code, map_cash_flows, _CF_COLUMNS,
            cache=self._cache, live=live,
        )

    def balance_sheet(self, code: str, *, live: bool = False) -> pd.DataFrame:
        """貸借対照表."""
        return _jsonp_to_df(
            self._c, "zaimu_bs", code, map_balance_sheets, _BS_COLUMNS,
            cache=self._cache, live=live,
        )

    def employees(self, code: str, *, live: bool = False) -> pd.DataFrame:
        """従業員数・1人当り業績."""
        return _jsonp_to_df(
            self._c, "employee", code, map_employee_data, _EMP_COLUMNS,
            cache=self._cache, live=live,
        )

    def segments(self, code: str, *, live: bool = False) -> pd.DataFrame:
        """セグメント業績."""
        return _jsonp_to_df(
            self._c, "segment_fy", code, map_segment_data, _SEG_COLUMNS,
            cache=self._cache, live=live,
        )

    def dividends(self, code: str, *, live: bool = False) -> pd.DataFrame:
        """配当・株主還元."""
        return _jsonp_to_df(
            self._c, "zaimu_dps", code, map_dividends, _DPS_COLUMNS,
            cache=self._cache, live=live,
        )

    # ── HTML-backed methods (no cache — HTML pages have no-cache headers) ──

    def summary(self, code: str) -> pd.DataFrame:
        """銘柄概要 — Stock summary from page header."""
        soup = self._c.fetch_page("report_zaimu", code)
        s = parse_stock_summary(soup, code)
        return pd.DataFrame([s.model_dump()])

    def company_info(self, code: str) -> pd.DataFrame:
        """企業情報."""
        soup = self._c.fetch_page("report_zaimu", code)
        info = parse_company_info(soup, code)
        return pd.DataFrame([info.model_dump()])

    def karte(self, code: str) -> pd.DataFrame:
        """銘柄カルテ — Stock health summary."""
        soup = self._c.fetch_page("report_zaimu", code)
        k = parse_karte(soup, code)
        rows = []
        for field_name in ["long_term_trend", "short_term_trend", "dividend",
                           "financial_health", "valuation", "analyst_rating"]:
            item = getattr(k, field_name)
            if item:
                rows.append({
                    "項目": item.label,
                    "値": item.value,
                    "サブ項目": item.sub_label or "",
                    "サブ値": item.sub_value or "",
                })
        return pd.DataFrame(rows)

    def analyst(self, code: str) -> pd.DataFrame:
        """アナリスト予想."""
        soup = self._c.fetch_page("report_est", code)
        a = parse_analyst(soup, code)
        return pd.DataFrame([a.model_dump()])

    def valuation(self, code: str) -> pd.DataFrame:
        """株価指標."""
        soup = self._c.fetch_page("report_index", code)
        v = parse_valuation(soup, code)
        return pd.DataFrame([v.model_dump()])

    def close(self) -> None:
        if self._client:
            self._client.close()
            self._client = None
