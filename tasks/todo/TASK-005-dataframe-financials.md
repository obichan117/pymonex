# TASK-005: DataFrame API — 企業分析 Tab

**Status**: todo
**Priority**: high

## Description
Implement high-level Scouter methods that return DataFrames for the 企業分析 tab data. DataFrames should mirror the website table layout (Japanese column headers, same grouping, same order).

## Acceptance Criteria
- [ ] `scouter.financials("7203")` → annual financials DataFrame
- [ ] `scouter.quarterly("7203")` → quarterly (3-month) DataFrame
- [ ] `scouter.quarterly("7203", cumulative=True)` → cumulative DataFrame
- [ ] `scouter.cash_flow("7203")` → cash flow DataFrame
- [ ] `scouter.balance_sheet("7203")` → balance sheet DataFrame
- [ ] `scouter.employees("7203")` → employee data DataFrame
- [ ] `scouter.karte("7203")` → 銘柄カルテ DataFrame
- [ ] `scouter.company_info("7203")` → company info DataFrame
- [ ] Column headers match website (Japanese)
- [ ] Number formatting matches website where appropriate

## Notes
- Depends on TASK-003 (HTML parsers)
- pymonex translates pymonex-core Pydantic models → DataFrames
- Layout should feel familiar to 銘柄スカウター users
