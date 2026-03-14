# TASK-002: Auth Flow End-to-End Testing

**Status**: todo
**Priority**: high

## Description
Test the Playwright auth flow with a real Monex account. Verify cookie capture, persistence, reuse, and validation. Setup passkey-only login on the Monex account side.

## Acceptance Criteria
- [ ] `ScouterAuth.login()` opens browser, waits for passkey, captures cookies
- [ ] Cookies saved to `~/.pymonex/cookies.json`
- [ ] `ScouterAuth.load_cookies()` restores session
- [ ] `ScouterAuth.validate_cookies()` correctly detects expired sessions
- [ ] SSO redirect to 銘柄スカウター works (cookies include PHPSESSID, C_HC, USER_ID)
- [ ] `pymonex login` CLI command works end-to-end

## Notes
- Login URL: `mst.monex.co.jp` → SSO → `monex.ifis.co.jp`
- User needs to configure passkey-only login on Monex side first
- Playwright needs `headless=False` for passkey input
