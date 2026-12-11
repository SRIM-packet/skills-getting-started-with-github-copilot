from copy import deepcopy

import pytest
from fastapi.testclient import TestClient

from src.app import activities, app


client = TestClient(app)
ACTIVITY_NAME = "Chess Club"


@pytest.fixture
def isolated_activity(monkeypatch):
    activity = deepcopy(activities[ACTIVITY_NAME])
    monkeypatch.setitem(activities, ACTIVITY_NAME, activity)
    return activity


def test_signup_adds_student_to_activity(isolated_activity):
    # Arrange
    email = "test-student@mergington.edu"

    # Act
    response = client.post(
        f"/activities/{ACTIVITY_NAME}/signup",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 200
    assert response.json() == {
        "message": f"Signed up {email} for {ACTIVITY_NAME}"
    }
    assert email in isolated_activity["participants"]


def test_signup_returns_404_for_unknown_activity():
    # Arrange
    activity_name = "Unknown Club"
    email = "test-student@mergington.edu"

    # Act
    response = client.post(
        f"/activities/{activity_name}/signup",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 404
    assert response.json() == {"detail": "Activity not found"}


def test_signup_returns_400_when_student_is_already_signed_up(isolated_activity):
    # Arrange
    email = isolated_activity["participants"][0]

    # Act
    response = client.post(
        f"/activities/{ACTIVITY_NAME}/signup",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 400
    assert response.json() == {"detail": "Student is already signed up"}


def test_unregister_removes_student_from_activity(isolated_activity):
    # Arrange
    email = isolated_activity["participants"][0]

    # Act
    response = client.delete(
        f"/activities/{ACTIVITY_NAME}/unregister",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 200
    assert response.json() == {
        "message": f"Unregistered {email} from {ACTIVITY_NAME}"
    }
    assert email not in isolated_activity["participants"]


def test_unregister_returns_404_for_unknown_activity():
    # Arrange
    activity_name = "Unknown Club"
    email = "test-student@mergington.edu"

    # Act
    response = client.delete(
        f"/activities/{activity_name}/unregister",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 404
    assert response.json() == {"detail": "Activity not found"}


def test_unregister_returns_400_when_student_is_not_signed_up(isolated_activity):
    # Arrange
    email = "not-signed-up@mergington.edu"

    # Act
    response = client.delete(
        f"/activities/{ACTIVITY_NAME}/unregister",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 400
    assert response.json() == {"detail": "Student is not signed up"}
