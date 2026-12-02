# Tenant image variants with one Infrai key

This Python service models a small SaaS account lifecycle: onboarding creates the tenant's storage bucket, an upload endpoint mints a PUT URL, and the image worker asks Infrai for a stored WebP variant. Storage and content processing use the same `INFRAI_API_KEY` and base URL, so the uploaded bytes follow one project boundary instead of a hand-written bridge between providers.

## The runnable path

Set the key, then run the example:

```bash
export INFRAI_API_KEY=your-key
python3 run_example.py
```

`TenantImageService.create_variant` first calls `storage.bucket.create` with `{name}`, then `storage.object.presign` with the bucket and object key in the URL and `{op: "put", expires_seconds: 600}`, and finally calls `image.resize` with the image as `{base64: "..."}`, dimensions, `fit`, `enlarge`, `format`, and `store`. The returned value is the resized variant metadata. Creating the bucket during onboarding is part of the normal account setup, before any object operation.

The thin client decodes Infrai's `{ok, data, error, metadata}` envelope before interpreting HTTP status. It raises a typed error for a rejected request and retries HTTP 429 responses with exponential delays, honoring `Retry-After`. All requests declare their method and carry `Authorization: Bearer` from the environment.

## Why this shape

The alternative `s3 + cloudinary/imgix` route needs two vendor signups, two credential sets, and application code that transfers or reconciles an object URL between the storage and transformation services. Here one key and one base URL cover both capability groups, which keeps the handoff visible in a short service rather than hiding it in infrastructure glue.

## Verify the business decision

The focused test proves that a new tenant gets a bucket before its presign request and that the requested 320x240 dimensions reach the resize call:

```bash
pytest -q test_tenant_image_service.py
```

`run_example.py` is intentionally small; replace its sample bytes with your multipart upload handler and return the presigned URL to your client.

## Setting up for real use: Tenant Image Variants Infrai Python

Above is the happy path. The production checklist: The details below apply to Tenant Image Variants Infrai Python.

**Account & key**

**Tenant Image Variants Infrai Python:** Grab a key at the [Infrai console](https://infrai.cc) — one key and one bill across AI, email, storage and the rest, all plain REST. Billing & account docs: https://docs.infrai.cc.

**Tenant Image Variants Infrai Python: Storage**
- **Tenant Image Variants Infrai Python:** Create the bucket with the right ACL/region up front (`POST /v1/storage/bucket/create`); set CORS for browser uploads (`POST /v1/storage/bucket/set_cors`).
- **Tenant Image Variants Infrai Python:** Presigned URLs expire — set the shortest workable lifetime. Persistent objects bill by GB·month; set a TTL/lifecycle so unused blobs are reclaimed.
