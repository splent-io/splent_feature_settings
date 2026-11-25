"""Saving a feature's settings from its panel.

A field submitted as it is in force below the panel (as the product's
environment sets it, or else at the feature's default) is stored empty, so a
later change to the environment or to the default still reaches the site; a
field changed in the panel is stored and wins. Each field says where its
value comes from.
"""

import pytest

from splent_framework.settings import settings_schema

auth_models = pytest.importorskip("splent_io.splent_feature_auth.models")
from splent_framework.db import db  # noqa: E402

FIELDS = [
    {"key": "flag", "type": "bool", "default": False, "label": "Flag"},
    {"key": "limit", "type": "int", "default": 10, "label": "Limit"},
    {"key": "label", "type": "text", "default": "Plain", "label": "Label"},
    {"key": "notify", "type": "bool", "default": True, "label": "Notify"},
]


@pytest.fixture
def demo(monkeypatch):
    """A feature "demo" with three settings, for the length of the test."""
    monkeypatch.setattr(settings_schema, "_schemas", dict(settings_schema._schemas))
    settings_schema.register_settings("demo", "Demo", FIELDS)


@pytest.fixture
def admin(test_client, test_app):
    with test_app.app_context():
        db.session.add(
            auth_models.User(
                email="admin@example.com",
                password="secret12",
                role="admin",
                active=True,
            )
        )
        db.session.commit()
    test_client.post(
        "/login", data={"email": "admin@example.com", "password": "secret12"}
    )
    return test_client


def _stored(test_app):
    from splent_io.splent_feature_settings.services import SettingsService

    with test_app.app_context():
        return SettingsService().all_dict()


def test_a_feature_without_settings_has_no_panel(admin, demo):
    assert admin.get("/admin/settings/nothing_here").status_code == 404


def test_what_is_typed_is_stored(admin, demo, test_app):
    response = admin.post(
        "/admin/settings/demo",
        data={"flag": "on", "limit": "20", "label": " Hello ", "notify": "on"},
    )

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/admin/settings/demo")
    assert _stored(test_app) == {
        "demo_flag": "1",
        "demo_limit": "20",
        "demo_label": "Hello",
        "demo_notify": "",
    }


def test_unticking_a_box_that_defaults_on_stores_off(admin, demo, test_app):
    admin.post("/admin/settings/demo", data={"limit": "10", "label": "Plain"})

    assert _stored(test_app)["demo_notify"] == "0"


def test_a_form_saved_as_it_came_stores_nothing(admin, demo, test_app):
    """Every field at its default: saving froze them all, every box included,
    and the panel then said each was set here."""
    admin.post(
        "/admin/settings/demo", data={"limit": "10", "label": "Plain", "notify": "on"}
    )

    assert set(_stored(test_app).values()) == {""}


def test_a_value_left_as_the_environment_sets_it_is_stored_empty(
    admin, demo, test_app, monkeypatch
):
    monkeypatch.setitem(test_app.config, "DEMO_LABEL", "From the environment")
    monkeypatch.setitem(test_app.config, "DEMO_FLAG", True)
    monkeypatch.setitem(test_app.config, "DEMO_LIMIT", 30)

    admin.post(
        "/admin/settings/demo",
        data={
            "flag": "on",
            "limit": "30",
            "label": "From the environment",
            "notify": "on",
        },
    )

    assert set(_stored(test_app).values()) == {""}


def test_a_value_changed_from_the_environments_is_stored(
    admin, demo, test_app, monkeypatch
):
    monkeypatch.setitem(test_app.config, "DEMO_LABEL", "From the environment")

    admin.post("/admin/settings/demo", data={"limit": "10", "label": "Typed here"})

    assert _stored(test_app)["demo_label"] == "Typed here"


@pytest.mark.usefixtures("in_english")
def test_each_field_says_where_its_value_comes_from(admin, demo, test_app, monkeypatch):
    monkeypatch.setitem(test_app.config, "DEMO_LIMIT", 30)
    admin.post(
        "/admin/settings/demo",
        data={"limit": "30", "label": "Typed here", "notify": "on"},
    )

    html = admin.get("/admin/settings/demo").get_data(as_text=True)

    # label: typed in the panel; limit: left as the environment sets it;
    # flag and notify: left at their defaults, with no note.
    assert html.count("Set here, overriding the product configuration.") == 1
    assert "Currently set by the product configuration (DEMO_LIMIT)" in html
    assert 'value="Typed here"' in html
