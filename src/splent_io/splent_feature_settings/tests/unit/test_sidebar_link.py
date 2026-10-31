"""Who sees the Settings entry in the panel sidebar.

The panel is for administrators (``splent_framework.roles.ADMIN_ROLES``) and the link was
drawn for every signed-in account. In the marketplace rehearsal a plain user
and a staff member both saw it and got a 403 on click. The link and the gate
now ask the same question.
"""

from types import SimpleNamespace

import pytest
from flask import Blueprint, Flask
from flask_babel import Babel

from splent_io.splent_feature_settings import hooks


def _account(role, active=True, authenticated=True):
    return SimpleNamespace(role=role, active=active, is_authenticated=authenticated)


@pytest.fixture
def app():
    app = Flask(__name__)
    Babel(app)
    bp = Blueprint("settings", __name__)
    bp.add_url_rule("/admin/settings", "admin_index", lambda: "")
    app.register_blueprint(bp)
    return app


def test_an_administrator_sees_the_link(app, monkeypatch):
    monkeypatch.setattr(hooks, "current_user", _account("admin"))
    with app.test_request_context("/admin"):
        assert 'href="/admin/settings"' in hooks.settings_admin_link()


@pytest.mark.parametrize(
    "account",
    [
        _account("user"),
        _account("staff"),
        _account(None),
        _account("admin", active=False),
        _account("admin", authenticated=False),
        SimpleNamespace(is_authenticated=False),
    ],
)
def test_an_account_the_panel_refuses_does_not_see_it(app, monkeypatch, account):
    monkeypatch.setattr(hooks, "current_user", account)
    with app.test_request_context("/account"):
        assert hooks.settings_admin_link() == ""


def test_the_link_follows_the_roles_the_route_allows(app, monkeypatch):
    monkeypatch.setattr(hooks, "ADMIN_ROLES", ("admin", "editor"))
    monkeypatch.setattr(hooks, "current_user", _account("editor"))
    with app.test_request_context("/admin"):
        assert 'href="/admin/settings"' in hooks.settings_admin_link()
