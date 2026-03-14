# TASK-011: チャート Tab (Stock Price History)

**Status**: todo
**Priority**: medium

## Description
Implement stock price history data. Single JSONP endpoint.

## Acceptance Criteria
- [ ] Fetch and parse stock_price JSONP endpoint
- [ ] Stock price time series as Pydantic model
- [ ] `scouter.stock_price("7203")` → price history DataFrame
- [ ] OHLCV data with proper datetime index

## Notes
- stock_price endpoint is used by all tabs (common)
- Data includes OHLCV + technical indicator inputs
