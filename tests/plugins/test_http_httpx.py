import httpx
import pytest

from hazardcommons_core.ports import HttpClient, HttpStatusError
from hazardcommons_http_httpx import HttpxClient
from hazardcommons_http_httpx.adapter import ResponseTooLargeError
from tests.contracts.http_client import HttpClientContract


def _client(handler, *, max_retries: int = 2, max_bytes: int = 1_000) -> HttpxClient:  # type: ignore[no-untyped-def]
    return HttpxClient(
        user_agent="HazardCommons-test",
        timeout_seconds=5,
        max_retries=max_retries,
        max_response_bytes=max_bytes,
        transport=httpx.MockTransport(handler),
        sleep=lambda _seconds: None,
    )


class TestHttpxClientContract(HttpClientContract):
    @pytest.fixture
    def client(self) -> HttpxClient:
        transient_attempts = 0

        def handler(request: httpx.Request) -> httpx.Response:
            nonlocal transient_attempts
            if request.url.path == "/echo":
                body = f"{request.url.params['q']}|{request.headers['X-Contract']}"
                return httpx.Response(200, content=body, headers={"content-type": "text/plain"})
            if request.url.path == "/not-found":
                return httpx.Response(404)
            if request.url.path == "/transient":
                transient_attempts += 1
                return httpx.Response(503 if transient_attempts == 1 else 200, content=b"recovered")
            return httpx.Response(500)

        return _client(handler)


def test_implements_port_and_sends_user_agent() -> None:
    seen_agents: list[str] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen_agents.append(request.headers["User-Agent"])
        return httpx.Response(200, content=b"ok", headers={"content-type": "text/plain"})

    client = _client(handler)
    response = client.get("https://example.test/data", params={"a": "1"})
    assert isinstance(client, HttpClient)
    assert response.content == b"ok"
    assert seen_agents == ["HazardCommons-test"]


def test_retries_transient_errors_then_succeeds() -> None:
    statuses = iter([503, 429, 200])

    def handler(_request: httpx.Request) -> httpx.Response:
        return httpx.Response(next(statuses), content=b"ok")

    assert _client(handler).get("https://example.test").status == 200


def test_gives_up_after_bounded_retries() -> None:
    attempts: list[int] = []

    def handler(_request: httpx.Request) -> httpx.Response:
        attempts.append(1)
        return httpx.Response(503)

    with pytest.raises(HttpStatusError):
        _client(handler, max_retries=2).get("https://example.test")
    assert len(attempts) == 3


def test_client_errors_are_not_retried() -> None:
    attempts: list[int] = []

    def handler(_request: httpx.Request) -> httpx.Response:
        attempts.append(1)
        return httpx.Response(404)

    with pytest.raises(HttpStatusError):
        _client(handler).get("https://example.test")
    assert len(attempts) == 1


def test_rejects_oversized_responses() -> None:
    def handler(_request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, content=b"x" * 2_000)

    with pytest.raises(ResponseTooLargeError):
        _client(handler, max_bytes=1_000).get("https://example.test")
