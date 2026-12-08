from unittest.mock import patch

from fastapi.testclient import TestClient

from ai_workflow_automation.api import app

client = TestClient(app)


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_agent_endpoint():
    with patch(
        "ai_workflow_automation.api.run_agent",
        return_value="The result is 1000.",
    ):
        response = client.post(
            "/agent",
            json={"message": "Calculate 125 multiplied by 8."},
        )

    assert response.status_code == 200
    assert response.json() == {"response": "The result is 1000."}


def test_agent_endpoint_rejects_empty_message():
    response = client.post(
        "/agent",
        json={"message": ""},
    )

    assert response.status_code == 422


def test_agent_endpoint_rejects_extra_fields():
    response = client.post(
        "/agent",
        json={
            "message": "Hello",
            "unexpected": "value",
        },
    )

    assert response.status_code == 422


def test_agent_endpoint_handles_internal_error():
    with patch(
        "ai_workflow_automation.api.run_agent",
        side_effect=RuntimeError("Internal test error"),
    ):
        response = client.post(
            "/agent",
            json={"message": "Hello"},
        )

    assert response.status_code == 500
    assert response.json() == {"detail": "The agent encountered an internal error."}
