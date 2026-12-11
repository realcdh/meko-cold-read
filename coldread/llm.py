"""Claude Messages API over plain HTTP, with measured token usage."""
import json
import os
import time
import urllib.request

MODEL = os.environ.get("COLDREAD_MODEL", "claude-haiku-5-5")
PRICE_IN, PRICE_OUT = 0.10, 0.50  # USD per million tokens, Claude Haiku 5.5 (prompts <= 100K)


def complete(system, user, max_tokens=900):
    """Return (text, usage dict with input/output tokens and latency_ms)."""
    body = {"model": MODEL, "max_tokens": max_tokens, "system": system,
            "thinking": {"type": "disabled"},
            "messages": [{"role": "user", "content": user}]}
    req = urllib.request.Request(
        "https://api.anthropic.com/v1/messages", data=json.dumps(body).encode(),
        headers={"x-api-key": os.environ["ANTHROPIC_API_KEY"],
                 "anthropic-version": "2023-06-01", "content-type": "application/json"})
    for attempt in range(6):
        t0 = time.time()
        try:
            with urllib.request.urlopen(req, timeout=180) as r:
                reply = json.load(r)
            break
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503, 529) and attempt < 5:
                time.sleep(2 ** attempt + 1)
                continue
            raise RuntimeError(f"Claude API {e.code}: {e.read()[:300]!r}")
        except Exception:
            if attempt == 5:
                raise
            time.sleep(2 ** attempt)
    text = "".join(b.get("text", "") for b in reply["content"] if b["type"] == "text")
    u = reply["usage"]
    return text, {"input_tokens": u["input_tokens"], "output_tokens": u["output_tokens"],
                  "latency_ms": int((time.time() - t0) * 1000)}


def cost(usage_list):
    i = sum(u["input_tokens"] for u in usage_list)
    o = sum(u["output_tokens"] for u in usage_list)
    return (i * PRICE_IN + o * PRICE_OUT) / 1e6


def parse_json(text):
    """Pull the first JSON object out of a model reply."""
    s = text.find("{")
    e = text.rfind("}")
    if s < 0 or e < 0:
        raise ValueError("no JSON in reply: " + text[:200])
    return json.loads(text[s:e + 1])
