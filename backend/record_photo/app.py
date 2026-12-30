import os
import uuid
import urllib.parse
from datetime import datetime, timezone
import boto3

dynamodb = boto3.resource("dynamodb")
table = dynamodb.Table(os.environ.get("TABLE_NAME", "snapvault-photos-sam"))


def lambda_handler(event, context):
    for record in event.get("Records", []):
        bucket = record["s3"]["bucket"]["name"]
        # Decode URL-encoded object keys (e.g., spaces as + or %20)
        key = urllib.parse.unquote_plus(record["s3"]["object"]["key"])
        size = record["s3"]["object"].get("size", 0)

        photo_id = str(uuid.uuid4())
        item = {
            "photo_id": photo_id,
            "s3_key": key,
            "bucket": bucket,
            "size": size,
            "uploaded_at": datetime.now(timezone.utc).isoformat(),
        }
        table.put_item(Item=item)

    return {"statusCode": 200, "body": "OK"}
