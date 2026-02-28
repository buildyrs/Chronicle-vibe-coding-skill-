# Raw Changes — Add User Authentication
**Date:** 2025-01-15
**Branch:** feature/auth

## Change Sources
- Modified: 4 files
- Untracked: 2 files

## Files Changed

### src/middleware/auth.js
- **Source:** UNTRACKED (new file)
- **Lines:** NEW FILE — 45 lines
- **What it does:** Express middleware that validates JWT tokens from the `Authorization` header. Exports `requireAuth` and `optionalAuth` middleware functions. Uses `jsonwebtoken` for verification against `process.env.JWT_SECRET`.

### src/routes/auth.js
- **Source:** UNTRACKED (new file)
- **Lines:** NEW FILE — 82 lines
- **What it does:** Auth routes: `POST /auth/login` (validates credentials, returns JWT), `POST /auth/register` (creates user, hashes password with bcrypt), `POST /auth/refresh` (issues new token from refresh token).

### src/routes/api.js
- **Source:** MODIFIED
- **Lines:** +3 / -1
- **What changed:**
  - Line 4: Added `const { requireAuth } = require('../middleware/auth');`
  - Line 18: Changed `router.get('/profile', getProfile)` → `router.get('/profile', requireAuth, getProfile)`
  - Line 25: Changed `router.put('/settings', updateSettings)` → `router.put('/settings', requireAuth, updateSettings)`

### src/models/User.js
- **Source:** MODIFIED
- **Lines:** +12 / -2
- **What changed:**
  - Added `password` field (String, required, select: false)
  - Added `refreshToken` field (String, optional)
  - Added `pre('save')` hook for bcrypt password hashing (salt rounds: 12)
  - Added `comparePassword` instance method

### prisma/schema.prisma
- **Source:** MODIFIED
- **Lines:** +5 / -0
- **What changed:**
  - Added `password String` to User model
  - Added `refresh_token String?` to User model
  - Added `last_login DateTime?` to User model

### package.json
- **Source:** MODIFIED
- **Lines:** +3 / -1
- **What changed:**
  - Added dependencies: `jsonwebtoken: ^9.0.0`, `bcrypt: ^5.1.0`
