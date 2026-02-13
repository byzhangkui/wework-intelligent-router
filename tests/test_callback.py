"""Tests for the WeCom callback endpoint."""


def test_health_check(client):
    """Test the health check endpoint."""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"


def test_callback_get_missing_params(client):
    """Test callback GET without required query parameters."""
    response = client.get("/api/callback/wework")
    assert response.status_code == 422  # Validation error


def test_callback_post_missing_params(client):
    """Test callback POST without required query parameters."""
    response = client.post(
        "/api/callback/wework",
        content="<xml></xml>",
    )
    assert response.status_code == 422  # Validation error
