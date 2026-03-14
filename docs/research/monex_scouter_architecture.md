# Monex 銘柄スカウター - Architecture Research

## Overview

銘柄スカウター is a stock analysis tool by Monex Securities, hosted at `monex.ifis.co.jp` (operated by IFIS Japan).

## Authentication

### Login Flow
1. User logs in at `www.monex.co.jp`
2. 銘柄スカウター is launched via SSO URL:
   `https://mst.monex.co.jp/pc/ITS/login/LoginIDPassword.jsp?transKbn=2&url1=/servlet/ITS/info/InfoToolCommonActivate?encodePrm=5y1xlqqnz87xhs35bqa6lu7dbu37g`
3. Redirects to `monex.ifis.co.jp` with session params (`hc`, `u_id`)
4. Sets cookies: `PHPSESSID`, `USER_ID`, `C_HC`

### Auth Requirements
- **HTML pages** (`monex.ifis.co.jp`): Require session cookies (PHPSESSID + C_HC)
- **JSON endpoints** (`img-sec.ifis.co.jp`): CloudFront-protected, return 403 without proper Referer header. These are JSONP endpoints loaded via `<script>` tags (no cookies sent cross-domain). **Likely need Referer: https://monex.ifis.co.jp/** header to access.

## Data Architecture

### Two Data Sources

1. **Server-side rendered HTML** - Most tabular data is embedded directly in the page HTML
2. **JSONP API** - Chart/graph data loaded via `$.ajax({dataType:'jsonp'})` from `img-sec.ifis.co.jp`

### JSONP API Endpoints

**Base URL**: `https://img-sec.ifis.co.jp/graph/{data_type}/{stock_code}.json`
**Real-time Base**: `https://img-sec.ifis.co.jp/graph_rt/{data_type}/{stock_code}.json`

| Endpoint Path | Description | Used By |
|---|---|---|
| `stock_price/{code}.json` | Stock price history | All tabs |
| `stock_chart_prog_all/{code}.json` | Progress chart (all metrics) | 企業分析 |
| `stock_chart_prog_n_all/{code}.json` | Progress chart (normalized) | 企業分析 |
| `zaimu_fy_all/{code}.json` | Annual financials (all) | 企業分析 |
| `zaimu_4q_all/{code}.json` | Quarterly financials (all) | 企業分析 |
| `zaimu_4q_acc/{code}.json` | Quarterly financials (cumulative) | 企業分析 |
| `zaimu_fa/{code}.json` | Financial analysis (fluctuation) | 企業分析 |
| `zaimu_bs/{code}.json` | Balance sheet | 企業分析 |
| `zaimu_fnc/{code}.json` | Financial condition | 企業分析 |
| `zaimu_itd/{code}.json` | Capex/depreciation/R&D | 企業分析 |
| `zaimu_ive/{code}.json` | Interest-bearing debt | 企業分析 |
| `zaimu_turnover_rate/{code}.json` | Turnover ratios | 企業分析 |
| `employee/{code}.json` | Employee data | 企業分析 |
| `seg_sales_pct/{code}.json` | Segment sales composition | セグメント |
| `segment_fy/{code}.json` | Segment annual data | セグメント |
| `segment_4q/{code}.json` | Segment quarterly data | セグメント |
| `foreign_sales/{code}.json` | Overseas sales data | セグメント |
| `act_est_hist_n/{code}.json` (graph_rt) | Actual vs estimate history | 業績予想修正 |
| `zaimu_dps/{code}.json` | Dividend data (chart) | 配当 |
| `zaimu_dps_table/{code}.json` | Dividend data (table) | 配当 |
| `stock_chart_dpsr/{code}.json` | Est. dividend yield chart | 配当 |
| `stock_chart_dpr/{code}.json` | Actual dividend yield chart | 配当 |
| `cons_chart/{code}.json` | Analyst consensus | アナリスト予想 |
| `stock_index/{code}.json` | PER/PBR/Dividend yield | 株価指標 |
| `stock_chart_eveb/{code}.json` | EV/EBITDA data | 株価指標 |
| `theory_per_est/{code}.json` | Theory PER (estimate) | 理論株価 |
| `theory_per_base/{code}.json` | Theory PER (base) | 理論株価 |
| `theory_eps_est/{code}.json` | Theory EPS (estimate) | 理論株価 |
| `theory_pbr_base/{code}.json` | Theory PBR (base) | 理論株価 |
| `theory_pbr_est/{code}.json` | Theory PBR (estimate) | 理論株価 |
| `theory_bps_move/{code}.json` | BPS movement | 理論株価 |

### JSONP Callback Pattern
- Standard: `{data_type}{stock_code}` (e.g., `stock_price7203`, `z_fy_all7203`)
- Exception: `eveb{code}` for `stock_chart_eveb`

### Internal PHP Endpoints (require session cookies)
- `/index.php?sa=favorite&type=insert&code={code}` - Add to favorites
- `/index.php?sa=favorite&type=delete&code={code}` - Remove from favorites
- `/index.php?sa=autoComplete&wd={query}&limit={n}` - Stock search autocomplete
- `/index.php?sa=tablestate&type=open&section_id={id}` - Toggle table sections
- `/index.php?sa=snsshare` - SNS share

## Page URLs (Tab Structure)

| Tab | URL Pattern | `sa` parameter |
|---|---|---|
| 企業分析 | `?sa=report_zaimu&bcode={code}` | `report_zaimu` |
| チャート | `?sa=report_chart&bcode={code}` | `report_chart` |
| セグメント・海外 | `?sa=report_segment&bcode={code}` | `report_segment` |
| 業績予想修正 | `?sa=report_announce_hist&bcode={code}` | `report_announce_hist` |
| 配当・株主還元 | `?sa=report_dps&bcode={code}` | `report_dps` |
| アナリスト予想 | `?sa=report_est&bcode={code}` | `report_est` |
| 株価指標 | `?sa=report_index&bcode={code}` | `report_index` |
| 理論株価 | `?sa=report_theory_dps&bcode={code}` | `report_theory_dps` |
| 業績ニュース | `?sa=report_topix&bcode={code}` | `report_topix` |
| 適時開示 | `?sa=report_disclose&bcode={code}` | `report_disclose` |

### Search/Discovery
- `?sa=find&ta=e&wd={query}` - Search by name/code
- `?sa=find&ta=e&type=1` - Basic info list
- `?sa=find&ta=p&type=1` - Earnings schedule list
- `?sa=find&ta=n&type=1` - Earnings forecast list

## HTML-Embedded Data (Server-Side Rendered)

The 企業分析 page embeds rich structured data in HTML tables:
- **企業情報**: Company overview, products, employees, listing date
- **同業他社情報**: Peer companies
- **銘柄カルテ**: Stock "medical chart" - key metrics summary
- **今期進捗状況**: Current period progress (sales, op profit, rp, np with Q1-Q3 actuals)
- **通期業績推移**: Full-year financials (10+ years of P&L data with growth rates)
- **四半期業績推移**: Quarterly financials (3-month and cumulative)
- **キャッシュフロー推移**: Cash flow history
- **貸借対照表**: Balance sheet (full breakdown)
- **設備投資・減価償却費・研究開発費**: Capex/Depreciation/R&D
- **有利子負債**: Interest-bearing debt ratios
- **各種回転率**: Turnover ratios
- **従業員数・1人当り業績**: Headcount & per-employee metrics
- **指標一覧**: Valuation metrics (PER, PBR, ROE, ROA, etc.)

### Inline JSON Data
- Stock price summary (embedded via `JSON.parse()`): PER, PBR, 52-week high/low, target price, etc.
- Adjustment coefficients (for stock splits)
- User info (favorites, viewing history)
- Theory stock price data (massive inline JSON on 理論株価 tab)

## Technology Stack
- **Backend**: PHP (traditional server-side rendering)
- **Frontend**: jQuery 2.2.4, jQuery UI
- **Charts**: Highstock (Highcharts for financial data)
- **Data Transport**: JSONP (not standard AJAX/REST)
- **CDN**: CloudFront (for `img-sec.ifis.co.jp`)
- **Other**: html-to-image.js (screenshot export), jquery.tablesorter, jquery.rateyo, moment.js, bignumber.js

## Recommended Library Approach

### For Graph/Chart Data (JSONP endpoints)
**Backend API approach**: Make HTTP requests to `img-sec.ifis.co.jp` with proper Referer header.
- Pros: Structured JSON, clean data
- Cons: Need to handle JSONP wrapper, may need Referer header, CloudFront may block

### For Table Data (HTML-embedded)
**HTML scraping approach**: Fetch HTML pages from `monex.ifis.co.jp` with session cookies, parse HTML tables.
- Pros: Rich data already in structured tables, no additional requests needed
- Cons: Requires session cookies (login), HTML parsing needed

### Recommended Hybrid Approach
1. **Login via requests**: POST to `mst.monex.co.jp` login endpoint, follow redirects to get session cookies
2. **Scrape HTML**: Fetch each tab's HTML, parse embedded tables with BeautifulSoup
3. **Fetch JSONP**: Use session's Referer context to fetch JSON endpoints, strip JSONP wrapper
4. Both sources complement each other - HTML has table data, JSONP has chart/graph data
