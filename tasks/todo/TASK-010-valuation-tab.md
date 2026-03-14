# TASK-010: 株価指標 Tab

**Status**: todo
**Priority**: medium

## Description
Implement valuation metrics tab. PER/PBR/dividend yield + EV/EBITDA.

## Acceptance Criteria
- [ ] Fetch and parse stock_index and stock_chart_eveb JSONP endpoints
- [ ] ValuationMetrics Pydantic model populated
- [ ] `scouter.valuation("7203")` → valuation DataFrame
- [ ] `pymonex valuation 7203` — Rich table output
- [ ] Historical PER/PBR bands and EV/EBITDA trends

## Notes
- stock_index feeds 4 chart classes
- eveb has nested graph/table structure with est/act variants
- eveb callback uses shortened name: `eveb{code}`
