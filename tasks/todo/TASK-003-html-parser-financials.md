# TASK-003: HTML Parser — 企業分析 Page (Financials)

**Status**: todo
**Priority**: high

## Description
Implement HTML parsers for the 企業分析 (report_zaimu) page. This is the biggest page with the most embedded data. Parse all server-side rendered HTML tables into Pydantic models.

## Acceptance Criteria
- [ ] Parse 企業情報 → CompanyInfo model
- [ ] Parse 銘柄カルテ → Karte model
- [ ] Parse 通期業績推移 → list[AnnualFinancials]
- [ ] Parse 四半期業績推移 (3か月) → list[QuarterlyFinancials]
- [ ] Parse 四半期業績推移 (累積) → list[QuarterlyFinancials]
- [ ] Parse キャッシュフロー推移 → list[CashFlow]
- [ ] Parse 貸借対照表 → list[BalanceSheetRow]
- [ ] Parse 有利子負債 → list[DebtMetrics]
- [ ] Parse 従業員数・1人当り業績 → list[EmployeeData]
- [ ] Parse 今期進捗状況 tables
- [ ] Parse StockSummary from inline JSON
- [ ] Unit tests with saved HTML fixture (save a real page)

## Notes
- Save a real HTML page as fixture first (requires auth)
- Tables have Japanese headers — map them carefully
- Some cells have sub-values (e.g., "5,020,000(-21.7%)")
- Need to handle missing data (ー, -, blank cells)
- Numbers use Japanese formatting (commas, 円 suffix, % suffix)
