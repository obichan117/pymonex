# pymonex

Python monorepo for Monex 銘柄スカウター data access.

## Quick Start

```bash
uv sync
uv run pytest --tb=short
uv run pymonex --help
```

## Architecture

**Monorepo with two packages** (uv workspaces):

- **pymonex-core** (`packages/pymonex-core/`) — Low-level: auth, HTTP client, HTML/JSONP parsers, Pydantic models
- **pymonex** (`packages/pymonex/`) — High-level: pandas DataFrames, Typer CLI with Rich tables

`pymonex` depends on `pymonex-core`. Dependency direction: high → low, never reverse.

### Data Flow
1. `ScouterAuth` (Playwright) → manual passkey login → session cookies
2. `ScouterClient` (httpx) → fetch HTML pages + JSONP endpoints
3. Parsers → HTML tables → Pydantic models / JSONP → dict
4. `Scouter` (high-level) → Pydantic → pandas DataFrames
5. CLI → DataFrames → Rich tables (mirroring website layout)

### Key Files
- `packages/pymonex-core/src/pymonex_core/_internal/auth.py` — Login flow
- `packages/pymonex-core/src/pymonex_core/_internal/client.py` — HTTP client
- `packages/pymonex-core/src/pymonex_core/_internal/models.py` — Pydantic models
- `packages/pymonex-core/src/pymonex_core/_internal/parsers/` — HTML + JSONP parsers
- `packages/pymonex-core/src/pymonex_core/_internal/config.py` — Endpoint registry
- `packages/pymonex/src/pymonex/_internal/api.py` — High-level DataFrame API
- `packages/pymonex/src/pymonex/_internal/cli.py` — Typer CLI
- `docs/research/monex_scouter_architecture.md` — Full site reverse-engineering notes

### Data Sources
- **HTML scraping** (`monex.ifis.co.jp`): Table data (financials, BS, CF, ratios). Requires session cookies.
- **JSONP API** (`img-sec.ifis.co.jp/graph/`): Chart data (30+ endpoints). Requires Referer header.

### Design Principles
- CLI output mirrors 銘柄スカウター web page layout (same groupings, column order, Japanese labels)
- pymonex-core models are developer-friendly (normalized, English field names, typed)
- pymonex translates between the two
