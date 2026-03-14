"""HTML parsers for server-side rendered data in 銘柄スカウター pages."""

from __future__ import annotations

import re

from bs4 import BeautifulSoup, Tag

from pymonex_core._internal.models import (
    AnalystConsensus,
    CompanyInfo,
    Karte,
    KarteItem,
    StockSummary,
    ValuationMetrics,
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


# ── Analyst page (report_est) ────────────────────────────────────

def _find_section_table(soup: BeautifulSoup, heading: str) -> Tag | None:
    """Find the first table after an h2 containing the given text."""
    for h2 in soup.find_all("h2"):
        if heading in h2.get_text():
            return h2.find_next("table")
    return None


def parse_analyst(soup: BeautifulSoup, code: str) -> AnalystConsensus:
    """Parse analyst consensus data from the report_est page.

    Extracts rating distribution, target price, and analyst count.
    """
    # Rating distribution
    rating = None
    num_analysts = 0
    rating_table = _find_section_table(soup, "レーティング分布")
    if rating_table:
        total_score = 0.0
        total_people = 0
        for tr in rating_table.find_all("tr"):
            cells = [c.get_text(strip=True) for c in tr.find_all(["th", "td"])]
            if len(cells) >= 2:
                # Pattern: "強気(5点)" → score=5, "9人" → count=9
                score_match = re.search(r"(\d)点", cells[0])
                count_match = re.search(r"(\d+)人", cells[1])
                if score_match and count_match:
                    score = int(score_match.group(1))
                    count = int(count_match.group(1))
                    total_score += score * count
                    total_people += count
        if total_people > 0:
            rating = round(total_score / total_people, 2)
            num_analysts = total_people

    # Target price
    target_price = None
    target_price_diff_pct = None
    target_table = _find_section_table(soup, "目標株価コンセンサス")
    if target_table:
        rows = target_table.find_all("tr")
        if len(rows) >= 2:
            cells = [c.get_text(strip=True) for c in rows[1].find_all(["th", "td"])]
            if len(cells) >= 3:
                target_price = _parse_number(cells[0])
                target_price_diff_pct = _parse_number(cells[2])

    return AnalystConsensus(
        code=code,
        rating=rating,
        target_price=target_price,
        target_price_diff_pct=target_price_diff_pct,
        num_analysts=num_analysts,
    )


# ── Valuation page (report_index) ────────────────────────────────

def parse_valuation(soup: BeautifulSoup, code: str) -> ValuationMetrics:
    """Parse valuation metrics from the report_index page.

    Extracts PER, PBR, EV/EBITDA, and profitability ratios from the
    指標一覧 section (same structure as report_zaimu bottom section).
    """
    # Build a lookup of all th→td pairs on the page
    metrics: dict[str, str] = {}

    for table in soup.find_all("table"):
        rows = table.find_all("tr")
        for tr in rows:
            cells = tr.find_all(["th", "td"])
            if len(cells) == 2:
                label = cells[0].get_text(strip=True)
                value = cells[1].get_text(strip=True)
                if label:
                    metrics[label] = value
            elif len(cells) == 4:
                # Summary-style 4-column rows
                for i in range(0, 3, 2):
                    label = cells[i].get_text(strip=True)
                    value = cells[i + 1].get_text(strip=True)
                    if label:
                        metrics[label] = value

        # Dedicated PER/PBR tables: header row has label, data row has value
        # Pattern: row0 = ["予想PER", "", "株価", "予想1株当り利益"]
        #          row1 = ["12.3倍", "", "3,370.0円", "273.9円"]
        if len(rows) >= 2:
            header = [c.get_text(strip=True) for c in rows[0].find_all(["th", "td"])]
            data = [c.get_text(strip=True) for c in rows[1].find_all(["th", "td"])]
            if header and data:
                if "予想PER" in header[0] and data and "倍" in data[0]:
                    metrics["予想PER_top"] = data[0]
                elif "実績PBR" in header[0] and data and "倍" in data[0]:
                    metrics["実績PBR_top"] = data[0]

    per = _parse_number(
        metrics.get("予想PER_top", metrics.get("予想PER（会社予想）", ""))
    )
    pbr = _parse_number(
        metrics.get("実績PBR_top", metrics.get("PBR", ""))
    )

    return ValuationMetrics(
        code=code,
        per_forecast=per,
        per_relative_2yr=_parse_number(metrics.get("予想PER相対水準（2年）", "")),
        per_relative_5yr=_parse_number(metrics.get("予想PER相対水準（5年）", "")),
        pbr=pbr,
        pbr_relative_2yr=_parse_number(metrics.get("PBR相対水準（2年）", "")),
        pbr_relative_5yr=_parse_number(metrics.get("PBR相対水準（5年）", "")),
        ev_ebitda=_parse_number(metrics.get("EV/EBITDA", "")),
        roe=_parse_number(metrics.get("実績ROE", metrics.get("ROE(実)", ""))),
        roa=_parse_number(metrics.get("実績ROA", metrics.get("ROA(実)", ""))),
        roic=_parse_number(metrics.get("ROIC", metrics.get("ROIC(実)", ""))),
    )
