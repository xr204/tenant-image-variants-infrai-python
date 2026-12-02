from tenant_image_service import ImageVariantRequest, TenantImageService


class FakeClient:
    def __init__(self):
        self.calls = []

    def call(self, method, path, body):
        self.calls.append((method, path, body))
        return {"url": "https://upload.example/put"}


def test_variant_onboards_bucket_before_presign_and_resize():
    fake = FakeClient()
    service = TenantImageService(fake)
    service.create_variant(ImageVariantRequest("northwind", "avatar.jpg", b"pixels", 320, 240))
    assert fake.calls[0] == ("POST", "/v1/storage/bucket/create", {"name": "tenant-northwind"})
    assert fake.calls[1][1] == "/v1/storage/object/presign/tenant-northwind/original%2Favatar.jpg"
    assert fake.calls[1][2]["op"] == "put"
    assert fake.calls[2][1] == "/v1/image/resize"
    assert fake.calls[2][2]["width"] == 320
    assert fake.calls[2][2]["image"] == {"base64": "cGl4ZWxz"}
    assert fake.calls[3] == ("DELETE", "/v1/storage/bucket/delete/tenant-northwind", None)
