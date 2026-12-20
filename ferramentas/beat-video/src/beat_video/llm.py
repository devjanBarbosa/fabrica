"""Cliente do Mercury 3 (API da Inception, formato chat/completions)."""
from __future__ import annotations

import copy
import time

import httpx

from .credentials import require_key
from .http import ProviderError, post_with_retries

_RELAXABLE = ("minimum", "maximum", "minItems", "maxItems")


def relax_schema(schema: dict) -> dict:
    """Mesmos campos, sem limites numéricos; os limites passam a ser só validação local."""
    s = copy.deepcopy(schema)

    def walk(node):
        if isinstance(node, dict):
            for k in _RELAXABLE:
                node.pop(k, None)
            for v in node.values():
                walk(v)
        elif isinstance(node, list):
            for v in node:
                walk(v)

    walk(s)
    return s


class MercuryClient:
    def __init__(self, cfg: dict, client: httpx.Client | None = None, sleep=time.sleep, section: dict | None = None):
        # `section` permite outro modelo compatível com chat/completions (ex.: a tradução pelo OpenRouter).
        self.cfg = {**cfg["llm"], **(section or {})}
        self._key = require_key(self.cfg)
        self.client = client or httpx.Client(timeout=self.cfg["timeout_s"])
        self.sleep = sleep
        self.calls: list[dict] = []
        self.schema_relaxed = False

    def chat(self, messages: list[dict], response_format: dict, label: str, reasoning_effort: str | None = None) -> dict:
        if self.schema_relaxed:
            response_format = relax_schema(response_format)
        body = {
            "model": self.cfg["model"],
            "messages": messages,
            "reasoning_effort": reasoning_effort or self.cfg["reasoning_effort"],
            "max_completion_tokens": self.cfg["max_completion_tokens"],
            "response_format": response_format,
        }
        if body["reasoning_effort"] in (None, "", "none"):
            body.pop("reasoning_effort")
        if self.cfg.get("stream"):
            body["stream"] = False  # V1 não usa streaming
        t0 = time.perf_counter()
        try:
            resp = self._post(body, label)
        except ProviderError as e:
            if e.kind == "params" and not self.schema_relaxed and any(k in str(e) for k in ("schema", *_RELAXABLE)):
                self.schema_relaxed = True
                body["response_format"] = relax_schema(response_format)
                resp = self._post(body, label + " (schema sem limites)")
            else:
                raise
        dt = int((time.perf_counter() - t0) * 1000)
        try:
            data = resp.json()
            choice = data["choices"][0]
            content = choice["message"].get("content")
        except (ValueError, KeyError, IndexError, TypeError):
            raise ProviderError("params", f"{label}: resposta fora do formato chat/completions")
        rec = {"label": label, "model_requested": self.cfg["model"], "reasoning_effort": body.get("reasoning_effort"), "duration_ms": dt, "finish_reason": choice.get("finish_reason"),
               "usage": data.get("usage"), "model": data.get("model"), "schema_relaxed": self.schema_relaxed}
        self.calls.append(rec)
        return {"content": content, **rec}

    def _post(self, body: dict, label: str) -> httpx.Response:
        return post_with_retries(
            self.client, f"{self.cfg['base_url']}/chat/completions", retries=self.cfg["transport_retries"],
            label=label, sleep=self.sleep, headers={"Authorization": f"Bearer {self._key}"}, json=body,
        )
