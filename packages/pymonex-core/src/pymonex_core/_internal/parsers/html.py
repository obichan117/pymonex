"""HTML parsers for server-side rendered data in 銘柄スカウター pages."""

from __future__ import annotations

from bs4 import BeautifulSoup

from pymonex_core._internal.models import (
    AnnualFinancials,
    BalanceSheetRow,
    CashFlow,
    CompanyInfo,
    DebtMetrics,
    EmployeeData,
    Karte,
    QuarterlyFinancials,
    StockSummary,
)


def parse_company_info(soup: BeautifulSoup, code: str) -> CompanyInfo:
    """Parse 企業情報 section from the 企業分析 page."""
    raise NotImplementedError("TODO: implement HTML parser for 企業情報")


def parse_financials_page(soup: BeautifulSoup, code: str) -> dict:
    """Parse the full 企業分析 page, returning all embedded data.

    Returns a dict with keys:
        - summary: StockSummary
        - company_info: CompanyInfo
        - karte: Karte
        - annual_financials: list[AnnualFinancials]
        - quarterly_financials: list[QuarterlyFinancials]
        - quarterly_cumulative: list[QuarterlyFinancials]
        - cash_flows: list[CashFlow]
        - balance_sheets: list[BalanceSheetRow]
        - debt_metrics: list[DebtMetrics]
        - employees: list[EmployeeData]
    """
    raise NotImplementedError("TODO: implement full 企業分析 page parser")
