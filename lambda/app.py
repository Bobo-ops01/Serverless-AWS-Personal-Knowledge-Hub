import json
import os
import uuid
from datetime import datetime, timezone
from decimal import Decimal

import boto3
from boto3.dynamodb.conditions import Key
from botocore.exceptions import BotoCoreError, ClientError


COLLECTIONS = {
    "notes": ("NOTE", {"title", "content"}),
    "goals": ("GOAL", {"title"}),
    "resources": ("RESOURCE", {"title", "url"}),
}
RESERVED_FIELDS = {"PK", "SK", "id", "type", "createdAt", "updatedAt"}


def _json_default(value):
    if isinstance(value, Decimal):
        return int(value) if value % 1 == 0 else float(value)
    raise TypeError(f"Object of type {type(value).__name__} is not JSON serializable")


def _response(status_code, body):
    return {
        "statusCode": status_code,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps(body, default=_json_default),
    }


def _table():
    table_name = os.environ.get("DYNAMODB_TABLE")
    if not table_name:
        raise RuntimeError("DYNAMODB_TABLE is not configured")
    return boto3.resource("dynamodb").Table(table_name)


def _body(event):
    try:
        parsed = json.loads(event.get("body") or "")
    except (json.JSONDecodeError, TypeError):
        return None, _response(400, {"error": "Request body must be valid JSON"})
    if not isinstance(parsed, dict):
        return None, _response(400, {"error": "Request body must be a JSON object"})
    return parsed, None


def _now():
    return datetime.now(timezone.utc).isoformat()


def _missing_fields(data, required_fields):
    return sorted(
        field
        for field in required_fields
        if not isinstance(data.get(field), str) or not data[field].strip()
    )


def _handle_collection(table, method, collection, record_id, event):
    entity_type, required_fields = COLLECTIONS[collection]
    partition_key = f"TYPE#{entity_type}"

    if method == "GET" and record_id is None:
        result = table.query(
            KeyConditionExpression=Key("PK").eq(partition_key),
            ScanIndexForward=True,
        )
        return _response(200, {"items": result.get("Items", [])})

    if method == "GET":
        result = table.get_item(Key={"PK": partition_key, "SK": record_id})
        item = result.get("Item")
        if item is None:
            return _response(404, {"error": f"{collection[:-1].capitalize()} not found"})
        return _response(200, {"item": item})

    if method == "POST" and record_id is None:
        data, error = _body(event)
        if error:
            return error
        missing = _missing_fields(data, required_fields)
        if missing:
            return _response(400, {"error": "Missing required fields", "fields": missing})

        now = _now()
        item_id = str(uuid.uuid4())
        item = {
            key: value
            for key, value in data.items()
            if key not in RESERVED_FIELDS
        }
        item.update(
            {
                "PK": partition_key,
                "SK": item_id,
                "id": item_id,
                "type": entity_type.lower(),
                "createdAt": now,
                "updatedAt": now,
            }
        )
        table.put_item(
            Item=item,
            ConditionExpression="attribute_not_exists(PK) AND attribute_not_exists(SK)",
        )
        return _response(201, {"item": item})

    if method == "PUT" and record_id is not None:
        data, error = _body(event)
        if error:
            return error
        updates = {
            key: value
            for key, value in data.items()
            if key not in RESERVED_FIELDS
        }
        if not updates:
            return _response(400, {"error": "Provide at least one field to update"})
        invalid_required_fields = _missing_fields(
            updates,
            required_fields.intersection(updates),
        )
        if invalid_required_fields:
            return _response(
                400,
                {
                    "error": "Required fields cannot be blank",
                    "fields": invalid_required_fields,
                },
            )

        expression_names = {"#updatedAt": "updatedAt"}
        expression_values = {":updatedAt": _now()}
        assignments = ["#updatedAt = :updatedAt"]
        for index, (field, value) in enumerate(updates.items()):
            name_token = f"#field{index}"
            value_token = f":value{index}"
            expression_names[name_token] = field
            expression_values[value_token] = value
            assignments.append(f"{name_token} = {value_token}")

        result = table.update_item(
            Key={"PK": partition_key, "SK": record_id},
            UpdateExpression="SET " + ", ".join(assignments),
            ExpressionAttributeNames=expression_names,
            ExpressionAttributeValues=expression_values,
            ConditionExpression="attribute_exists(PK)",
            ReturnValues="ALL_NEW",
        )
        return _response(200, {"item": result["Attributes"]})

    if method == "DELETE" and record_id is not None:
        table.delete_item(
            Key={"PK": partition_key, "SK": record_id},
            ConditionExpression="attribute_exists(PK)",
        )
        return _response(200, {"message": "Record deleted"})

    return _response(404, {"error": "Route not found"})


def lambda_handler(event, context):
    del context
    method = (
        event.get("requestContext", {})
        .get("http", {})
        .get("method", event.get("httpMethod", ""))
        .upper()
    )
    path = event.get("rawPath", event.get("path", "/")).strip("/")
    path_parts = path.split("/") if path else []

    if method == "GET" and path in ("", "health"):
        return _response(200, {"status": "ok"})

    if not path_parts or path_parts[0] not in COLLECTIONS or len(path_parts) > 2:
        return _response(404, {"error": "Route not found"})

    collection = path_parts[0]
    record_id = path_parts[1] if len(path_parts) == 2 else None

    try:
        return _handle_collection(
            _table(),
            method,
            collection,
            record_id,
            event,
        )
    except ClientError as exc:
        code = exc.response.get("Error", {}).get("Code")
        if code == "ConditionalCheckFailedException":
            return _response(404, {"error": "Record not found"})
        return _response(500, {"error": "DynamoDB request failed"})
    except BotoCoreError:
        return _response(500, {"error": "DynamoDB request failed"})
    except RuntimeError as exc:
        if str(exc) == "DYNAMODB_TABLE is not configured":
            return _response(500, {"error": "DYNAMODB_TABLE is not configured"})
        raise
