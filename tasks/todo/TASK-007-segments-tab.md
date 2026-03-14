# TASK-007: セグメント・海外 Tab

**Status**: todo
**Priority**: medium

## Description
Implement data fetching, parsing, DataFrame API, and CLI for the segment/overseas tab. Primarily JSONP-based (4 endpoints).

## Acceptance Criteria
- [ ] Fetch and parse segment_fy, segment_4q, seg_sales_pct, foreign_sales JSONP
- [ ] SegmentData Pydantic models populated
- [ ] `scouter.segments("7203")` → segment breakdown DataFrame
- [ ] `pymonex segments 7203` — Rich table output
- [ ] Foreign sales composition data included

## Notes
- JSONP endpoints: seg_sales_pct, segment_fy, segment_4q, foreign_sales
- seg_sales_pct uses direct URL-to-class pattern (may differ in response format)
