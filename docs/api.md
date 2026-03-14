# API Reference

## Scouter

::: pymonex.Scouter

The main high-level interface to Monex Stock Scouter data. All data methods return `pandas.DataFrame`.

```python
from pymonex import Scouter
```

### Constructor

```python
Scouter(
    cookie_path: Path | None = None,
    *,
    cache: bool = False,
    cache_path: Path | None = None,
)
```

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `cookie_path` | `Path \| None` | `None` | Custom path for cookie storage. Defaults to `~/.cache/pymonex/cookies.json` |
| `cache` | `bool` | `False` | Enable ETag-based SQLite caching for JSONP data |
| `cache_path` | `Path \| None` | `None` | Custom path for cache database. Defaults to `~/.cache/pymonex/cache.db` |

---

### Authentication Methods

#### `login(*, headless: bool = False) -> None`

Open a browser window for manual passkey authentication. Session cookies are saved automatically.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `headless` | `bool` | `False` | Run browser in headless mode |

#### `restore_session() -> bool`

Try to restore a previous session from saved cookies.

**Returns:** `True` if session was restored and is valid, `False` otherwise.

#### `close() -> None`

Close the underlying HTTP client and release resources.

---

### JSONP-Backed Methods

These methods fetch data from JSONP chart endpoints. They support caching when `cache=True` is set in the constructor.

All JSONP methods accept:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `code` | `str` | *(required)* | Stock code (e.g., `"7203"`) |
| `live` | `bool` | `False` | Force fresh fetch, bypassing cache |

#### `financials(code, *, live=False) -> DataFrame`

通期業績推移 -- Annual financial performance.

**Columns:** 決算期, 会計基準, 売上高, 売上高前期比(%), 営業利益, 営業利益前期比(%), 経常利益, 経常利益前期比(%), 当期利益, 当期利益前期比(%), EPS, BPS

#### `quarterly(code, *, cumulative=False, live=False) -> DataFrame`

四半期業績推移 -- Quarterly financial performance.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `cumulative` | `bool` | `False` | Show cumulative quarterly data instead of single-quarter |

**Columns:** 決算期, 四半期, 売上高, 売上高前年比(%), 営業利益, 営業利益前年比(%), 経常利益, 経常利益前年比(%), 当期利益, 当期利益前年比(%), EPS

#### `cash_flow(code, *, live=False) -> DataFrame`

キャッシュフロー推移 -- Cash flow statement.

**Columns:** 決算期, 営業CF, 投資CF, 財務CF, フリーCF, 現金同等物

#### `balance_sheet(code, *, live=False) -> DataFrame`

貸借対照表 -- Balance sheet.

**Columns:** 決算期, 総資産, 流動資産, 現金, 売上債権, 棚卸資産, 固定資産, 有形固定資産, 無形固定資産, 投資その他, 負債合計, 流動負債, 仕入債務, 固定負債, 純資産, 自己資本

#### `employees(code, *, live=False) -> DataFrame`

従業員数・1人当り業績 -- Headcount and per-employee performance.

**Columns:** 決算期, 従業員数, 売上高/人, 営業利益/人, 経常利益/人, 当期利益/人

#### `segments(code, *, live=False) -> DataFrame`

セグメント業績 -- Business segment breakdown.

**Columns:** 決算期, セグメント, 売上高, 売上高前期比(%), 利益, 利益前期比(%), 利益率(%)

#### `dividends(code, *, live=False) -> DataFrame`

配当・株主還元 -- Dividend per share history.

**Columns:** 決算期, 1株配当(円)

---

### HTML-Backed Methods

These methods scrape HTML pages. They always fetch fresh data (no caching) because the server sends no-cache headers.

All HTML methods accept:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `code` | `str` | *(required)* | Stock code (e.g., `"7203"`) |

#### `summary(code) -> DataFrame`

銘柄概要 -- Stock summary from the page header (name, price, market, sector).

#### `company_info(code) -> DataFrame`

企業情報 -- Company profile and description.

#### `karte(code) -> DataFrame`

銘柄カルテ -- Stock health summary across 6 dimensions.

**Columns:** 項目, 値, サブ項目, サブ値

Dimensions: long-term trend, short-term trend, dividend, financial health, valuation, analyst rating.

#### `analyst(code) -> DataFrame`

アナリスト予想 -- Analyst consensus estimates.

#### `valuation(code) -> DataFrame`

株価指標 -- Valuation metrics (PER, PBR, EV/EBITDA).

---

### Cache Management

#### `clear_cache(code: str | None = None) -> None`

Clear cached data. Only available when `cache=True` was set in the constructor.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `code` | `str \| None` | `None` | Stock code to clear. If `None`, clears entire cache |

---

## list_stocks

```python
from pymonex import list_stocks
```

```python
list_stocks(*, refresh: bool = False) -> pd.DataFrame
```

Get all actively traded domestic equities from the JPX (Japan Exchange Group) master file.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `refresh` | `bool` | `False` | Force re-download of master data (otherwise cached for 7 days) |

**Returns:** DataFrame with columns: コード, 銘柄名, 市場区分, 33業種区分, 17業種区分, 規模区分

!!! note
    This function does **not** require Monex authentication. It downloads public data from JPX.
