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


def _sidebar_for(test_app, email, role):
    """The panel sidebar's entries as the account with ``role`` sees them."""
    from flask_login import login_user

    from splent_framework.hooks.template_hooks import get_template_hooks

    with test_app.app_context():
        user = auth_models.User(
            email=email, password="secret12", role=role, active=True
        )
        db.session.add(user)
        db.session.commit()
        with test_app.test_request_context("/account"):
            login_user(user)
            return "".join(
                hook() for hook in get_template_hooks("layout.authenticated_sidebar")
            )


@pytest.mark.parametrize("role", ["user", "staff"])
def test_the_sidebar_offers_no_panel_the_account_cannot_open(
    test_client, test_app, role
):
    """Plain users and staff saw the entry and got a 403 on click."""
    html = _sidebar_for(test_app, f"{role}@example.com", role)
    assert 'href="/admin/settings"' not in html


def test_the_sidebar_offers_the_panel_to_an_administrator(test_client, test_app):
    html = _sidebar_for(test_app, "admin@example.com", "admin")
    assert 'href="/admin/settings"' in html


@pytest.mark.parametrize("path", ["/admin/settings", "/admin/settings/theme"])
def test_a_refused_account_gets_a_page_not_the_bare_forbidden(
    test_client, test_app, path
):
    """The framework draws the 403 inside the product's shell. Before, the
    panel answered with Werkzeug's unstyled page in English."""
    client = _sign_in(test_client, test_app, "reader@example.com", "user")
    response = client.get(path)
    html = response.get_data(as_text=True)

    assert response.status_code == 403
    assert "<title>403 Forbidden</title>" not in html
    assert 'name="robots" content="noindex, nofollow"' in html
