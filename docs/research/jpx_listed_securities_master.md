# JPX Listed Securities Master Data (東証上場銘柄一覧)

## Source

**Official page:** https://www.jpx.co.jp/markets/statistics-equities/misc/01.html

**Download URL:** https://www.jpx.co.jp/markets/statistics-equities/misc/tvdivq0000001vg2-att/data_j.xls

**Contact:** Tokyo Stock Exchange, Equities Department Data Services
- Email: databank-geppou@jpx.co.jp
- Phone: 050-3377-7774

## File Format

- **Format:** Excel (.xls) — legacy binary format (not .xlsx)
- **File size:** ~808 KB
- **Sheet:** Sheet1 (single sheet)
- **Encoding:** Standard Japanese (Shift-JIS in XLS container)
- **Library to read:** `xlrd` (Python) — `openpyxl` does NOT support .xls

## Update Frequency

- **Monthly** — data reflects status as of the last business day of each month
- **Published:** after 9:00 AM on the 3rd business day of each month
- **Warning:** JPX may replace the file at the same URL; download and save locally

## Column Structure (10 columns)

| # | Japanese Header | English | Type | Example |
|---|----------------|---------|------|---------|
| 0 | 日付 | Date | Float (YYYYMMDD) | `20260228.0` |
| 1 | コード | Stock Code | String or Float | `1301.0`, `130A` |
| 2 | 銘柄名 | Company Name | String (full-width) | `極洋` |
| 3 | 市場・商品区分 | Market Segment | String | `プライム（内国株式）` |
| 4 | 33業種コード | 33-Sector Code | String or Float | `50.0`, `-` |
| 5 | 33業種区分 | 33-Sector Name | String | `水産・農林業`, `-` |
| 6 | 17業種コード | 17-Sector Code | String or Float | `1.0`, `-` |
| 7 | 17業種区分 | 17-Sector Name | String | `食品`, `-` |
| 8 | 規模コード | Scale Code | String or Float | `6.0`, `-` |
| 9 | 規模区分 | Scale Name | String | `TOPIX Small 1`, `-` |

### Notes on types
- Date is stored as float `20260228.0` — need to parse as `int` then `datetime.strptime(str(int(v)), '%Y%m%d')`
- Stock codes: mostly numeric (`1301.0`) but newer IPOs use alphanumeric (`130A`) — 342 out of 4439 as of Feb 2026
- Missing values use dash string `"-"` (not empty/null) — applies to ETFs, REITs, etc. that don't have industry/scale classification

## Market Segments (市場・商品区分)

| Segment | Count | Notes |
|---------|-------|-------|
| プライム（内国株式） | 1,596 | Prime Market (domestic) |
| スタンダード（内国株式） | 1,570 | Standard Market (domestic) |
| グロース（内国株式） | 602 | Growth Market (domestic) |
| ETF・ETN | 433 | Exchange-traded funds/notes |
| PRO Market | 168 | Tokyo PRO Market |
| REIT・ベンチャーファンド・カントリーファンド・インフラファンド | 63 | REITs and funds |
| スタンダード（外国株式） | 2 | Standard (foreign) |
| グロース（外国株式） | 2 | Growth (foreign) |
| 出資証券 | 2 | Equity certificates |
| プライム（外国株式） | 1 | Prime (foreign) |

**Total records:** 4,439 (Feb 2026)

Domestic equities only (Prime + Standard + Growth): **3,768**

## Scale Categories (規模区分) — TOPIX Size

| Scale | Count | Notes |
|-------|-------|-------|
| TOPIX Core30 | 31 | Top 30 by market cap |
| TOPIX Large70 | 69 | Next 70 |
| TOPIX Mid400 | 396 | Next 400 |
| TOPIX Small 1 | 494 | Smaller |
| TOPIX Small 2 | 671 | Smallest |
| `-` (unclassified) | 2,778 | ETFs, REITs, Growth, PRO, etc. |

**Total with scale classification:** 1,661 (Prime + Standard large enough for TOPIX tiers)

## 33-Sector Industry Classification (33業種区分)

33 sectors plus `-` for unclassified (ETFs, REITs). The 33-sector system is the standard TSE industry classification (東証33業種).

Full list: 水産・農林業, 鉱業, 建設業, 食料品, 繊維製品, パルプ・紙, 化学, 医薬品, 石油・石炭製品, ゴム製品, ガラス・土石製品, 鉄鋼, 非鉄金属, 金属製品, 機械, 電気機器, 輸送用機器, 精密機器, その他製品, 電気・ガス業, 陸運業, 海運業, 空運業, 倉庫・運輸関連業, 情報・通信業, 卸売業, 小売業, 銀行業, 証券・商品先物取引業, 保険業, その他金融業, 不動産業, サービス業

## 17-Sector Industry Classification (17業種区分)

The 17-sector system is a more aggregated classification (TOPIX-17):
食品, エネルギー資源, 建設・資材, 素材・化学, 医薬品, 自動車・輸送機, 鉄鋼・非鉄, 機械, 電機・精密, 情報通信・サービスその他, 電力・ガス, 運輸・物流, 商社・卸売, 小売, 銀行, 金融（除く銀行）, 不動産

## Data NOT included

- **Listing date (上場日)** — NOT in this file
- **Share price / market cap** — NOT in this file
- **English company name** — NOT in this file (full-width Japanese only)
- **Sector code mapping** — codes are included but no separate code table

## Usage for pymonex

This master data is useful for:
1. **Validating stock codes** — confirm a code is listed and on which market
2. **Filtering by market** — Prime/Standard/Growth only (exclude ETFs, REITs, PRO)
3. **Industry analysis** — group companies by 33-sector or 17-sector
4. **TOPIX scale** — identify large-cap vs small-cap
5. **Universe construction** — build a watchlist of all Prime stocks, etc.

### Parsing considerations
- Read with `xlrd` (not `openpyxl` — .xls format)
- Or convert to pandas: `pd.read_excel(url, engine='xlrd')`
- Stock code column needs careful handling: numeric codes stored as float, alphanumeric as string
- Company names use full-width characters (e.g., `ＴＯＰＩＸ` not `TOPIX`)
