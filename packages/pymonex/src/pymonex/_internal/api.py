"""High-level API returning pandas DataFrames."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
from pymonex_core import ScouterAuth, ScouterClient


class Scouter:
    """High-level interface to Monex 銘柄スカウター.

    Usage::

        from pymonex import Scouter

        s = Scouter()
        s.login()  # Opens browser for passkey auth

        df = s.financials("7203")
        df = s.quarterly("7203")
        df = s.segments("7203")
        df = s.dividends("7203")
    """

    def __init__(self, cookie_path: Path | None = None) -> None:
        kwargs = {"cookie_path": cookie_path} if cookie_path else {}
        self._auth = ScouterAuth(**kwargs)
        self._client: ScouterClient | None = None

    def login(self, *, headless: bool = False) -> None:
        """Open browser for manual passkey authentication."""
        self._auth.login(headless=headless)
        self._client = ScouterClient(self._auth.cookies)

    def restore_session(self) -> bool:
        """Try to restore a previous session from saved cookies.

        Returns:
            True if session was restored and is valid.
        """
        if self._auth.load_cookies() and self._auth.validate_cookies():
            self._client = ScouterClient(self._auth.cookies)
            return True
        return False

    @property
    def _c(self) -> ScouterClient:
        if self._client is None:
            if not self.restore_session():
                raise RuntimeError("Not authenticated. Call login() first or restore_session().")
        return self._client

    def financials(self, code: str) -> pd.DataFrame:
        """通期業績推移 — Annual financials matching the website table layout."""
        raise NotImplementedError("TODO")

    def quarterly(self, code: str, *, cumulative: bool = False) -> pd.DataFrame:
        """四半期業績推移 — Quarterly financials."""
        raise NotImplementedError("TODO")

    def cash_flow(self, code: str) -> pd.DataFrame:
        """キャッシュフロー推移."""
        raise NotImplementedError("TODO")

    def balance_sheet(self, code: str) -> pd.DataFrame:
        """貸借対照表."""
        raise NotImplementedError("TODO")

    def segments(self, code: str) -> pd.DataFrame:
        """セグメント業績."""
        raise NotImplementedError("TODO")

    def dividends(self, code: str) -> pd.DataFrame:
        """配当・株主還元."""
        raise NotImplementedError("TODO")

    def analyst(self, code: str) -> pd.DataFrame:
        """アナリスト予想."""
        raise NotImplementedError("TODO")

    def valuation(self, code: str) -> pd.DataFrame:
        """株価指標."""
        raise NotImplementedError("TODO")

    def karte(self, code: str) -> pd.DataFrame:
        """銘柄カルテ — stock health summary."""
        raise NotImplementedError("TODO")

    def company_info(self, code: str) -> pd.DataFrame:
        """企業情報."""
        raise NotImplementedError("TODO")

    def employees(self, code: str) -> pd.DataFrame:
        """従業員数・1人当り業績."""
        raise NotImplementedError("TODO")

    def close(self) -> None:
        if self._client:
            self._client.close()
            self._client = None
