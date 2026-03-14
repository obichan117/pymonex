# TASK-014: Search Command

**Status**: todo
**Priority**: low

## Description
Implement stock search via autocomplete API and search page.

## Acceptance Criteria
- [ ] `pymonex search トヨタ` → table of matching stocks with codes
- [ ] Uses `/index.php?sa=autoComplete` endpoint
- [ ] Fallback to HTML search page if needed
- [ ] Show basic info (code, name, sector, market)

## Notes
- Autocomplete endpoint: `/index.php?sa=autoComplete&wd={query}&limit={n}`
- Returns JSON directly (not JSONP)
- Requires session cookies
