# TASK-006: CLI — 企業分析 Commands with Rich Tables

**Status**: todo
**Priority**: high

## Description
Implement CLI commands for 企業分析 tab with Rich table output that mirrors the 銘柄スカウター web view.

## Acceptance Criteria
- [ ] `pymonex financials 7203` — Rich table matching website annual view
- [ ] `pymonex financials 7203 -q` — quarterly view
- [ ] `pymonex financials 7203 -q -c` — cumulative quarterly view
- [ ] `pymonex karte 7203` — 銘柄カルテ summary
- [ ] Proper number formatting (commas, %, 円, 倍)
- [ ] Color coding for positive/negative changes (green/red)
- [ ] Handle terminal width gracefully (wide tables)

## Notes
- Depends on TASK-005 (DataFrame API)
- Match website groupings and section headers
- Consider `--format json` flag for machine-readable output
