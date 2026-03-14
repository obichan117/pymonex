# pymonex

[![PyPI version](https://badge.fury.io/py/pymonex.svg)](https://pypi.org/project/pymonex/)
[![Python versions](https://img.shields.io/pypi/pyversions/pymonex.svg)](https://pypi.org/project/pymonex/)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](https://opensource.org/licenses/MIT)
[![Docs](https://img.shields.io/badge/docs-mkdocs-blue)](https://obichan117.github.io/pymonex/)
[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/obichan117/pymonex/blob/main/examples/quickstart.ipynb)

Python library & CLI for **Monex 銘柄スカウター** (Monex Stock Scouter) data access.

pymonex provides programmatic access to the financial data available in Monex Securities' Stock Scouter tool, returning data as pandas DataFrames or formatted Rich tables in the terminal.

## Architecture

The project is a monorepo with two packages:

| Package | Role |
|---------|------|
| **pymonex-core** | Low-level: authentication, HTTP client, HTML/JSONP parsers, Pydantic models |
| **pymonex** | High-level: pandas DataFrames, Typer CLI with Rich tables |

`pymonex` depends on `pymonex-core`. Users only need to install `pymonex`.

## Installation

```bash
pip install pymonex
```

## Requirements

- Python 3.11+
- A Monex Securities account with passkey authentication enabled

## Quick Example

```python
from pymonex import Scouter

s = Scouter()
s.login()  # Opens browser for passkey authentication

# Annual financials for Toyota (7203)
df = s.financials("7203")
print(df)

# Quarterly results
df = s.quarterly("7203")

# Stock health karte
df = s.karte("7203")

# Segment breakdown
df = s.segments("7203")
```

## CLI Quick Start

```bash
# Login (opens browser)
pymonex login

# View annual financials
pymonex financials 7203

# View quarterly data
pymonex financials 7203 --quarterly

# View segment breakdown
pymonex segments 7203

# Enable caching
pymonex --cache financials 7203
```

## Features

- **Annual & quarterly financials** with year-over-year comparisons
- **Balance sheet** and **cash flow** data
- **Segment breakdown** by business division
- **Dividend history**
- **Stock health karte** (analyst ratings, trends, valuation)
- **Analyst consensus** estimates
- **Valuation metrics** (PER, PBR, EV/EBITDA)
- **JPX master list** of all listed domestic equities
- **ETag-based SQLite caching** for efficient repeated access
- **CLI with Rich tables** mirroring the website layout
