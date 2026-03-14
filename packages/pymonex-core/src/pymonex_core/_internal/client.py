"""HTTP client for fetching data from Monex 銘柄スカウター."""

from __future__ import annotations

import re
from typing import Any

import httpx
from bs4 import BeautifulSoup

_SCOUTER_BASE = "https://monex.ifis.co.jp"
_JSON_BASE = "https://img-sec.ifis.co.jp"

_JSONP_WRAPPER_RE = re.compile(r"^[a-zA-Z0-9_]+\((.+)\);?\s*$", re.DOTALL)


class ScouterClient:
    """Low-level client for fetching data from 銘柄スカウター.

    Usage::

        from pymonex_core import ScouterAuth, ScouterClient

        auth = ScouterAuth()
        auth.login()

        client = ScouterClient(auth.cookies)
        html = client.fetch_page("report_zaimu", "7203")
        data = client.fetch_json("zaimu_fy_all", "7203")
    """

    def __init__(self, cookies: dict[str, str]) -> None:
        self._http = httpx.Client(
            cookies=cookies,
            headers={
                "Referer": f"{_SCOUTER_BASE}/",
                "User-Agent": (
                    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) "
                    "Chrome/131.0.0.0 Safari/537.36"
                ),
            },
            follow_redirects=True,
            timeout=30,
        )

    def close(self) -> None:
        self._http.close()

    def __enter__(self) -> ScouterClient:
        return self

    def __exit__(self, *args: Any) -> None:
        self.close()

    # ── HTML pages ──────────────────────────────────────────────

    def fetch_page(self, sa: str, bcode: str) -> BeautifulSoup:
        """Fetch an HTML page from 銘柄スカウター.

        Args:
            sa: The page action (e.g., "report_zaimu", "report_chart").
            bcode: Stock code (e.g., "7203").

        Returns:
            Parsed BeautifulSoup document.
        """
        resp = self._http.get(
            f"{_SCOUTER_BASE}/index.php",
            params={"sa": sa, "bcode": bcode},
        )
        resp.raise_for_status()
        return BeautifulSoup(resp.text, "lxml")

    def search(self, query: str) -> BeautifulSoup:
        """Search for stocks by name or code.

        Args:
            query: Stock name or code (e.g., "トヨタ" or "7203").

        Returns:
            Parsed BeautifulSoup document.
        """
        resp = self._http.get(
            f"{_SCOUTER_BASE}/index.php",
            params={"sa": "find", "ta": "e", "wd": query, "x": "0", "y": "0"},
        )
        resp.raise_for_status()
        return BeautifulSoup(resp.text, "lxml")

    # ── JSONP endpoints ─────────────────────────────────────────

    def fetch_json(self, data_type: str, code: str, *, realtime: bool = False) -> dict[str, Any]:
        """Fetch data from a JSONP endpoint.

        Args:
            data_type: Endpoint name (e.g., "zaimu_fy_all", "stock_price").
            code: Stock code (e.g., "7203").
            realtime: If True, use graph_rt/ base instead of graph/.

        Returns:
            Parsed JSON data.
        """
        base = "graph_rt" if realtime else "graph"
        url = f"{_JSON_BASE}/{base}/{data_type}/{code}.json"

        resp = self._http.get(url)
        resp.raise_for_status()

        return self._strip_jsonp(resp.text)

    @staticmethod
    def _strip_jsonp(text: str) -> dict[str, Any]:
        """Strip JSONP callback wrapper and parse JSON."""
        import json

        match = _JSONP_WRAPPER_RE.match(text.strip())
        if match:
            return json.loads(match.group(1))

        return json.loads(text)
