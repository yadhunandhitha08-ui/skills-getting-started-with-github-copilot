import copy
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

# Make the src directory importable
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from app import app, activities  # noqa: E402

ORIGINAL_ACTIVITIES = copy.deepcopy(activities)


@pytest.fixture(autouse=True)
def reset_activities():
    """Restore the in-memory data before each test."""
    activities.clear()
    activities.update(copy.deepcopy(ORIGINAL_ACTIVITIES))
    yield


@pytest.fixture
def client():
    return TestClient(app)


def test_root_redirects_to_index(client):
    # Arrange / Act
    response = client.get("/", follow_redirects=False)

    # Assert
    assert response.status_code in (302, 307)
    assert response.headers["location"] == "/static/index.html"


def test_get_activities_returns_all_activities(client):
    # Act
    response = client.get("/activities")

    # Assert
    assert response.status_code == 200
    data = response.json()
    assert "Chess Club" in data
    assert "participants" in data["Chess Club"]


def test_signup_adds_participant(client):
    # Arrange
    email = "newstudent@mergington.edu"

    # Act
    response = client.post("/activities/Chess Club/signup", params={"email": email})

    # Assert
    assert response.status_code == 200
    assert email in activities["Chess Club"]["participants"]


def test_signup_twice_is_rejected(client):
    # Arrange
    email = "michael@mergington.edu"  # already signed up

    # Act
    response = client.post("/activities/Chess Club/signup", params={"email": email})

    # Assert
    assert response.status_code == 400
    assert activities["Chess Club"]["participants"].count(email) == 1


def test_signup_unknown_activity_returns_404(client):
    # Act
    response = client.post("/activities/Unknown/signup", params={"email": "a@mergington.edu"})

    # Assert
    assert response.status_code == 404


def test_unregister_removes_participant(client):
    # Arrange
    email = "michael@mergington.edu"

    # Act
    response = client.delete("/activities/Chess Club/unregister", params={"email": email})

    # Assert
    assert response.status_code == 200
    assert email not in activities["Chess Club"]["participants"]


def test_unregister_not_signed_up_returns_400(client):
    # Act
    response = client.delete(
        "/activities/Chess Club/unregister", params={"email": "nobody@mergington.edu"}
    )

    # Assert
    assert response.status_code == 400


def test_unregister_unknown_activity_returns_404(client):
    # Act
    response = client.delete("/activities/Unknown/unregister", params={"email": "a@mergington.edu"})

    # Assert
    assert response.status_code == 404
