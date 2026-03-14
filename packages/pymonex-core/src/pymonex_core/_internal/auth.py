"""Authentication flow for Monex 銘柄スカウター.

Opens a Playwright browser for manual passkey login, then captures session cookies.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import httpx
from playwright.sync_api import sync_playwright

_DEFAULT_COOKIE_PATH = Path.home() / ".pymonex" / "cookies.json"

_MONEX_LOGIN_URL = (
    "https://mst.monex.co.jp/pc/ITS/login/LoginIDPassword.jsp"
    "?transKbn=2"
    "&url1=/servlet/ITS/info/InfoToolCommonActivate"
    "?encodePrm=5y1xlqqnz87xhs35bqa6lu7dbu37g"
)

_SCOUTER_HOST = "monex.ifis.co.jp"


class ScouterAuth:
    """Handles authentication to Monex 銘柄スカウター.

    Usage::

        auth = ScouterAuth()
        auth.login()  # Opens browser, user completes passkey
        cookies = auth.cookies  # dict of session cookies
    """

    def __init__(self, cookie_path: Path = _DEFAULT_COOKIE_PATH) -> None:
        self._cookie_path = cookie_path
        self._cookies: dict[str, str] = {}

    @property
    def cookies(self) -> dict[str, str]:
        """Session cookies for monex.ifis.co.jp."""
        return self._cookies

    @property
    def is_authenticated(self) -> bool:
        return "PHPSESSID" in self._cookies

    def login(self, *, headless: bool = False) -> None:
        """Open browser for manual passkey login, then capture cookies.

        Args:
            headless: If True, run browser in headless mode. Defaults to False
                      since passkey requires user interaction.
        """
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=headless)
            context = browser.new_context()
            page = context.new_page()

            page.goto(_MONEX_LOGIN_URL)

            # Wait for user to complete login and get redirected to scouter
            page.wait_for_url(f"https://{_SCOUTER_HOST}/**", timeout=300_000)

            # Extract cookies for the scouter domain
            all_cookies = context.cookies()
            self._cookies = {
                c["name"]: c["value"]
                for c in all_cookies
                if _SCOUTER_HOST in c.get("domain", "")
            }

            browser.close()

        self._save_cookies()

    def load_cookies(self) -> bool:
        """Load previously saved cookies from disk.

        Returns:
            True if cookies were loaded and appear valid.
        """
        if not self._cookie_path.exists():
            return False

        with open(self._cookie_path) as f:
            self._cookies = json.load(f)

        return self.is_authenticated

    def validate_cookies(self) -> bool:
        """Check if stored cookies are still valid by making a test request."""
        if not self.is_authenticated:
            return False

        try:
            resp = httpx.get(
                f"https://{_SCOUTER_HOST}/index.php?sa=top",
                cookies=self._cookies,
                follow_redirects=True,
                timeout=10,
            )
            return "エラー" not in resp.text[:500]
        except httpx.HTTPError:
            return False

    def _save_cookies(self) -> None:
        self._cookie_path.parent.mkdir(parents=True, exist_ok=True)
        with open(self._cookie_path, "w") as f:
            json.dump(self._cookies, f)
