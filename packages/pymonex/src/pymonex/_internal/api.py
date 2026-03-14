"""High-level API returning pandas DataFrames."""

from __future__ import annotations

from pathlib import Path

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
    rows = [m.model_dump() for m in models]
    df = pd.DataFrame(rows)
    # Select and rename only columns that exist
    available = [c for c in columns if c in df.columns]
    df = df[available]
    df = df.rename(columns={k: v for k, v in columns.items() if k in available})
    return df


class Scouter:
    """High-level interface to Monex 銘柄スカウター.

    Usage::

        from pymonex import Scouter

        s = Scouter()
        s.login()  # Opens browser for passkey auth

        df = s.financials("7203")
        df = s.quarterly("7203")
        df = s.segments("7203")
        df = s.dividends("7203")
    """

    def __init__(self, cookie_path: Path | None = None) -> None:
        kwargs = {"cookie_path": cookie_path} if cookie_path else {}
        self._auth = ScouterAuth(**kwargs)
        self._client: ScouterClient | None = None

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

    def financials(self, code: str) -> pd.DataFrame:
        """通期業績推移 — Annual financials matching the website table layout."""
        data = self._c.fetch_json("zaimu_fy_all", code)
        models = map_annual_financials(data)
        return _models_to_df(models, _FY_COLUMNS)

    def quarterly(self, code: str, *, cumulative: bool = False) -> pd.DataFrame:
        """四半期業績推移 — Quarterly financials."""
        if cumulative:
            data = self._c.fetch_json("zaimu_4q_acc", code)
            models = map_quarterly_cumulative(data)
        else:
            data = self._c.fetch_json("zaimu_4q_all", code)
            models = map_quarterly_financials(data)
        return _models_to_df(models, _Q_COLUMNS)

    def cash_flow(self, code: str) -> pd.DataFrame:
        """キャッシュフロー推移."""
        data = self._c.fetch_json("zaimu_fy_all", code)
        models = map_cash_flows(data)
        return _models_to_df(models, _CF_COLUMNS)

    def balance_sheet(self, code: str) -> pd.DataFrame:
        """貸借対照表."""
        data = self._c.fetch_json("zaimu_bs", code)
        models = map_balance_sheets(data)
        return _models_to_df(models, _BS_COLUMNS)

    def employees(self, code: str) -> pd.DataFrame:
        """従業員数・1人当り業績."""
        data = self._c.fetch_json("employee", code)
        models = map_employee_data(data)
        return _models_to_df(models, _EMP_COLUMNS)

    def summary(self, code: str) -> pd.DataFrame:
        """銘柄概要 — Stock summary from page header."""
        soup = self._c.fetch_page("report_zaimu", code)
        s = parse_stock_summary(soup, code)
        df = pd.DataFrame([s.model_dump()])
        return df

    def company_info(self, code: str) -> pd.DataFrame:
        """企業情報."""
        soup = self._c.fetch_page("report_zaimu", code)
        info = parse_company_info(soup, code)
        df = pd.DataFrame([info.model_dump()])
        return df

    def karte(self, code: str) -> pd.DataFrame:
        """銘柄カルテ — Stock health summary."""
        soup = self._c.fetch_page("report_zaimu", code)
        k = parse_karte(soup, code)
        # Flatten karte items into rows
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

    def segments(self, code: str) -> pd.DataFrame:
        """セグメント業績."""
        data = self._c.fetch_json("segment_fy", code)
        models = map_segment_data(data)
        return _models_to_df(models, _SEG_COLUMNS)

    def dividends(self, code: str) -> pd.DataFrame:
        """配当・株主還元."""
        data = self._c.fetch_json("zaimu_dps", code)
        models = map_dividends(data)
        return _models_to_df(models, _DPS_COLUMNS)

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
