# Fix Pagination Off-by-One Bug
**Date:** 2025-01-14 | **Branch:** fix/pagination | **Impact:** Medium

## What Changed
Fixed an off-by-one error in the pagination utility that caused the first item to be skipped on every page after page 1. The offset was calculated as `page * limit` instead of `(page - 1) * limit`. Also fixed `Math.floor` → `Math.ceil` for total pages calculation, and corrected the frontend page number display.

## Key Decisions
- Added unit tests to prevent regression — 8 edge cases covering all pagination boundaries
- Kept 1-based page numbers in the API (more intuitive for users) but 0-based internally

## Areas Affected
- **Backend**: Fixed offset formula in paginate utility
- **Testing**: Added 8 pagination test cases
- **Frontend**: Fixed page number display (was showing 0-indexed)
