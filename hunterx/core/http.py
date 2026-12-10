"""
HunterX Shared HTTP Pool
"""

from __future__ import annotations

import time

import httpx

from hunterx.core.config import Config


class HTTPPool:
    """
    Shared HTTP client with automatic retry/backoff.
    """

    def __init__(
        self,
        config: Config,
    ) -> None:

        self.config = config

        self.client = httpx.Client(
            timeout=config.http.timeout,
            follow_redirects=config.http.follow_redirects,
            http2=True,
        )

    def request(
        self,
        method: str,
        url: str,
        retries: int | None = None,
        **kwargs,
    ) -> httpx.Response:
        """
        `retries` overrides config.http.retries for this one call -
        pass 0 for a fast-fail, no-retry request (e.g. the crawler,
        which hits many URLs and shouldn't burn the full retry/
        backoff budget on every dead link).
        """

        effective_retries = (
            retries
            if retries is not None
            else self.config.http.retries
        )

        backoff = self.config.http.backoff

        last_error: Exception | None = None

        for attempt in range(
            effective_retries + 1,
        ):

            try:

                return self.client.request(
                    method=method,
                    url=url,
                    **kwargs,
                )

            except (
                httpx.TimeoutException,
                httpx.ConnectError,
                httpx.NetworkError,
                httpx.RemoteProtocolError,
                httpx.ReadError,
                httpx.WriteError,
            ) as exc:

                last_error = exc

                if attempt >= effective_retries:
                    raise

                time.sleep(
                    backoff * (2**attempt)
                )

        raise RuntimeError(
            "Unexpected HTTP retry failure."
        ) from last_error

    def get(
        self,
        url: str,
        retries: int | None = None,
        **kwargs,
    ) -> httpx.Response:

        return self.request(
            "GET",
            url,
            retries=retries,
            **kwargs,
        )

    def post(
        self,
        url: str,
        retries: int | None = None,
        **kwargs,
    ) -> httpx.Response:

        return self.request(
            "POST",
            url,
            retries=retries,
            **kwargs,
        )

    def head(
        self,
        url: str,
        retries: int | None = None,
        **kwargs,
    ) -> httpx.Response:

        return self.request(
            "HEAD",
            url,
            retries=retries,
            **kwargs,
        )

    def set_headers(
        self,
        headers: dict[str, str],
    ) -> None:

        self.client.headers.update(
            headers,
        )

    def clear_headers(
        self,
    ) -> None:

        self.client.headers.clear()

    def close(
        self,
    ) -> None:

        self.client.close()