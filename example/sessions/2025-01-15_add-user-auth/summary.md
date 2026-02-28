# Add User Authentication
**Date:** 2025-01-15 | **Branch:** feature/auth | **Impact:** High

## What Changed
Added JWT-based authentication to the Express API. New auth middleware protects routes that require login. Registration uses bcrypt for password hashing, and login returns access + refresh tokens. This replaces the previous session-based auth that was causing issues with mobile clients.

## Key Decisions
- Chose JWT over sessions to support stateless API calls from mobile app
- Bcrypt salt rounds set to 12 (balance of security vs performance)
- Refresh tokens stored in DB for revocation support

## Areas Affected
- **Backend**: New auth middleware + routes, protected existing API endpoints
- **Database**: Added password, refresh_token, last_login fields to User model
- **Config**: Added jsonwebtoken and bcrypt dependencies
