"""POST com retentativa limitada a erros transitórios."""
from __future__ import annotations

import time

import httpx

TRANSIENT_STATUS = {408, 409, 425, 429, 500, 502, 503, 504, 520, 522, 524, 529}


class ProviderError(RuntimeError):
    def __init__(self, kind: str, message: str, status: int | None = None):
        super().__init__(message)
        self.kind = kind  # auth | params | transient | timeout | network
        self.status = status


def _wait(attempt: int, resp: httpx.Response | None) -> float:
    if resp is not None:
        ra = resp.headers.get("retry-after")
        try:
            return min(float(ra), 60.0)
        except (TypeError, ValueError):
            pass
    return min(2.0 * (2 ** attempt), 30.0)


def post_with_retries(client: httpx.Client, url: str, *, retries: int, label: str, sleep=time.sleep, **kwargs) -> httpx.Response:
    last: ProviderError | None = None
    for attempt in range(retries + 1):
        resp = None
        try:
            resp = client.post(url, **kwargs)
        except httpx.TimeoutException as e:
            last = ProviderError("timeout", f"{label}: tempo esgotado ({type(e).__name__})")
        except httpx.TransportError as e:
            last = ProviderError("network", f"{label}: falha de rede ({type(e).__name__})")
        else:
            if resp.status_code < 400:
                return resp
            body = resp.text[:500]
            if resp.status_code in (401, 403):
                raise ProviderError("auth", f"{label}: credencial recusada (HTTP {resp.status_code}): {body}", resp.status_code)
            if resp.status_code not in TRANSIENT_STATUS:
                raise ProviderError("params", f"{label}: requisição inválida (HTTP {resp.status_code}): {body}", resp.status_code)
            last = ProviderError("transient", f"{label}: erro transitório (HTTP {resp.status_code}): {body}", resp.status_code)
        if attempt < retries:
            sleep(_wait(attempt, resp))
    assert last is not None
    raise last
