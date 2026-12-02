import os
import uuid

from infrai_client import InfraiClient
from tenant_image_service import ImageVariantRequest, TenantImageService


def main() -> None:
    service = TenantImageService(InfraiClient(os.environ.get("INFRAI_API_KEY")))
    tenant_id = os.environ.get("INFRAI_TENANT_ID", f"demo-{uuid.uuid4().hex[:12]}")
    result = service.create_variant(ImageVariantRequest(tenant_id, "logo.png", bytes.fromhex(
        "89504e470d0a1a0a0000000d49484452000000010000000108060000001f15c489"
        "0000000d49444154789c63f8cfc0f01f00050001ff89993d1d"
        "0000000049454e44ae426082"
    )))
    print(result)


if __name__ == "__main__":
    main()
