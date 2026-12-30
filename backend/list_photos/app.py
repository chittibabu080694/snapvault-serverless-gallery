import json
import os
import boto3

dynamodb = boto3.resource("dynamodb")
s3 = boto3.client("s3")

TABLE_NAME = os.environ.get("TABLE_NAME", "photos")
BUCKET_NAME = os.environ["BUCKET_NAME"]  # Set this in Environment Variables

table = dynamodb.Table(TABLE_NAME)

def lambda_handler(event, context):
    try:
        response = table.scan()
        items = response.get("Items", [])

        # Sort newest first
        items.sort(key=lambda x: x.get("uploadedAt", ""), reverse=True)

        photos = []
        for item in items:
            url = s3.generate_presigned_url(
                "get_object",
                Params={"Bucket": BUCKET_NAME, "Key": item["s3_key"]},
                ExpiresIn=3600  # 1 hour
            )
            photos.append({
                "photoId": item["photo_id"],
                "key": item["s3_key"],
                "size": int(item.get("size", 0)),
                "uploadedAt": item.get("uploadedAt", ""),
                "url": url
            })

        return {
            "statusCode": 200,
            "headers": {
                "Content-Type": "application/json",
                "Access-Control-Allow-Origin": "*"
            },
            "body": json.dumps({"photos": photos})
        }
    except Exception as e:
        return {
            "statusCode": 500,
            "headers": {"Access-Control-Allow-Origin": "*"},
            "body": json.dumps({"error": str(e)})
        }
