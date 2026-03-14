"""Tests for JSONP and HTML parsers."""

from pymonex_core._internal.parsers.jsonp import parse_jsonp_response


class TestJsonpParser:
    def test_pure_json(self):
        result = parse_jsonp_response('{"key": "value"}')
        assert result == {"key": "value"}

    def test_jsonp_wrapped(self):
        result = parse_jsonp_response('stock_price7203({"close": 3370})')
        assert result == {"close": 3370}

    def test_jsonp_with_semicolon(self):
        result = parse_jsonp_response('z_fy_all7203({"revenue": 100});')
        assert result == {"revenue": 100}

    def test_jsonp_with_whitespace(self):
        result = parse_jsonp_response('  callback123({"a": 1})  \n')
        assert result == {"a": 1}
