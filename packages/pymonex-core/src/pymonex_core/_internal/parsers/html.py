"""HTML parsers for server-side rendered data in 銘柄スカウター pages."""

from __future__ import annotations

import re

from bs4 import BeautifulSoup, Tag

from pymonex_core._internal.models import (
    CompanyInfo,
    Karte,
    KarteItem,
    StockSummary,
)


def _parse_number(text: str) -> float | None:
    """Parse a Japanese-formatted number like '3,370.0' or '-97.0'."""
    cleaned = text.replace(",", "").replace("円", "").replace("倍", "").replace("%", "")
    cleaned = cleaned.replace("億", "").replace("百万", "").strip()
    if not cleaned or cleaned == "--" or cleaned == "-":
        return None
    try:
        return float(cleaned)
    except ValueError:
        return None


def _parse_int(text: str) -> int | None:
    """Parse a formatted integer like '383,853人'.

    Stops at first non-numeric, non-comma character after digits begin.
    """
    # Extract just the leading number portion (e.g. "383,853" from "383,853人 (2025/03現在)")
    match = re.match(r"[\s]*([\d,]+)", text)
    if not match:
        return None
    cleaned = match.group(1).replace(",", "")
    if not cleaned:
        return None
    try:
        return int(cleaned)
    except ValueError:
        return None


def _extract_summary_value(text: str) -> float | None:
    """Extract numeric value from summary cell text like '12.3倍' or '532,291億円'."""
    return _parse_number(text)


def parse_stock_summary(soup: BeautifulSoup, code: str) -> StockSummary:
    """Parse the stock summary header from any 銘柄スカウター page."""
    # Stock name from header
    stock_span = soup.select_one("span.stock")
    name = ""
    if stock_span:
        full_text = stock_span.get_text(strip=True)
        name = full_text.replace(code, "").strip()

    # Market and sector from secondary table
    market = ""
    sector = ""
    secondary = soup.select_one("table.secondary")
    if secondary:
        cells = secondary.select("td")
        if len(cells) >= 1:
            market = cells[0].get_text(strip=True)
        if len(cells) >= 2:
            sector = cells[1].get_text(strip=True)

    # Price
    close_price = None
    price_span = soup.select_one("span.close_price")
    if price_span:
        close_price = _parse_number(price_span.get_text(strip=True))

    # Change
    change = None
    change_span = soup.select_one("span.adjust_num")
    if change_span:
        change = _parse_number(change_span.get_text(strip=True))

    change_pct = None
    pct_span = soup.select_one("span.adjust_per")
    if pct_span:
        text = pct_span.get_text(strip=True).strip("()")
        change_pct = _parse_number(text)

    # Summary table metrics
    summary_data: dict[str, str] = {}
    summary_table = soup.select_one("table.summary")
    if summary_table:
        for tr in summary_table.select("tr"):
            cells = tr.select("td, th")
            # cells come in pairs: label, value, label, value
            for i in range(0, len(cells) - 1, 2):
                label = cells[i].get_text(strip=True)
                value = cells[i + 1].get_text(strip=True)
                if label:
                    summary_data[label] = value

    return StockSummary(
        code=code,
        name=name,
        market=market,
        sector=sector,
        close_price=close_price,
        change=change,
        change_pct=change_pct,
        market_cap=_extract_summary_value(summary_data.get("時価総額", "")),
        per_forecast=_extract_summary_value(summary_data.get("PER(予)", "")),
        pbr_actual=_extract_summary_value(summary_data.get("PBR(実)", "")),
        dividend_yield_forecast=_extract_summary_value(
            summary_data.get("配当利回り(予)", "")
        ),
        roe_actual=_extract_summary_value(summary_data.get("ROE(実)", "")),
        roa_actual=_extract_summary_value(summary_data.get("ROA(実)", "")),
        roic_actual=_extract_summary_value(summary_data.get("ROIC(実)", "")),
        equity_ratio=_extract_summary_value(summary_data.get("自己資本比率", "")),
    )


def parse_company_info(soup: BeautifulSoup, code: str) -> CompanyInfo:
    """Parse 企業情報 section from the 企業分析 page."""
    # Stock name
    stock_span = soup.select_one("span.stock")
    name = ""
    if stock_span:
        full_text = stock_span.get_text(strip=True)
        name = full_text.replace(code, "").strip()

    # Find 企業情報 section
    description = None
    products = None
    employees = None
    listing_date = None
    fiscal_month = None
    url = None

    for h2 in soup.find_all("h2"):
        if "企業情報" in h2.get_text():
            overview = h2.find_next("div", class_="overview")
            if not overview:
                break
            table = overview.find("table")
            if not table:
                break
            for tr in table.find_all("tr"):
                th = tr.find("th")
                td = tr.find("td")
                if not th or not td:
                    continue
                label = th.get_text(strip=True)
                if label == "企業概要":
                    description = td.get_text(strip=True)
                elif label == "取扱商品":
                    products = td.get_text(strip=True)
                elif label == "従業員数":
                    employees = _parse_int(td.get_text(strip=True))
                elif label == "上場年月":
                    listing_date = td.get_text(strip=True)
                elif label == "決算月":
                    month_text = td.get_text(strip=True).replace("月", "")
                    fiscal_month = _parse_int(month_text)
                elif label == "企業URL":
                    a_tag = td.find("a")
                    url = a_tag["href"] if a_tag and a_tag.get("href") else td.get_text(strip=True)
            break

    return CompanyInfo(
        code=code,
        name=name,
        description=description,
        products=products,
        employees=employees,
        listing_date=listing_date,
        fiscal_month=fiscal_month,
        url=url,
    )


def _parse_karte_record(record: Tag) -> tuple[str, KarteItem] | None:
    """Parse a single 銘柄カルテ record_mass div."""
    title_div = record.select_one("div.record_title")
    if not title_div:
        return None

    title_text = title_div.get_text(strip=True).replace("詳細を見る", "").strip()

    table = record.find("table")
    if not table:
        return None

    thead = table.find("thead")
    tbody = table.find("tbody")
    if not thead or not tbody:
        return None

    header_cells = [td.get_text(strip=True) for td in thead.find_all(["td", "th"])]
    value_cells = [td.get_text(strip=True) for td in tbody.find_all(["td", "th"])]

    label = header_cells[0] if header_cells else ""
    value = value_cells[0].replace("\xa0", " ") if value_cells else ""
    sub_label = header_cells[1] if len(header_cells) > 1 else None
    sub_value = value_cells[1].replace("\xa0", " ") if len(value_cells) > 1 else None

    item = KarteItem(label=label, value=value, sub_label=sub_label, sub_value=sub_value)

    # Map title to field name
    field_map = {
        "長期業績トレンド": "long_term_trend",
        "短期業績トレンド": "short_term_trend",
        "配当": "dividend",
        "財務健全性": "financial_health",
        "株価分析": "valuation",
        "アナリスト評価": "analyst_rating",
    }
    field_name = field_map.get(title_text)
    if field_name:
        return field_name, item
    return None


def parse_karte(soup: BeautifulSoup, code: str) -> Karte:
    """Parse 銘柄カルテ section from the page."""
    karte_data: dict[str, KarteItem] = {}

    for h2 in soup.find_all("h2"):
        if "銘柄カルテ" in h2.get_text():
            karte_div = h2.find_next("div", class_="brand_medical_record")
            if not karte_div:
                break
            for record in karte_div.select("div.record_mass"):
                parsed = _parse_karte_record(record)
                if parsed:
                    field_name, item = parsed
                    karte_data[field_name] = item
            break

    return Karte(code=code, **karte_data)


def parse_financials_page(soup: BeautifulSoup, code: str) -> dict:
    """Parse the full 企業分析 page, returning all embedded data.

    Returns a dict with keys:
        - summary: StockSummary
        - company_info: CompanyInfo
        - karte: Karte
    """
    return {
        "summary": parse_stock_summary(soup, code),
        "company_info": parse_company_info(soup, code),
        "karte": parse_karte(soup, code),
    }
