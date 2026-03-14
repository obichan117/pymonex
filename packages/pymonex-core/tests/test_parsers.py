"""Tests for JSONP and HTML parsers."""

import json
from pathlib import Path

import pytest
from bs4 import BeautifulSoup

from pymonex_core._internal.parsers.jsonp import (
    map_annual_financials,
    map_balance_sheets,
    map_cash_flows,
    map_debt_metrics,
    map_employee_data,
    map_quarterly_cumulative,
    map_quarterly_financials,
    parse_jsonp_response,
)
from pymonex_core._internal.parsers.html import (
    parse_company_info,
    parse_financials_page,
    parse_karte,
    parse_stock_summary,
)

FIXTURES = Path(__file__).parent / "fixtures"


def _load_json(name: str) -> dict:
    return json.loads((FIXTURES / name).read_text())


def _load_html(name: str) -> BeautifulSoup:
    return BeautifulSoup((FIXTURES / name).read_text(), "lxml")


# ── JSONP parser ─────────────────────────────────────────────────


class TestJsonpParser:
    def test_pure_json(self):
        result = parse_jsonp_response('{"key": "value"}')
        assert result == {"key": "value"}

    def test_jsonp_wrapped(self):
        result = parse_jsonp_response('stock_price7203({"close": 3370})')
        assert result == {"close": 3370}

    def test_jsonp_with_semicolon(self):
        result = parse_jsonp_response('z_fy_all7203({"revenue": 100});')
        assert result == {"revenue": 100}

    def test_jsonp_with_whitespace(self):
        result = parse_jsonp_response('  callback123({"a": 1})  \n')
        assert result == {"a": 1}


# ── JSONP mappers (with real fixture data) ───────────────────────


@pytest.fixture()
def fy_all_data():
    return _load_json("jsonp_zaimu_fy_all_7203.json")


@pytest.fixture()
def q4_all_data():
    return _load_json("jsonp_zaimu_4q_all_7203.json")


@pytest.fixture()
def q4_acc_data():
    return _load_json("jsonp_zaimu_4q_acc_7203.json")


@pytest.fixture()
def bs_data():
    return _load_json("jsonp_zaimu_bs_7203.json")


@pytest.fixture()
def fnc_data():
    return _load_json("jsonp_zaimu_fnc_7203.json")


@pytest.fixture()
def employee_data():
    return _load_json("jsonp_employee_7203.json")


@pytest.fixture()
def zaimu_html():
    return _load_html("report_zaimu_7203.html")


class TestAnnualFinancials:
    def test_maps_all_rows(self, fy_all_data):
        result = map_annual_financials(fy_all_data)
        assert len(result) > 10

    def test_first_row_fields(self, fy_all_data):
        result = map_annual_financials(fy_all_data)
        first = result[0]
        assert first.fiscal_period == "2007/03"
        assert first.revenue == 23948091.0
        assert first.operating_profit == 2238683.0
        assert first.eps == 126.14
        assert first.bps == 908.14

    def test_accounting_standard(self, fy_all_data):
        result = map_annual_financials(fy_all_data)
        # First entries are Japanese GAAP (flag=2)
        assert result[0].accounting_standard == "日本基準"

    def test_yoy_values(self, fy_all_data):
        result = map_annual_financials(fy_all_data)
        first = result[0]
        assert first.revenue_yoy == 13.838
        assert first.operating_profit_yoy == 19.184


class TestCashFlows:
    def test_maps_cash_flow_rows(self, fy_all_data):
        result = map_cash_flows(fy_all_data)
        assert len(result) > 5

    def test_first_row(self, fy_all_data):
        result = map_cash_flows(fy_all_data)
        first = result[0]
        assert first.fiscal_period == "2007/03"
        assert first.operating_cf == 3238173.0
        assert first.investing_cf == -3814378.0
        assert first.free_cf == 881768.0
        assert first.cash_equivalents == 1900379.0


class TestQuarterlyFinancials:
    def test_maps_quarterly_rows(self, q4_all_data):
        result = map_quarterly_financials(q4_all_data)
        assert len(result) > 10

    def test_quarter_types(self, q4_all_data):
        result = map_quarterly_financials(q4_all_data)
        quarters = {r.quarter for r in result}
        assert "Q1" in quarters
        assert "FY" in quarters

    def test_first_row_fields(self, q4_all_data):
        result = map_quarterly_financials(q4_all_data)
        first = result[0]
        assert first.fiscal_period == "2021/03"
        assert first.quarter == "FY"
        assert first.revenue == 7689339.0


class TestQuarterlyCumulative:
    def test_maps_cumulative_rows(self, q4_acc_data):
        result = map_quarterly_cumulative(q4_acc_data)
        assert len(result) > 10

    def test_first_row(self, q4_acc_data):
        result = map_quarterly_cumulative(q4_acc_data)
        first = result[0]
        assert first.fiscal_period == "2021/03"
        assert first.revenue == 27214594.0


class TestBalanceSheets:
    def test_maps_all_rows(self, bs_data):
        result = map_balance_sheets(bs_data)
        assert len(result) > 10

    def test_first_row(self, bs_data):
        result = map_balance_sheets(bs_data)
        first = result[0]
        assert first.fiscal_period == "2007/03"
        assert first.total_assets == 32574779.0
        assert first.current_assets == 11784123.0
        assert first.cash == 1927088.0
        assert first.equity == 11836092.0

    def test_liabilities(self, bs_data):
        result = map_balance_sheets(bs_data)
        first = result[0]
        assert first.total_liabilities == 20110443.0
        assert first.payables == 2211586.0


class TestDebtMetrics:
    def test_maps_rows(self, fnc_data):
        result = map_debt_metrics(fnc_data)
        assert len(result) > 0

    def test_equity_ratio_calculated(self, fnc_data):
        result = map_debt_metrics(fnc_data)
        # Should have at least one row with equity ratio
        rows_with_ratio = [r for r in result if r.equity_ratio is not None]
        assert len(rows_with_ratio) > 0


class TestEmployeeData:
    def test_maps_employee_rows(self, employee_data):
        result = map_employee_data(employee_data)
        assert len(result) > 10

    def test_first_row(self, employee_data):
        result = map_employee_data(employee_data)
        first = result[0]
        assert first.fiscal_period == "2012/03"
        assert first.headcount == 325905


# ── HTML parsers ─────────────────────────────────────────────────


class TestStockSummary:
    def test_basic_info(self, zaimu_html):
        result = parse_stock_summary(zaimu_html, "7203")
        assert result.code == "7203"
        assert result.name == "トヨタ自動車"
        assert result.market == "東証プライム"
        assert result.sector == "輸送用機器"

    def test_price(self, zaimu_html):
        result = parse_stock_summary(zaimu_html, "7203")
        assert result.close_price == 3370.0
        assert result.change == -97.0
        assert result.change_pct == -2.80

    def test_summary_metrics(self, zaimu_html):
        result = parse_stock_summary(zaimu_html, "7203")
        assert result.market_cap == 532291.0
        assert result.per_forecast == 12.3
        assert result.pbr_actual == 1.13
        assert result.dividend_yield_forecast == 2.82
        assert result.roe_actual == 13.59
        assert result.equity_ratio == 38.4


class TestCompanyInfo:
    def test_basic_fields(self, zaimu_html):
        result = parse_company_info(zaimu_html, "7203")
        assert result.code == "7203"
        assert result.name == "トヨタ自動車"
        assert result.employees == 383853
        assert result.fiscal_month == 3
        assert result.listing_date == "1949年5月"
        assert result.url == "https://global.toyota/jp/"

    def test_description_present(self, zaimu_html):
        result = parse_company_info(zaimu_html, "7203")
        assert result.description is not None
        assert "トヨタ" in result.description or "モビリティ" in result.description


class TestKarte:
    def test_all_sections_parsed(self, zaimu_html):
        result = parse_karte(zaimu_html, "7203")
        assert result.code == "7203"
        assert result.long_term_trend is not None
        assert result.short_term_trend is not None
        assert result.dividend is not None
        assert result.financial_health is not None
        assert result.valuation is not None
        assert result.analyst_rating is not None

    def test_long_term_trend(self, zaimu_html):
        result = parse_karte(zaimu_html, "7203")
        lt = result.long_term_trend
        assert lt.label == "売上高"
        assert lt.sub_label == "5年平均成長率"
        assert "10.0%" in lt.sub_value

    def test_dividend(self, zaimu_html):
        result = parse_karte(zaimu_html, "7203")
        d = result.dividend
        assert d.label == "年間1株配当"
        assert "90.0円" in d.value


class TestFinancialsPage:
    def test_returns_all_sections(self, zaimu_html):
        result = parse_financials_page(zaimu_html, "7203")
        assert "summary" in result
        assert "company_info" in result
        assert "karte" in result
