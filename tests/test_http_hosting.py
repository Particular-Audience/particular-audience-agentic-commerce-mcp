#!/usr/bin/env python3
"""HTTP hosting: /healthz, bearer bypass, and stateless streamable HTTP."""

from __future__ import annotations

import json
import os
import socket
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path

os.environ["ATS_MCP_DEMO"] = "1"

from mcp_search_server import mcp_server  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
SERVER_FILE = ROOT / "mcp_search_server.py"
INIT = {
    "jsonrpc": "2.0",
    "id": 1,
    "method": "initialize",
    "params": {
        "protocolVersion": "2025-06-18",
        "capabilities": {},
        "clientInfo": {"name": "hosting-test", "version": "0"},
    },
}


def _env(**overrides: str) -> dict[str, str]:
    env: dict[str, str] = {}
    for key in ("PATH", "HOME", "LANG", "LC_ALL"):
        value = os.environ.get(key)
        if value:
            env[key] = value
    env["PYTHONUNBUFFERED"] = "1"
    env["ATS_MCP_DEMO"] = "1"
    env.update(overrides)
    return env


def _free_port() -> int:
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        return probe.getsockname()[1]


def _wait_health(port: int, proc: subprocess.Popen) -> None:
    deadline = time.time() + 20
    url = f"http://127.0.0.1:{port}/healthz"
    while time.time() < deadline:
        if proc.poll() is not None:
            err = proc.stderr.read() if proc.stderr else ""
            raise AssertionError(f"server exited {proc.returncode}: {err}")
        try:
            with urllib.request.urlopen(url, timeout=0.5) as resp:
                body = json.loads(resp.read().decode())
                if resp.status == 200 and body.get("status") == "ok":
                    return
        except OSError:
            time.sleep(0.2)
    raise AssertionError(f"GET /healthz did not return 200 on {port}")


def _post_mcp(port: int, session_id: str, token: str | None = None) -> tuple[int, bytes]:
    req = urllib.request.Request(
        f"http://127.0.0.1:{port}/mcp",
        data=json.dumps(INIT).encode(),
        method="POST",
        headers={
            "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream",
            "mcp-session-id": session_id,
        },
    )
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    try:
        with urllib.request.urlopen(req, timeout=5) as resp:
            return resp.status, resp.read(4096)
    except urllib.error.HTTPError as exc:
        return exc.code, exc.read(4096)


def _start(port: int, transport: str, **overrides: str) -> subprocess.Popen:
    env = _env(
        MCP_TRANSPORT=transport,
        HOST="127.0.0.1",
        PORT=str(port),
        **overrides,
    )
    return subprocess.Popen(
        [sys.executable, str(SERVER_FILE)],
        cwd=tempfile.mkdtemp(prefix="pa-http-"),
        env=env,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE,
        text=True,
    )


def _stop(proc: subprocess.Popen) -> None:
    proc.terminate()
    try:
        proc.wait(timeout=10)
    except subprocess.TimeoutExpired:
        proc.kill()
        proc.wait(timeout=10)


def main() -> None:
    if mcp_server.settings.stateless_http is not True:
        raise AssertionError("streamable HTTP is not stateless")

    port = _free_port()
    proc = _start(port, "streamable-http")
    try:
        _wait_health(port, proc)
        for session_id in ("not-a-real-session", "another-unknown-session"):
            status, body = _post_mcp(port, session_id)
            if status == 404 or b"Session not found" in body:
                raise AssertionError(
                    f"stateless server rejected session {session_id!r}: {status} {body[:300]!r}"
                )
            if status != 200:
                raise AssertionError(f"initialize status {status}: {body[:300]!r}")
            if b"particular-audience-agentic-commerce" not in body and b"protocolVersion" not in body:
                raise AssertionError(f"initialize body was not a server hello: {body[:300]!r}")
    finally:
        _stop(proc)

    sse_port = _free_port()
    sse = _start(sse_port, "sse")
    try:
        _wait_health(sse_port, sse)
    finally:
        _stop(sse)

    locked = _free_port()
    bearer = _start(locked, "streamable-http", MCP_INBOUND_BEARER_TOKEN="demo-token")
    try:
        _wait_health(locked, bearer)
        status, body = _post_mcp(locked, "ignored-session")
        if status != 401:
            raise AssertionError(f"missing bearer was not rejected: {status} {body[:200]!r}")
        authed, authed_body = _post_mcp(locked, "ignored-session", token="demo-token")
        if authed == 401 or b"Session not found" in authed_body:
            raise AssertionError(f"bearer client was not served statelessly: {authed} {authed_body[:300]!r}")
    finally:
        _stop(bearer)

    print("http hosting ok")


if __name__ == "__main__":
    try:
        main()
    except AssertionError as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        sys.exit(1)
