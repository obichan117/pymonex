"""JSONP response parser."""

from __future__ import annotations

import json
import re
from typing import Any

_JSONP_RE = re.compile(r"^[a-zA-Z0-9_]+\((.+)\);?\s*$", re.DOTALL)


def parse_jsonp_response(text: str) -> dict[str, Any]:
    """Strip JSONP callback wrapper and parse as JSON.

    Handles both pure JSON and JSONP-wrapped responses.
    """
    stripped = text.strip()

    match = _JSONP_RE.match(stripped)
    if match:
        return json.loads(match.group(1))

    return json.loads(stripped)
