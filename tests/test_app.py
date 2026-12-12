import json
from importlib import import_module
from unittest.mock import MagicMock

import pytest
from botocore.exceptions import ClientError


app = import_module("lambda.app")
lambda_handler = app.lambda_handler


def event(method="GET", path="/health", body=None):
    return {
        "rawPath": path,
        "requestContext": {"http": {"method": method}},
        "body": body,
    }


@pytest.fixture
def table(monkeypatch):
    mock_table = MagicMock()
    monkeypatch.setattr(app, "_table", lambda: mock_table)
    return mock_table


def test_health_route_returns_ok():
    response = lambda_handler(event(), None)

    assert response["statusCode"] == 200
    assert json.loads(response["body"]) == {"status": "ok"}


def test_list_notes_queries_note_partition(table):
    table.query.return_value = {"Items": [{"title": "Terraform"}]}

    response = lambda_handler(event(path="/notes"), None)

    assert response["statusCode"] == 200
    assert json.loads(response["body"]) == {"items": [{"title": "Terraform"}]}
    table.query.assert_called_once()


def test_get_note_returns_item(table):
    table.get_item.return_value = {"Item": {"title": "Terraform"}}

    response = lambda_handler(event(path="/notes/note-id"), None)

    assert response["statusCode"] == 200
    assert json.loads(response["body"]) == {"item": {"title": "Terraform"}}
    table.get_item.assert_called_once_with(
        Key={"PK": "TYPE#NOTE", "SK": "note-id"}
    )


def test_get_missing_note_returns_404(table):
    table.get_item.return_value = {}

    response = lambda_handler(event(path="/notes/missing"), None)

    assert response["statusCode"] == 404


def test_create_note_stores_item(table):
    response = lambda_handler(
        event(
            method="POST",
            path="/notes",
            body=json.dumps({"title": "Terraform", "content": "State basics"}),
        ),
        None,
    )

    item = json.loads(response["body"])["item"]
    assert response["statusCode"] == 201
    assert item["PK"] == "TYPE#NOTE"
    assert item["type"] == "note"
    assert item["title"] == "Terraform"
    assert item["content"] == "State basics"
    assert item["createdAt"] == item["updatedAt"]
    table.put_item.assert_called_once()


@pytest.mark.parametrize(
    ("body", "expected_status"),
    [
        (None, 400),
        ("not-json", 400),
        (json.dumps([]), 400),
        (json.dumps({"content": "No title"}), 400),
        (json.dumps({"title": " ", "content": "Blank title"}), 400),
    ],
)
def test_create_note_rejects_invalid_input(table, body, expected_status):
    response = lambda_handler(
        event(method="POST", path="/notes", body=body),
        None,
    )

    assert response["statusCode"] == expected_status
    table.put_item.assert_not_called()


def test_create_resource_requires_url(table):
    response = lambda_handler(
        event(
            method="POST",
            path="/resources",
            body=json.dumps({"title": "AWS docs"}),
        ),
        None,
    )

    assert response["statusCode"] == 400
    assert json.loads(response["body"])["fields"] == ["url"]


def test_update_note_updates_record(table):
    table.update_item.return_value = {
        "Attributes": {"title": "Updated", "content": "New content"}
    }

    response = lambda_handler(
        event(
            method="PUT",
            path="/notes/note-id",
            body=json.dumps({"title": "Updated"}),
        ),
        None,
    )

    assert response["statusCode"] == 200
    assert json.loads(response["body"])["item"]["title"] == "Updated"
    table.update_item.assert_called_once()


def test_update_note_requires_fields(table):
    response = lambda_handler(
        event(
            method="PUT",
            path="/notes/note-id",
            body=json.dumps({"PK": "attempted-overwrite"}),
        ),
        None,
    )

    assert response["statusCode"] == 400
    table.update_item.assert_not_called()


def test_delete_note_deletes_record(table):
    response = lambda_handler(event(method="DELETE", path="/notes/note-id"), None)

    assert response["statusCode"] == 200
    table.delete_item.assert_called_once_with(
        Key={"PK": "TYPE#NOTE", "SK": "note-id"},
        ConditionExpression="attribute_exists(PK)",
    )


def test_conditional_failure_returns_not_found(table):
    table.delete_item.side_effect = ClientError(
        {"Error": {"Code": "ConditionalCheckFailedException", "Message": "Missing"}},
        "DeleteItem",
    )

    response = lambda_handler(event(method="DELETE", path="/notes/missing"), None)

    assert response["statusCode"] == 404


def test_dynamodb_error_returns_500(table):
    table.query.side_effect = ClientError(
        {"Error": {"Code": "InternalServerError", "Message": "Unavailable"}},
        "Query",
    )

    response = lambda_handler(event(path="/notes"), None)

    assert response["statusCode"] == 500
    assert json.loads(response["body"])["error"] == "DynamoDB request failed"


def test_unknown_route_returns_404():
    response = lambda_handler(event(method="GET", path="/unknown"), None)

    assert response["statusCode"] == 404
