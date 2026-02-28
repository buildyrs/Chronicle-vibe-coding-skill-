# Raw Changes — Fix Pagination Off-by-One Bug
**Date:** 2025-01-14
**Branch:** fix/pagination

## Files Changed

### src/utils/paginate.js
- **Source:** MODIFIED
- **Lines:** +2 / -2
- **What changed:**
  - Line 12: `const offset = page * limit;` → `const offset = (page - 1) * limit;`
  - Line 15: `const totalPages = Math.floor(total / limit);` → `const totalPages = Math.ceil(total / limit);`

### tests/utils/paginate.test.js
- **Source:** UNTRACKED (new file)
- **Lines:** NEW FILE — 45 lines
- **What it does:** 8 test cases: page 1 returns first N items, page 2 starts at correct offset, last page with partial results, empty dataset, single item, limit larger than total, page beyond total returns empty, zero-based vs one-based verification.

### src/components/Pagination.jsx
- **Source:** MODIFIED
- **Lines:** +3 / -3
- **What changed:**
  - Line 8: `<span>Page {currentPage} of {totalPages}</span>` → `<span>Page {currentPage + 1} of {totalPages}</span>` (removed, was wrong)
  - Actually fixed: the parent was passing 0-indexed page, component now displays `page + 1`
