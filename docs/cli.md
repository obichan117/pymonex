# CLI Reference

pymonex provides a command-line interface built with Typer and Rich, outputting formatted tables that mirror the Monex Stock Scouter website layout.

## Global Options

```
pymonex [OPTIONS] COMMAND [ARGS]
```

| Option | Description |
|--------|-------------|
| `--cache` | Enable ETag-based SQLite caching |
| `--help` | Show help and exit |

---

## Commands

### `login`

Open a browser for Monex passkey authentication. Session cookies are saved for subsequent commands.

```bash
pymonex login
pymonex login --headless
```

| Option | Default | Description |
|--------|---------|-------------|
| `--headless` | `False` | Run browser in headless mode |

---

### `financials`

通期/四半期業績推移 -- Display annual or quarterly financial performance.

```bash
pymonex financials CODE
pymonex financials CODE --quarterly
pymonex financials CODE --quarterly --cumulative
```

| Argument/Option | Description |
|-----------------|-------------|
| `CODE` | Stock code (e.g., `7203`) |
| `--quarterly`, `-q` | Show quarterly data instead of annual |
| `--cumulative`, `-c` | Show cumulative quarterly data (requires `--quarterly`) |

**Examples:**

```bash
# Annual financials for Toyota
pymonex financials 7203

# Quarterly financials
pymonex financials 7203 -q

# Cumulative quarterly financials
pymonex financials 7203 -q -c

# With caching enabled
pymonex --cache financials 7203
```

---

### `segments`

セグメント業績 -- Display business segment breakdown.

```bash
pymonex segments CODE
```

| Argument | Description |
|----------|-------------|
| `CODE` | Stock code |

---

### `dividends`

配当・株主還元 -- Display dividend per share history.

```bash
pymonex dividends CODE
```

| Argument | Description |
|----------|-------------|
| `CODE` | Stock code |

---

### `analyst`

アナリスト予想 -- Display analyst consensus estimates.

```bash
pymonex analyst CODE
```

| Argument | Description |
|----------|-------------|
| `CODE` | Stock code |

---

### `valuation`

株価指標 -- Display valuation metrics (PER, PBR, EV/EBITDA).

```bash
pymonex valuation CODE
```

| Argument | Description |
|----------|-------------|
| `CODE` | Stock code |

---

### `karte`

銘柄カルテ -- Display stock health summary across 6 dimensions.

```bash
pymonex karte CODE
```

| Argument | Description |
|----------|-------------|
| `CODE` | Stock code |

---

## Usage Patterns

### Caching

The `--cache` flag is a global option that must come **before** the command:

```bash
# Correct
pymonex --cache financials 7203

# Wrong (will not work)
pymonex financials 7203 --cache
```

### Session Management

All data commands require an active session. If your session has expired, you will see:

```
Not logged in. Run pymonex login first.
```

Run `pymonex login` to re-authenticate.
