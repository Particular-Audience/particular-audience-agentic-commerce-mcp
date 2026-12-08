#!/usr/bin/env python3
"""The README demo examples are the JSON demo mode returns.

`checked_at` and coupon `expires_at` follow the process clock, so those
timestamp strings are checked for shape and then ignored. Every other field
must match a fresh demo-mode tool call.
"""

from __future__ import annotations

import asyncio
import json
import os
import re
import unittest
from pathlib import Path

os.environ["ATS_MCP_DEMO"] = "1"

from mcp_search_server import mcp_server  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
README = ROOT / "README.md"
SECTION = "## Example responses (demo mode)"
_TIMESTAMP = re.compile(
    r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2})$"
)
_CLOCK_KEYS = {"checked_at", "expires_at"}

SEARCH_ARGUMENTS = {"query": "walking shoes"}
APPROVED_ARGUMENTS = {"product_url": "https://example.com/products/beat-sku"}
NO_OFFER_ARGUMENTS = {"product_url": "https://example.com/products/no-offer-sku"}
COUPON_ARGUMENTS = {
    "product_url": "https://example.com/products/beat-sku",
    "customer_id": "demo-customer",
}


def _text(result) -> str:
    content = result[0] if isinstance(result, tuple) else result
    return content[0].text


def _canonicalize(value):
    if isinstance(value, dict):
        out = {}
        for key, item in value.items():
            if key in _CLOCK_KEYS and isinstance(item, str):
                if _TIMESTAMP.fullmatch(item) is None:
                    raise AssertionError(f"{key} is not an ISO timestamp: {item!r}")
                out[key] = "<timestamp>"
            else:
                out[key] = _canonicalize(item)
        return out
    if isinstance(value, list):
        return [_canonicalize(item) for item in value]
    return value


def _readme_examples(text: str) -> dict[str, object]:
    start = text.find(SECTION)
    if start < 0:
        raise AssertionError(f"README is missing {SECTION!r}")
    rest = text[start + len(SECTION) :]
    nxt = rest.find("\n## ")
    section = rest if nxt < 0 else rest[:nxt]
    blocks: dict[str, object] = {}
    for part in re.split(r"\n### ", section)[1:]:
        title, _, body = part.partition("\n")
        match = re.search(r"```json\n(.*?)```", body, re.S)
        if not match:
            raise AssertionError(f"no json example under {title!r}")
        blocks[title.strip()] = json.loads(match.group(1))
    return blocks


class ReadmeDemoExamples(unittest.TestCase):
    def test_readme_has_registry_owner_marker(self) -> None:
        marker = "<!-- mcp-name: io.github.Particular-Audience/particular-audience-agentic-commerce -->"
        lines = README.read_text(encoding="utf-8").splitlines()
        self.assertIn(marker, lines)

    def test_readme_examples_match_demo_tool_output(self) -> None:
        examples = _readme_examples(README.read_text(encoding="utf-8"))
        expected_titles = [
            "search",
            "check_price_beat approved",
            "check_price_beat no_offer",
            "issue_price_beat_coupon",
        ]
        self.assertEqual(list(examples), expected_titles)

        tools = {tool.name: tool for tool in mcp_server._tool_manager.list_tools()}

        async def run() -> dict[str, object]:
            search = json.loads(_text(await tools["search"].run(SEARCH_ARGUMENTS, convert_result=True)))
            approved = json.loads(
                _text(await tools["check_price_beat"].run(APPROVED_ARGUMENTS, convert_result=True))
            )
            no_offer = json.loads(
                _text(await tools["check_price_beat"].run(NO_OFFER_ARGUMENTS, convert_result=True))
            )
            coupon = json.loads(
                _text(await tools["issue_price_beat_coupon"].run(COUPON_ARGUMENTS, convert_result=True))
            )
            return {
                "search": search,
                "check_price_beat approved": approved,
                "check_price_beat no_offer": no_offer,
                "issue_price_beat_coupon": coupon,
            }

        live = asyncio.run(run())
        for title in expected_titles:
            self.assertEqual(
                _canonicalize(examples[title]),
                _canonicalize(live[title]),
                title,
            )
        self.assertEqual(live["check_price_beat approved"]["offer_state"], "approved")
        self.assertEqual(live["check_price_beat no_offer"]["offer_state"], "no_offer")
        self.assertTrue(live["issue_price_beat_coupon"]["issued"])
        self.assertEqual(live["issue_price_beat_coupon"]["payload"], "DEMO-PB-BEA1")


if __name__ == "__main__":
    unittest.main()
