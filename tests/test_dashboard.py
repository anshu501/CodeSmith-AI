from fastapi.testclient import TestClient

from backend.main import app


def test_dashboard_is_served():
    response = TestClient(app).get("/dashboard")
    assert response.status_code == 200
    assert "CodeSmith AI" in response.text
    assert "Analyze repository" in response.text
