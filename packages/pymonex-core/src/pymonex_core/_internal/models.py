"""Pydantic models for 銘柄スカウター data."""

from __future__ import annotations

from pydantic import BaseModel


class StockSummary(BaseModel):
    """Stock price summary data (embedded in every page)."""

    code: str
    name: str
    market: str
    sector: str
    close_price: float | None = None
    close_datetime: str | None = None
    change: float | None = None
    change_pct: float | None = None
    market_cap: float | None = None
    per_forecast: float | None = None
    pbr_actual: float | None = None
    dividend_yield_forecast: float | None = None
    roe_actual: float | None = None
    roa_actual: float | None = None
    roic_actual: float | None = None
    equity_ratio: float | None = None


class CompanyInfo(BaseModel):
    """企業情報 section."""

    code: str
    name: str
    description: str | None = None
    products: str | None = None
    employees: int | None = None
    listing_date: str | None = None
    fiscal_month: int | None = None
    url: str | None = None


class KarteItem(BaseModel):
    """銘柄カルテ individual metric."""

    label: str
    value: str
    sub_label: str | None = None
    sub_value: str | None = None


class Karte(BaseModel):
    """銘柄カルテ — stock health summary."""

    code: str
    long_term_trend: KarteItem | None = None
    short_term_trend: KarteItem | None = None
    dividend: KarteItem | None = None
    financial_health: KarteItem | None = None
    valuation: KarteItem | None = None
    analyst_rating: KarteItem | None = None


class AnnualFinancials(BaseModel):
    """通期業績推移 — one row of annual financials."""

    fiscal_period: str
    accounting_standard: str | None = None
    revenue: float | None = None
    revenue_yoy: float | None = None
    cost_of_sales: float | None = None
    gross_profit: float | None = None
    sga: float | None = None
    operating_profit: float | None = None
    operating_profit_yoy: float | None = None
    recurring_profit: float | None = None
    recurring_profit_yoy: float | None = None
    net_income: float | None = None
    net_income_yoy: float | None = None
    eps: float | None = None
    bps: float | None = None
    ebitda: float | None = None


class QuarterlyFinancials(BaseModel):
    """四半期業績推移 — one row of quarterly financials."""

    fiscal_period: str
    quarter: str
    revenue: float | None = None
    revenue_yoy: float | None = None
    operating_profit: float | None = None
    operating_profit_yoy: float | None = None
    recurring_profit: float | None = None
    recurring_profit_yoy: float | None = None
    net_income: float | None = None
    net_income_yoy: float | None = None
    eps: float | None = None


class CashFlow(BaseModel):
    """キャッシュフロー推移 — one row."""

    fiscal_period: str
    operating_cf: float | None = None
    investing_cf: float | None = None
    financing_cf: float | None = None
    cash_equivalents: float | None = None
    free_cf: float | None = None


class BalanceSheetRow(BaseModel):
    """貸借対照表 — one period."""

    fiscal_period: str
    total_assets: float | None = None
    current_assets: float | None = None
    cash: float | None = None
    receivables: float | None = None
    inventory: float | None = None
    fixed_assets: float | None = None
    tangible_assets: float | None = None
    intangible_assets: float | None = None
    investments: float | None = None
    total_liabilities: float | None = None
    current_liabilities: float | None = None
    payables: float | None = None
    long_term_liabilities: float | None = None
    equity: float | None = None
    shareholders_equity: float | None = None


class DebtMetrics(BaseModel):
    """有利子負債 — one period."""

    fiscal_period: str
    total_assets: float | None = None
    shareholders_equity: float | None = None
    equity_ratio: float | None = None
    interest_bearing_debt: float | None = None
    debt_dependency: float | None = None
    debt_equity_ratio: float | None = None
    net_debt: float | None = None
    net_de_ratio: float | None = None


class SegmentData(BaseModel):
    """セグメント業績 — one segment for one period."""

    fiscal_period: str
    segment_name: str
    revenue: float | None = None
    revenue_yoy: float | None = None
    profit: float | None = None
    profit_yoy: float | None = None
    revenue_pct: float | None = None
    profit_pct: float | None = None


class DividendRow(BaseModel):
    """配当データ — one period."""

    fiscal_period: str
    dps: float | None = None
    payout_ratio: float | None = None
    dps_yoy: float | None = None
    dividend_yield: float | None = None


class AnalystConsensus(BaseModel):
    """アナリスト予想."""

    code: str
    rating: float | None = None
    target_price: float | None = None
    target_price_diff_pct: float | None = None
    num_analysts: int | None = None


class ValuationMetrics(BaseModel):
    """株価指標."""

    code: str
    per_forecast: float | None = None
    per_relative_2yr: float | None = None
    per_relative_5yr: float | None = None
    pbr: float | None = None
    pbr_relative_2yr: float | None = None
    pbr_relative_5yr: float | None = None
    ev_ebitda: float | None = None
    roe: float | None = None
    roa: float | None = None
    roic: float | None = None


class EmployeeData(BaseModel):
    """従業員数・1人当り業績 — one period."""

    fiscal_period: str
    headcount: int | None = None
    revenue_per_employee: float | None = None
    op_per_employee: float | None = None
    rp_per_employee: float | None = None
    ni_per_employee: float | None = None
