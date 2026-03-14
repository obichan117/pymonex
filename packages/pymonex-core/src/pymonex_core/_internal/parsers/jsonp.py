"""JSONP response parser and data mappers."""

from __future__ import annotations

import json
import re
from typing import Any

from pymonex_core._internal.models import (
    AnnualFinancials,
    BalanceSheetRow,
    CashFlow,
    DebtMetrics,
    DividendRow,
    EmployeeData,
    QuarterlyFinancials,
    SegmentData,
)

_JSONP_RE = re.compile(r"^[a-zA-Z0-9_]+\((.+)\);?\s*$", re.DOTALL)

_ACCOUNTING_STANDARD_MAP = {1: "日本基準", 2: "日本基準", 3: "IFRS", 4: "米国基準"}


def parse_jsonp_response(text: str) -> dict[str, Any]:
    """Strip JSONP callback wrapper and parse as JSON.

    Handles both pure JSON and JSONP-wrapped responses.
    """
    stripped = text.strip()

    match = _JSONP_RE.match(stripped)
    if match:
        return json.loads(match.group(1))

    return json.loads(stripped)


def _fiscal_label(fy: int) -> str:
    """Convert fiscal year int (e.g. 202503) to display label (e.g. '2025/03')."""
    year = fy // 100
    month = fy % 100
    return f"{year}/{month:02d}"


def _safe_float(val: Any) -> float | None:
    if val is None:
        return None
    try:
        v = float(val)
        return v if v != 0 else 0.0
    except (ValueError, TypeError):
        return None


def _safe_int(val: Any) -> int | None:
    if val is None:
        return None
    try:
        return int(val)
    except (ValueError, TypeError):
        return None


# ── Annual financials (zaimu_fy_all) ────────────────────────────

def map_annual_financials(data: dict[str, Any]) -> list[AnnualFinancials]:
    """Map zaimu_fy_all JSONP data to AnnualFinancials models."""
    raw = data.get("table", [])
    rows = raw if isinstance(raw, list) else []
    result = []
    for row in rows:
        fy = row.get("FISCAL_YEAR")
        if fy is None:
            continue
        result.append(AnnualFinancials(
            fiscal_period=_fiscal_label(fy),
            accounting_standard=_ACCOUNTING_STANDARD_MAP.get(
                row.get("ACCOUNTING_STANDARD_FLG"), ""
            ),
            revenue=_safe_float(row.get("SALES")),
            revenue_yoy=_safe_float(row.get("REV_SALES")),
            cost_of_sales=_safe_float(row.get("PL_COST_OF_SALES")),
            gross_profit=_safe_float(row.get("PL_GROSS_PROFIT_SALES")),
            sga=_safe_float(row.get("PL_SELLING_GENERAL_ADMINISTRATIVE_EXPENSES")),
            operating_profit=_safe_float(row.get("OPERATING_PROFIT")),
            operating_profit_yoy=_safe_float(row.get("REV_OPERATING_PROFIT")),
            recurring_profit=_safe_float(row.get("RECURRING_PROFIT")),
            recurring_profit_yoy=_safe_float(row.get("REV_RECURRING_PROFIT")),
            net_income=_safe_float(row.get("NET_PROFIT")),
            net_income_yoy=_safe_float(row.get("REV_NET_PROFIT")),
            eps=_safe_float(row.get("EPS")),
            bps=_safe_float(row.get("BPS")),
            ebitda=_safe_float(row.get("PL_EBITDA")),
        ))
    return result


# ── Cash flow (from zaimu_fy_all) ───────────────────────────────

def map_cash_flows(data: dict[str, Any]) -> list[CashFlow]:
    """Map zaimu_fy_all JSONP data to CashFlow models.

    Cash flow fields are embedded in the annual financials response.
    """
    raw = data.get("table", [])
    rows = raw if isinstance(raw, list) else []
    result = []
    for row in rows:
        fy = row.get("FISCAL_YEAR")
        if fy is None:
            continue
        opcf = _safe_float(row.get("OPCF"))
        icf = _safe_float(row.get("ICF"))
        fcf = _safe_float(row.get("FCF"))
        cash = _safe_float(row.get("Cash_or_Cash_Equivalents"))
        if opcf is None and icf is None and fcf is None and cash is None:
            continue
        # Financing CF = Total - Operating - Investing (not directly in data)
        financing_cf = None
        result.append(CashFlow(
            fiscal_period=_fiscal_label(fy),
            operating_cf=opcf,
            investing_cf=icf,
            financing_cf=financing_cf,
            cash_equivalents=cash,
            free_cf=fcf,
        ))
    return result


# ── Quarterly financials (zaimu_4q_all) ─────────────────────────

def map_quarterly_financials(data: dict[str, Any]) -> list[QuarterlyFinancials]:
    """Map zaimu_4q_all JSONP data to QuarterlyFinancials models."""
    raw = data.get("table", [])
    rows = raw if isinstance(raw, list) else []
    result = []
    for row in rows:
        fy = row.get("FISCAL_YEAR")
        if fy is None:
            continue
        quarter = row.get("FISCAL_TERM_TYPE", "")
        result.append(QuarterlyFinancials(
            fiscal_period=_fiscal_label(fy),
            quarter=quarter,
            revenue=_safe_float(row.get("SALES")),
            revenue_yoy=_safe_float(row.get("REV_SALES")),
            operating_profit=_safe_float(row.get("OPERATING_PROFIT")),
            operating_profit_yoy=_safe_float(row.get("REV_OPERATING_PROFIT")),
            recurring_profit=_safe_float(row.get("RECURRING_PROFIT")),
            recurring_profit_yoy=_safe_float(row.get("REV_RECURRING_PROFIT")),
            net_income=_safe_float(row.get("NET_PROFIT")),
            net_income_yoy=_safe_float(row.get("REV_NET_PROFIT")),
            eps=_safe_float(row.get("EPS")),
        ))
    return result


def map_quarterly_cumulative(data: dict[str, Any]) -> list[QuarterlyFinancials]:
    """Map zaimu_4q_acc JSONP data to QuarterlyFinancials models (cumulative)."""
    raw = data.get("table", [])
    rows = raw if isinstance(raw, list) else []
    result = []
    for row in rows:
        fy = row.get("FISCAL_YEAR")
        if fy is None:
            continue
        quarter = row.get("FISCAL_TERM_TYPE", "")
        result.append(QuarterlyFinancials(
            fiscal_period=_fiscal_label(fy),
            quarter=quarter,
            revenue=_safe_float(row.get("ACC_SA")),
            revenue_yoy=_safe_float(row.get("ACC_SA_REV")),
            operating_profit=_safe_float(row.get("ACC_OP")),
            operating_profit_yoy=_safe_float(row.get("ACC_OP_REV")),
            recurring_profit=_safe_float(row.get("ACC_RP")),
            recurring_profit_yoy=_safe_float(row.get("ACC_RP_REV")),
            net_income=_safe_float(row.get("ACC_NP")),
            net_income_yoy=_safe_float(row.get("ACC_NP_REV")),
            eps=_safe_float(row.get("ACC_EPS")),
        ))
    return result


# ── Balance sheet (zaimu_bs) ─────────────────────────────────────

def map_balance_sheets(data: dict[str, Any]) -> list[BalanceSheetRow]:
    """Map zaimu_bs JSONP data to BalanceSheetRow models.

    The data is a flat array of balance sheet snapshots per fiscal year.
    """
    raw = data.get("table", [])
    rows = raw if isinstance(raw, list) else []
    result = []
    for row in rows:
        fy = row.get("FISCAL_YEAR")
        if fy is None:
            continue
        result.append(BalanceSheetRow(
            fiscal_period=_fiscal_label(fy),
            total_assets=_safe_float(row.get("N_BS_TOTAL_ASSETS")),
            current_assets=_safe_float(row.get("N_BS_CURRENT_ASSET_TOTAL")),
            cash=_safe_float(row.get("N_BS_CASH_ATTRIBUTE")),
            receivables=_safe_float(row.get("N_BS_RECEIVABLE")),
            inventory=_safe_float(row.get("N_BS_INVENTORY")),
            fixed_assets=_safe_float(row.get("N_BS_FIXED_ASSET_TOTAL")),
            tangible_assets=_safe_float(row.get("N_BS_TANGIBLE_FIXED_ASSET_TOTAL")),
            intangible_assets=_safe_float(row.get("N_BS_INTANGIBLE_FIXED_ASSET_TOTAL")),
            investments=_safe_float(row.get("N_BS_FIXED_ASSET_OTHER")),
            total_liabilities=_safe_float(row.get("N_BS_LIABILITIES_TOTAL")),
            current_liabilities=_safe_float(row.get("N_BS_CURRENT_LIABILITIES_TOTAL")),
            payables=_safe_float(row.get("N_BS_TRADE_DEBT")),
            long_term_liabilities=_safe_float(row.get("N_BS_FIXED_LIABILITIES_TOTAL")),
            equity=_safe_float(row.get("N_BS_TOTAL_NA")),
            shareholders_equity=_safe_float(row.get("N_BS_CAPITAL")),
        ))
    return result


# ── Debt metrics (zaimu_fnc) ─────────────────────────────────────

def map_debt_metrics(data: dict[str, Any]) -> list[DebtMetrics]:
    """Map zaimu_fnc JSONP data to DebtMetrics models.

    The data is a dict keyed by fiscal year with prev/current/change.
    We extract from the 'current' sub-object of each year.
    """
    table = data.get("table", {})
    if isinstance(table, list):
        return []

    result = []
    for fy_key, entry in sorted(table.items()):
        current = entry.get("current", {})
        fy = current.get("FISCAL_YEAR")
        if fy is None or current.get("N_BS_TOTAL_ASSETS", 0) == 0:
            continue
        total_assets = _safe_float(current.get("N_BS_TOTAL_ASSETS"))
        equity = _safe_float(current.get("N_BS_CAPITAL"))
        equity_ratio = None
        if total_assets and equity:
            equity_ratio = round(equity / total_assets * 100, 2)

        result.append(DebtMetrics(
            fiscal_period=_fiscal_label(fy),
            total_assets=total_assets,
            shareholders_equity=equity,
            equity_ratio=equity_ratio,
        ))
    return result


# ── Employee data (employee) ─────────────────────────────────────

def map_employee_data(data: dict[str, Any]) -> list[EmployeeData]:
    """Map employee JSONP data to EmployeeData models.

    The data has graph.performance[] with named series:
    従業員数, 売上高, 営業利益, 経常利益, 当期利益 (per employee).
    """
    graph = data.get("graph", {})
    performance = graph.get("performance", [])

    # Build lookup by series name
    series: dict[str, list] = {}
    for s in performance:
        if isinstance(s, dict) and "name" in s:
            series[s["name"]] = s.get("data", [])

    headcount_data = series.get("従業員数", [])
    revenue_data = series.get("売上高", [])
    op_data = series.get("営業利益", [])
    rp_data = series.get("経常利益", [])
    ni_data = series.get("当期利益", [])

    # Build by date index
    dates: dict[str, dict[str, Any]] = {}
    for date, val in headcount_data:
        dates.setdefault(date, {})["headcount"] = val
    for date, val in revenue_data:
        dates.setdefault(date, {})["revenue_per_employee"] = val
    for date, val in op_data:
        dates.setdefault(date, {})["op_per_employee"] = val
    for date, val in rp_data:
        dates.setdefault(date, {})["rp_per_employee"] = val
    for date, val in ni_data:
        dates.setdefault(date, {})["ni_per_employee"] = val

    result = []
    for date in sorted(dates):
        d = dates[date]
        result.append(EmployeeData(
            fiscal_period=date,
            headcount=_safe_int(d.get("headcount")),
            revenue_per_employee=_safe_float(d.get("revenue_per_employee")),
            op_per_employee=_safe_float(d.get("op_per_employee")),
            rp_per_employee=_safe_float(d.get("rp_per_employee")),
            ni_per_employee=_safe_float(d.get("ni_per_employee")),
        ))
    return result


# ── Segment data (segment_fy) ────────────────────────────────────

def _extract_graph_series(data: list) -> dict[str, list]:
    """Extract named series data from graph performance array."""
    result: dict[str, list] = {}
    for s in data:
        if isinstance(s, dict) and "name" in s:
            result[s["name"]] = s.get("data", [])
    return result


def map_segment_data(data: dict[str, Any]) -> list[SegmentData]:
    """Map segment_fy JSONP data to SegmentData models.

    The data has graph.sales and graph.prof, each with performance/prev/per series.
    """
    graph = data.get("graph", {})

    sales_perf = _extract_graph_series(graph.get("sales", {}).get("performance", []))
    sales_prev = _extract_graph_series(graph.get("sales", {}).get("prev", []))
    prof_perf = _extract_graph_series(graph.get("prof", {}).get("performance", []))
    prof_prev = _extract_graph_series(graph.get("prof", {}).get("prev", []))
    prof_pct = _extract_graph_series(graph.get("prof", {}).get("per", []))

    # Collect all segment names
    segment_names = list(sales_perf.keys())

    result = []
    for seg_name in segment_names:
        s_data = sales_perf.get(seg_name, [])
        s_prev = {d: v for d, v in sales_prev.get(seg_name, [])}
        p_data = {d: v for d, v in prof_perf.get(seg_name, [])}
        p_prev = {d: v for d, v in prof_prev.get(seg_name, [])}
        p_pct = {d: v for d, v in prof_pct.get(seg_name, [])}

        for date, revenue in s_data:
            result.append(SegmentData(
                fiscal_period=date,
                segment_name=seg_name,
                revenue=_safe_float(revenue),
                revenue_yoy=_safe_float(s_prev.get(date)),
                profit=_safe_float(p_data.get(date)),
                profit_yoy=_safe_float(p_prev.get(date)),
                profit_pct=_safe_float(p_pct.get(date)),
            ))
    return result


# ── Dividend data (zaimu_dps) ────────────────────────────────────

def map_dividends(data: list | dict) -> list[DividendRow]:
    """Map zaimu_dps JSONP chart data to DividendRow models.

    The data is an array with a single series named '配当'.
    """
    series_list = data if isinstance(data, list) else data.get("table", [])

    result = []
    for series in series_list:
        if not isinstance(series, dict) or "data" not in series:
            continue
        for point in series["data"]:
            date_str, value = point[0], point[1]
            # Date format: "YY/MM" or "YY/MM(予)"
            is_forecast = "(予)" in str(date_str)
            clean_date = str(date_str).replace("(予)", "")
            # Convert "YY/MM" → "20YY/MM"
            parts = clean_date.split("/")
            if len(parts) == 2 and len(parts[0]) == 2:
                clean_date = f"20{parts[0]}/{parts[1]}"
            fiscal_period = f"{clean_date}{'(予)' if is_forecast else ''}"
            result.append(DividendRow(
                fiscal_period=fiscal_period,
                dps=_safe_float(value),
            ))
    return result
