"""The settings panel's entry in the application shell's menu registry.

settings registers it in the Administration section without naming any
roles, so it takes the ones role_required gives the panel and shows to
exactly the accounts the panel lets in.
"""

from types import SimpleNamespace

import pytest
from flask import Flask
from flask_login import LoginManager, login_user

import splent_io.splent_feature_settings.routes  # noqa: F401  (the gated screens)
from splent_framework.nav.menu_registry import clear_menus, get_menu_items, menu
from splent_io.splent_feature_settings import init_feature, settings_bp


class _Account(SimpleNamespace):
    is_authenticated = True
    is_anonymous = False

    @property
    def is_active(self):
        return self.active

    def get_id(self):
        return str(self.id)


@pytest.fixture
def app(no_access_policies):
    clear_menus()
    app = Flask(__name__)
    app.config.update(SECRET_KEY="test", TESTING=True)
    LoginManager(app).user_loader(lambda account_id: None)
    app.register_blueprint(settings_bp)
    init_feature(app)
    yield app
    clear_menus()


def _entries(app, path="/admin/settings", account=None):
    with app.test_request_context(path):
        if account is not None:
            login_user(account, force=True)
        return menu("admin")


def test_the_entry_opens_the_panel_from_the_administration_section(app):
    (item,) = [item for item in get_menu_items() if item.key == "settings"]

    assert item.endpoint == "settings.admin_index"
    assert item.section == "admin"
    assert item.order == 30
    assert item.icon == "settings"
    assert item.roles is None


def test_an_administrator_sees_it(app):
    account = _Account(id=1, role="admin", active=True)

    assert [entry["key"] for entry in _entries(app, account=account)] == ["settings"]


@pytest.mark.parametrize(
    "account",
    [
        _Account(id=2, role="user", active=True),
        _Account(id=3, role="staff", active=True),
        _Account(id=4, role="admin", active=False),
        None,
    ],
    ids=["user", "staff", "inactive admin", "anonymous"],
)
def test_an_account_the_panel_refuses_does_not_see_it(app, account):
    assert _entries(app, account=account) == []


def test_it_is_current_on_a_feature_form_too(app):
    account = _Account(id=1, role="admin", active=True)

    (entry,) = _entries(app, path="/admin/settings/media", account=account)

    assert entry["active"] is True
