# pymonex

[![PyPI version](https://img.shields.io/pypi/v/pymonex)](https://pypi.org/project/pymonex/)
[![Python versions](https://img.shields.io/pypi/pyversions/pymonex)](https://pypi.org/project/pymonex/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Docs](https://img.shields.io/badge/docs-mkdocs-blue)](https://obichan117.github.io/pymonex/)
[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/obichan117/pymonex/blob/main/examples/quickstart.ipynb)

Python library and CLI for [Monex 銘柄スカウター](https://monex.ifis.co.jp/) -- access Japanese stock financials, balance sheets, cash flows, segments, dividends, and more as pandas DataFrames.

## Installation

```bash
pip install pymonex
```

For the low-level client only (no pandas/CLI):

```bash
pip install pymonex-core
```

## Quick Start

```python
from pymonex import Scouter

s = Scouter()
s.login()  # Opens browser for Monex passkey authentication

# Annual financials for Toyota (7203)
df = s.financials("7203")
print(df)

# Quarterly results
df = s.quarterly("7203")

# Balance sheet, cash flow, segments
df = s.balance_sheet("7203")
df = s.cash_flow("7203")
df = s.segments("7203")
```

### With Caching

ETag-based caching backed by SQLite -- avoids redundant downloads:

```python
s = Scouter(cache=True)
s.login()

df = s.financials("7203")              # Cache-first + conditional fetch
df = s.financials("7203", live=True)   # Force fresh data, update cache
```

### CLI

```bash
pymonex login
pymonex financials 7203
pymonex quarterly 7203
pymonex balance-sheet 7203
pymonex cash-flow 7203
pymonex segments 7203
pymonex dividends 7203
```

## Features

- **Annual and quarterly financials** -- revenue, operating profit, EPS, BPS, and more
- **Balance sheets** -- assets, liabilities, equity breakdowns
- **Cash flow statements** -- operating, investing, financing CF and free CF
- **Segment data** -- revenue and profit by business segment
- **Dividends** -- per-share dividend history
- **Employee data** -- headcount and per-employee metrics
- **Stock summary, company info, valuation, analyst estimates**
- **ETag-based caching** -- SQLite-backed, conditional fetches minimize API calls
- **CLI with Rich tables** -- terminal output mirrors the website layout
- **Japanese column labels** -- DataFrames use the same labels as the website

## Architecture

pymonex is a monorepo with two pip-installable packages:

| Package | Role |
|---------|------|
| **pymonex-core** | Low-level: Playwright auth, httpx client, BeautifulSoup/JSONP parsers, Pydantic models |
| **pymonex** | High-level: pandas DataFrames, Typer CLI with Rich tables |

`pymonex` depends on `pymonex-core`. Dependency direction is always high-level to low-level.

### Data Flow

1. `ScouterAuth` (Playwright) -- browser login with passkey
2. `ScouterClient` (httpx) -- fetch HTML pages and JSONP endpoints
3. Parsers -- HTML tables to Pydantic models, JSONP to dicts
4. `Scouter` -- Pydantic models to pandas DataFrames
5. CLI -- DataFrames to Rich tables

## Documentation

- [Full documentation](https://obichan117.github.io/pymonex/)
- [Quickstart notebook (Colab)](https://colab.research.google.com/github/obichan117/pymonex/blob/main/examples/quickstart.ipynb)

## License

MIT
