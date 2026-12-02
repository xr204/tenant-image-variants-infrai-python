"""Small typed HTTP client shared by storage and image calls."""
from __future__ import annotations

import os
import time
from typing import Any, Mapping
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
import json
from urllib.parse import quote


class InfraiError(RuntimeError):
    def __init__(self, code: str, detail: Any, status: int):
        super().__init__(f"{code}: {detail}")
        self.code, self.detail, self.status = code, detail, status


class InfraiClient:
    base_url = "https://api.infrai.cc"

    def __init__(self, api_key: str | None = None):
        self.api_key = api_key or os.environ.get("INFRAI_API_KEY", "")
        if not self.api_key:
            raise ValueError("INFRAI_API_KEY is required")

    def call(self, method: str, path: str, body: Mapping[str, Any] | None = None) -> Any:
        payload = None if body is None else json.dumps(body).encode()
        for attempt in range(4):
            request = Request(self.base_url + path, data=payload, method=method)
            request.add_header("Authorization", f"Bearer {self.api_key}")
            request.add_header("Content-Type", "application/json")
            try:
                with urlopen(request, timeout=30) as response:
                    status, raw, retry_after = response.status, response.read(), None
            except HTTPError as error:
                status, raw = error.code, error.read()
                retry_after = error.headers.get("Retry-After")
            except URLError as error:
                raise RuntimeError(f"transport error: {error.reason}") from error
            envelope = json.loads(raw.decode() or "{}")
            if not envelope.get("ok"):
                if status == 429 and attempt < 3:
                    delay = float(retry_after or (2**attempt))
                    time.sleep(delay)
                    continue
                error = envelope.get("error") or {"code": "REQUEST_FAILED"}
                raise InfraiError(error.get("code", "REQUEST_FAILED"), error, status)
            return envelope.get("data")
        raise RuntimeError("request retries exhausted")


def infrai_storage_bucket_create(client: InfraiClient, name: str) -> Any:
    return client.call("POST", "/v1/storage/bucket/create", {"name": name})


def infrai_storage_bucket_delete(client: InfraiClient, name: str) -> Any:
    bucket_segment = quote(name, safe="")
    return client.call("DELETE", f"/v1/storage/bucket/delete/{bucket_segment}", None)


def infrai_storage_object_presign(client: InfraiClient, bucket: str, key: str) -> Any:
    # Call-site equivalent: infrai.storage.object.presign
    bucket_segment = quote(bucket, safe="")
    key_segment = quote(key, safe="")
    return client.call("POST", f"/v1/storage/object/presign/{bucket_segment}/{key_segment}", {"op": "put", "expires_seconds": 600})


def infrai_image_resize(client: InfraiClient, image: Any, width: int, height: int) -> Any:
    return client.call("POST", "/v1/image/resize", {"image": image, "width": width, "height": height, "fit": "contain", "enlarge": False, "format": "webp", "store": True})
