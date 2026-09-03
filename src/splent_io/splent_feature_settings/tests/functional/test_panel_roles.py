"""Who may open the settings panel.

Every signed-in account used to get in, including the plain readers a wiki
creates for its students, and a reader could change what the whole site
shows. The panel is for administrators.
"""

import pytest

auth_models = pytest.importorskip("splent_io.splent_feature_auth.models")
from splent_framework.db import db  # noqa: E402


def _sign_in(test_client, test_app, email, role):
    with test_app.app_context():
        user = auth_models.User(
            email=email, password="secret12", role=role, active=True
        )
        db.session.add(user)
        db.session.commit()
    test_client.post("/login", data={"email": email, "password": "secret12"})
    return test_client


@pytest.mark.parametrize("path", ["/admin/settings", "/admin/settings/theme"])
def test_a_plain_account_is_refused(test_client, test_app, path):
    client = _sign_in(test_client, test_app, "reader@example.com", "user")
    assert client.get(path).status_code == 403


@pytest.mark.parametrize("path", ["/admin/settings", "/admin/settings/theme"])
def test_staff_is_refused_too(test_client, test_app, path):
    client = _sign_in(test_client, test_app, "staff@example.com", "staff")
    assert client.get(path).status_code == 403


def test_an_administrator_gets_in(test_client, test_app):
    client = _sign_in(test_client, test_app, "admin@example.com", "admin")
    assert client.get("/admin/settings").status_code == 200


def test_anonymous_is_sent_to_login(test_client):
    response = test_client.get("/admin/settings")
    assert response.status_code in (302, 401)
