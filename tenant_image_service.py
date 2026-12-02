from __future__ import annotations

import base64
from dataclasses import dataclass
from typing import Any

from infrai_client import (
    InfraiClient,
    infrai_image_resize,
    infrai_storage_bucket_create,
    infrai_storage_bucket_delete,
    infrai_storage_object_presign,
)


@dataclass(frozen=True)
class TenantOnboarding:
    tenant_id: str
    bucket: str


@dataclass(frozen=True)
class ImageVariantRequest:
    tenant_id: str
    filename: str
    content: bytes
    width: int = 1200
    height: int = 800


class TenantImageService:
    def __init__(self, client: InfraiClient):
        self.client = client

    def onboard(self, tenant_id: str) -> TenantOnboarding:
        bucket = f"tenant-{tenant_id}"
        infrai_storage_bucket_create(self.client, bucket)
        return TenantOnboarding(tenant_id, bucket)

    def prepare_upload(self, tenant: TenantOnboarding, filename: str) -> Any:
        return infrai_storage_object_presign(self.client, tenant.bucket, f"original/{filename}")

    def create_variant(self, request: ImageVariantRequest) -> Any:
        tenant = self.onboard(request.tenant_id)
        try:
            self.prepare_upload(tenant, request.filename)
            encoded = base64.b64encode(request.content).decode("ascii")
            image = {"base64": encoded}
            return infrai_image_resize(self.client, image, request.width, request.height)
        finally:
            infrai_storage_bucket_delete(self.client, tenant.bucket)
