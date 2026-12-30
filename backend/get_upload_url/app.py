import json
import os
import uuid
import boto3

s3 = boto3.client("s3")
BUCKET_NAME = os.environ.get("BUCKET_NAME", "snapvault-uploads-chitti")

ALLOWED_TYPES = {"image/jpeg", "image/png"}
MAX_SIZE_BYTES = 5 * 1024 * 1024  # 5 MB

CORS_HEADERS = {
    "Content-Type": "application/json",
    "Access-Control-Allow-Origin": "*",
    "Access-Control-Allow-Headers": "Content-Type",
    "Access-Control-Allow-Methods": "POST,OPTIONS",
}


def lambda_handler(event, context):
    # Handle CORS preflight request if API Gateway passes OPTIONS through
    http_method = (
        event.get("requestContext", {}).get("http", {}).get("method")
        or event.get("httpMethod", "")
    )
    if http_method == "OPTIONS":
        return {"statusCode": 200, "headers": CORS_HEADERS, "body": ""}

    try:
        raw_body = event.get("body") or "{}"
        body = json.loads(raw_body) if isinstance(raw_body, str) else raw_body
    except json.JSONDecodeError:
        return {
            "statusCode": 400,
            "headers": CORS_HEADERS,
            "body": json.dumps({"error": "Invalid JSON body."}),
        }

    filename = body.get("fileName") or body.get("filename") or "photo.jpg"
    content_type = body.get("contentType") or body.get("fileType") or ""

    try:
        file_size = int(body.get("size") or body.get("fileSize") or 0)
    except (ValueError, TypeError):
        file_size = 0

    # Validate file type
    if content_type not in ALLOWED_TYPES:
        return {
            "statusCode": 400,
            "headers": CORS_HEADERS,
            "body": json.dumps({"error": "Only JPG and PNG images are allowed."}),
        }

    # Validate file size (max 5 MB)
    if file_size <= 0 or file_size > MAX_SIZE_BYTES:
        return {
            "statusCode": 400,
            "headers": CORS_HEADERS,
            "body": json.dumps({"error": "File size must be between 1 byte and 5 MB."}),
        }

    # Build a unique S3 key under uploads/
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ("png" if content_type == "image/png" else "jpg")
    key = f"uploads/{uuid.uuid4()}.{ext}"

    # Generate presigned PUT URL (enforces ContentType on upload)
    upload_url = s3.generate_presigned_url(
        ClientMethod="put_object",
        Params={
            "Bucket": BUCKET_NAME,
            "Key": key,
            "ContentType": content_type,
        },
        ExpiresIn=300,
    )

    return {
        "statusCode": 200,
        "headers": CORS_HEADERS,
        "body": json.dumps({
            "uploadUrl": upload_url,
            "key": key,
        }),
    }
