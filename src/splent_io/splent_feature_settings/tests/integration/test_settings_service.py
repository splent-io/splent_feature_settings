"""SettingsService against the database: what the panel stores and what the
{{ setting() }} helper and get_config read back."""

from splent_io.splent_feature_settings.models import Setting
from splent_io.splent_feature_settings.services import SettingsService


def test_a_setting_nobody_stored_reads_as_the_default(clean_database):
    assert SettingsService().get("demo_label", "fallback") == "fallback"


def test_a_setting_stored_empty_reads_as_the_default(clean_database):
    # Empty is what the panel stores for "follow the environment".
    SettingsService().set("demo_label", "")

    assert SettingsService().get("demo_label", "fallback") == "fallback"


def test_a_stored_value_is_read_back(clean_database):
    SettingsService().set("demo_label", "Hello")

    assert SettingsService().get("demo_label", "fallback") == "Hello"


def test_setting_a_key_again_replaces_its_value_in_one_row(clean_database):
    service = SettingsService()
    service.set("demo_label", "first")
    service.set("demo_label", "second")

    assert [s.value for s in Setting.query.filter_by(key="demo_label")] == ["second"]


def test_none_is_stored_as_empty(clean_database):
    SettingsService().set("demo_label", None)

    assert Setting.query.filter_by(key="demo_label").one().value == ""


def test_set_many_creates_and_updates_together(clean_database):
    service = SettingsService()
    service.set("demo_a", "old")

    service.set_many({"demo_a": "new", "demo_b": "added", "demo_c": None})

    assert service.all_dict() == {"demo_a": "new", "demo_b": "added", "demo_c": ""}
