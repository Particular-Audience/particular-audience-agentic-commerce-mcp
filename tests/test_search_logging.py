#!/usr/bin/env python3
"""Live search info logs are status, item count, and latency."""

from __future__ import annotations

import asyncio
import os
import unittest

os.environ.pop("ATS_MCP_DEMO", None)
os.environ["LOG_LEVEL"] = "INFO"
os.environ["AUTH_ENDPOINT"] = "http://auth.test/token"
os.environ["SEARCH_API_ENDPOINT"] = "http://search.test/v1"
os.environ["CLIENT_ID"] = "site-1"
os.environ["CLIENT_SHORTCODE"] = "sc"
os.environ["CLIENT_SECRET"] = "sek"

import mcp_search_server  # noqa: E402


class _Resp:
    def __init__(self, status: int, body: dict) -> None:
        self.status_code = status
        self._body = body

    def raise_for_status(self) -> None:
        return None

    def json(self) -> dict:
        return self._body


class SearchLogging(unittest.TestCase):
    def test_info_log_omits_request_and_payload(self) -> None:
        timeouts: list[int] = []

        def fake_post(url, data=None, json=None, headers=None, timeout=None):  # noqa: A002
            timeouts.append(timeout)
            if url == "http://auth.test/token":
                return _Resp(200, {"access_token": "tok", "expires_in": 3600})
            return _Resp(
                200,
                {
                    "payload": {
                        "result": [{"title": "SECRET-PAYLOAD-XYZ"}],
                        "total_results": 1,
                    }
                },
            )

        original = mcp_search_server.requests.post
        mcp_search_server.requests.post = fake_post
        mcp_search_server.token_cache.clear()
        try:
            with self.assertLogs("mcp_search_server", level="INFO") as captured:
                result = asyncio.run(
                    mcp_search_server.perform_search("needle-query-value", size=5)
                )
        finally:
            mcp_search_server.requests.post = original

        self.assertEqual(result.results[0]["title"], "SECRET-PAYLOAD-XYZ")
        self.assertEqual(timeouts, [10, 15])
        text = "\n".join(captured.output)
        self.assertIn("status=200", text)
        self.assertIn("items=1", text)
        self.assertIn("latency_ms=", text)
        self.assertNotIn("SECRET-PAYLOAD-XYZ", text)
        self.assertNotIn("needle-query-value", text)
        self.assertNotIn("sek", text)


if __name__ == "__main__":
    unittest.main()
