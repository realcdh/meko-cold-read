"""Minimal Meko MCP client (stateless streamable HTTP, JSON responses)."""
import json
import os
import threading
import urllib.request

MEKO_URL = os.environ.get("MEKO_URL", "http://127.0.0.1:7791")
_DATA_DIR = os.path.expanduser(os.environ.get("MEKO_DATA_DIR", "~/.local/meko-home"))
_lock = threading.Lock()
_id = 0


def _token():
    tok = os.environ.get("MEKO_TOKEN")
    if tok:
        return tok.strip()
    for name in ("client.token", "run/admin.token"):
        path = os.path.join(_DATA_DIR, name)
        if os.path.exists(path):
            return open(path).read().strip()
    raise RuntimeError("No Meko token: set MEKO_TOKEN or run `meko token`")


class MekoError(RuntimeError):
    pass


def call(tool, **arguments):
    """Call one Meko MCP tool and return its parsed JSON reply."""
    global _id
    with _lock:
        _id += 1
        rid = _id
    body = {"jsonrpc": "2.0", "id": rid, "method": "tools/call",
            "params": {"name": tool, "arguments": arguments}}
    req = urllib.request.Request(
        MEKO_URL + "/mcp", data=json.dumps(body).encode(),
        headers={"Authorization": "Bearer " + _token(),
                 "Content-Type": "application/json",
                 "Accept": "application/json, text/event-stream"})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                reply = json.load(r)
            break
        except Exception:
            if attempt == 3:
                raise
            import time
            time.sleep(1 + attempt * 2)
    if "error" in reply:
        raise MekoError(f"{tool}: {reply['error']}")
    text = reply["result"]["content"][0]["text"]
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        raise MekoError(f"{tool}: {text}")
    if isinstance(data, dict) and data.get("error"):
        raise MekoError(f"{tool}: {data['error']} {data.get('detail', '')}")
    return data


def rest(path, method="GET", body=None):
    req = urllib.request.Request(
        MEKO_URL + "/api/v1" + path, method=method,
        data=None if body is None else json.dumps(body).encode(),
        headers={"Authorization": "Bearer " + _token(), "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.load(r)
