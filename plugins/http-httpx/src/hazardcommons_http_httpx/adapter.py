"""Cliente HTTP sobre httpx: timeouts explícitos, reintentos acotados con backoff exponencial + jitter y límite de bytes."""

from __future__ import annotations

import random
import time
from collections.abc import Callable, Mapping

import httpx

from hazardcommons_core.ports import HttpResponse, HttpStatusError

RETRYABLE_STATUS_CODES = frozenset({429, 500, 502, 503, 504})
MAX_REDIRECTS = 5
MAX_BACKOFF_SECONDS = 60.0


class ResponseTooLargeError(RuntimeError):
    pass


class _RetryableResponseError(Exception):
    def __init__(self, url: str, status: int) -> None:
        super().__init__(f"HTTP {status} reintentable en {url}")
        self.url = url
        self.status = status


class HttpxClient:
    def __init__(
        self,
        *,
        user_agent: str,
        timeout_seconds: float,
        max_retries: int,
        max_response_bytes: int,
        backoff_base_seconds: float = 1.0,
        transport: httpx.BaseTransport | None = None,
        sleep: Callable[[float], None] = time.sleep,
    ) -> None:
        self._max_retries = max_retries
        self._max_response_bytes = max_response_bytes
        self._backoff_base_seconds = backoff_base_seconds
        self._sleep = sleep
        self._client = httpx.Client(
            headers={"User-Agent": user_agent},
            timeout=httpx.Timeout(timeout_seconds),
            follow_redirects=True,
            max_redirects=MAX_REDIRECTS,
            transport=transport,
        )

    def get(
        self,
        url: str,
        *,
        params: Mapping[str, str] | None = None,
        headers: Mapping[str, str] | None = None,
    ) -> HttpResponse:
        for attempt in range(self._max_retries + 1):
            is_last_attempt = attempt == self._max_retries
            try:
                return self._get_once(url, params, headers)
            except _RetryableResponseError as error:
                if is_last_attempt:
                    raise HttpStatusError(error.url, error.status) from error
            except httpx.TransportError:
                if is_last_attempt:
                    raise
            self._sleep(self._backoff_delay(attempt))
        raise AssertionError("unreachable")

    def close(self) -> None:
        self._client.close()

    def _get_once(self, url: str, params: Mapping[str, str] | None, headers: Mapping[str, str] | None) -> HttpResponse:
        with self._client.stream("GET", url, params=params, headers=headers) as response:
            if response.status_code in RETRYABLE_STATUS_CODES:
                raise _RetryableResponseError(str(response.url), response.status_code)
            if response.is_error:
                raise HttpStatusError(str(response.url), response.status_code)
            return HttpResponse(
                url=str(response.url),
                status=response.status_code,
                content=self._read_within_limit(response),
                headers=dict(response.headers),
                media_type=response.headers.get("content-type"),
            )

    def _read_within_limit(self, response: httpx.Response) -> bytes:
        received = bytearray()
        for chunk in response.iter_bytes():
            received.extend(chunk)
            if len(received) > self._max_response_bytes:
                raise ResponseTooLargeError(f"La respuesta de {response.url} supera {self._max_response_bytes} bytes.")
        return bytes(received)

    def _backoff_delay(self, attempt: int) -> float:
        exponential_delay = min(MAX_BACKOFF_SECONDS, self._backoff_base_seconds * 2**attempt)
        return exponential_delay * random.uniform(0.5, 1.0)
