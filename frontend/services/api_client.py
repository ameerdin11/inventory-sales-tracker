import os
from pathlib import Path
from typing import Any

import requests
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[1] / ".env")

API_URL = os.getenv("BACKEND_CONNECTION", "http://127.0.0.1:8002").rstrip("/")


class APIError(Exception):
    def __init__(self, detail: str, status_code: int | None = None):
        super().__init__(detail)
        self.detail = detail
        self.status_code = status_code


def api_request(
    method: str,
    path: str,
    token: str | None = None,
    params: dict[str, Any] | None = None,
    json: dict[str, Any] | None = None,
) -> Any:
    headers = {}
    if token:
        headers["Authorization"] = f"Bearer {token}"

    try:
        response = requests.request(
            method,
            f"{API_URL}/{path.lstrip('/')}",
            headers=headers,
            params=params,
            json=json,
            timeout=15,
        )
    except requests.RequestException as error:
        raise APIError(f"Unable to connect to the backend at {API_URL}") from error

    if not response.content:
        payload = None
    else:
        try:
            payload = response.json()
        except ValueError as error:
            raise APIError(
                "The backend returned an invalid response",
                response.status_code,
            ) from error

    if not response.ok:
        detail = payload.get("detail", "Request failed") if isinstance(payload, dict) else "Request failed"
        raise APIError(str(detail), response.status_code)

    return payload
