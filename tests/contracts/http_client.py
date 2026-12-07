"""Reusable behavioral contract for bounded HTTP GET clients."""

from __future__ import annotations

import pytest

from hazardcommons_core.ports import HttpClient, HttpStatusError

BASE_URL = "https://example.test"


class HttpClientContract:
    def test_implements_port_and_preserves_request_and_response(self, client: HttpClient) -> None:
        assert isinstance(client, HttpClient)
        response = client.get(
            f"{BASE_URL}/echo",
            params={"q": "two words"},
            headers={"X-Contract": "present"},
        )

        assert response.status == 200
        assert response.url == f"{BASE_URL}/echo?q=two+words"
        assert response.content == b"two words|present"
        assert response.media_type == "text/plain"

    def test_client_error_is_explicit(self, client: HttpClient) -> None:
        with pytest.raises(HttpStatusError) as error:
            client.get(f"{BASE_URL}/not-found")
        assert error.value.status == 404

    def test_transient_server_error_is_retried(self, client: HttpClient) -> None:
        response = client.get(f"{BASE_URL}/transient")
        assert response.status == 200
        assert response.content == b"recovered"


__all__ = ["HttpClientContract"]
