import pytest


ACTIVITY = "Chess Club"
EXISTING_EMAIL = "existing@mergington.edu"
NEW_EMAIL = "new.student@mergington.edu"


def test_root_redirects_to_static_index(client):
    response = client.get("/", follow_redirects=False)

    assert response.status_code == 307
    assert response.headers["location"] == "/static/index.html"


def test_get_activities(client):
    response = client.get("/activities")

    assert response.status_code == 200
    assert response.json() == {
        ACTIVITY: {
            "description": "Play chess",
            "schedule": "Fridays",
            "max_participants": 12,
            "participants": [EXISTING_EMAIL],
        }
    }


def test_signup_adds_participant(client):
    response = client.post(
        f"/activities/{ACTIVITY}/signup", params={"email": NEW_EMAIL}
    )

    assert response.status_code == 200
    assert response.json() == {"message": f"Signed up {NEW_EMAIL} for {ACTIVITY}"}
    assert client.get("/activities").json()[ACTIVITY]["participants"] == [
        EXISTING_EMAIL,
        NEW_EMAIL,
    ]


@pytest.mark.parametrize(
    ("activity", "email", "status", "detail"),
    [
        (ACTIVITY, EXISTING_EMAIL, 400, "Student already signed up for this activity"),
        ("Unknown Club", NEW_EMAIL, 404, "Activity not found"),
    ],
)
def test_signup_errors(client, activity, email, status, detail):
    response = client.post(
        f"/activities/{activity}/signup", params={"email": email}
    )

    assert response.status_code == status
    assert response.json() == {"detail": detail}
    assert client.get("/activities").json()[ACTIVITY]["participants"] == [EXISTING_EMAIL]


def test_unregister_removes_participant(client):
    response = client.delete(
        f"/activities/{ACTIVITY}/participants", params={"email": EXISTING_EMAIL}
    )

    assert response.status_code == 200
    assert response.json() == {
        "message": f"Unregistered {EXISTING_EMAIL} from {ACTIVITY}"
    }
    assert client.get("/activities").json()[ACTIVITY]["participants"] == []


@pytest.mark.parametrize(
    ("activity", "email", "detail"),
    [
        (ACTIVITY, NEW_EMAIL, "Student is not signed up for this activity"),
        ("Unknown Club", EXISTING_EMAIL, "Activity not found"),
    ],
)
def test_unregister_errors(client, activity, email, detail):
    response = client.delete(
        f"/activities/{activity}/participants", params={"email": email}
    )

    assert response.status_code == 404
    assert response.json() == {"detail": detail}
    assert client.get("/activities").json()[ACTIVITY]["participants"] == [EXISTING_EMAIL]


@pytest.mark.parametrize(
    ("method", "path"),
    [
        ("POST", f"/activities/{ACTIVITY}/signup"),
        ("DELETE", f"/activities/{ACTIVITY}/participants"),
    ],
)
def test_missing_email_is_rejected(client, method, path):
    response = client.request(method, path)

    assert response.status_code == 422
    assert any(
        error["loc"] == ["query", "email"]
        for error in response.json()["detail"]
    )
    assert client.get("/activities").json()[ACTIVITY]["participants"] == [EXISTING_EMAIL]
