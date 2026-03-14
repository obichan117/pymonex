# Getting Started

## Installation

```bash
pip install pymonex
```

This installs both `pymonex` and its dependency `pymonex-core`.

## Authentication

pymonex accesses Monex Securities' Stock Scouter, which requires authentication. The login flow uses Playwright to open a browser window where you complete passkey authentication manually.

### First Login

```python
from pymonex import Scouter

s = Scouter()
s.login()  # Opens a browser window
```

This will:

1. Open a Chromium browser window
2. Navigate to the Monex login page
3. Wait for you to complete passkey authentication
4. Save session cookies to `~/.cache/pymonex/cookies.json`

### Session Restoration

After the first login, sessions can be restored without opening a browser:

```python
s = Scouter()
if s.restore_session():
    print("Session restored!")
else:
    s.login()  # Re-authenticate if session expired
```

The `Scouter` class also auto-restores sessions when you call any data method, so in practice you can often skip the explicit `restore_session()` call.

!!! note
    Session cookies expire after a period of inactivity. If your session has expired, you will need to call `login()` again.

## Basic Usage

### Fetching Financial Data

```python
from pymonex import Scouter

s = Scouter()
s.login()

# Annual financials (通期業績推移)
df = s.financials("7203")
print(df)
```

Output columns use Japanese labels matching the website:

| 決算期 | 売上高 | 営業利益 | 経常利益 | 当期利益 | EPS | BPS |
|--------|--------|----------|----------|----------|-----|-----|
| 2024/03 | ... | ... | ... | ... | ... | ... |

### Quarterly Data

```python
# Single-quarter results (四半期業績推移)
df = s.quarterly("7203")

# Cumulative quarterly results
df = s.quarterly("7203", cumulative=True)
```

### Stock Health Karte

```python
# 銘柄カルテ — ratings across 6 dimensions
df = s.karte("7203")
```

Returns a summary table with trend analysis, dividend rating, financial health, valuation, and analyst consensus.

### Balance Sheet & Cash Flow

```python
df = s.balance_sheet("7203")
df = s.cash_flow("7203")
```

### Segments & Dividends

```python
df = s.segments("7203")
df = s.dividends("7203")
```

### Company Info & Valuation

```python
df = s.company_info("7203")
df = s.valuation("7203")
df = s.analyst("7203")
```

## Using Cache

Enable ETag-based SQLite caching to avoid redundant downloads. Cached data is validated against the server using conditional requests (HTTP 304 Not Modified).

```python
s = Scouter(cache=True)
s.login()

# First call fetches from network and stores in cache
df = s.financials("7203")

# Second call uses cache, validates via ETag
df = s.financials("7203")

# Force fresh fetch, bypassing cache
df = s.financials("7203", live=True)

# Clear cache for a specific stock
s.clear_cache("7203")

# Clear entire cache
s.clear_cache()
```

!!! tip
    Caching applies to JSONP-backed methods (financials, quarterly, balance_sheet, cash_flow, employees, segments, dividends). HTML-backed methods (summary, karte, analyst, valuation, company_info) always fetch fresh data because the server sends no-cache headers.

### Custom Cache Path

```python
from pathlib import Path

s = Scouter(cache=True, cache_path=Path("./my_cache.db"))
```

## JPX Master List

Get a DataFrame of all actively traded domestic equities from the JPX (Japan Exchange Group) master file:

```python
from pymonex import list_stocks

df = list_stocks()
print(df.head())
```

| コード | 銘柄名 | 市場区分 | 33業種区分 | 17業種区分 | 規模区分 |
|--------|--------|----------|------------|------------|----------|
| 1301 | 極洋 | プライム | 水産・農林業 | 食品 | TOPIX Small 2 |

This data is cached locally for 7 days. Force refresh with:

```python
df = list_stocks(refresh=True)
```

!!! note
    `list_stocks()` does not require Monex authentication. It downloads public data directly from JPX.

## CLI Usage

The CLI provides the same functionality with Rich-formatted table output:

```bash
# Login
pymonex login

# Financials
pymonex financials 7203
pymonex financials 7203 --quarterly
pymonex financials 7203 --quarterly --cumulative

# Other data
pymonex segments 7203
pymonex dividends 7203
pymonex karte 7203
pymonex analyst 7203
pymonex valuation 7203

# With caching
pymonex --cache financials 7203
```

See the [CLI Reference](cli.md) for full details.
