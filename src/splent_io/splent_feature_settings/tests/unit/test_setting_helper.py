"""The {{ setting(key, default) }} template helper never breaks a page: a
store that cannot be read gives the default."""

from unittest.mock import patch

from splent_io.splent_feature_settings import inject_context_vars


def test_the_helper_answers_what_the_service_holds():
    with patch("splent_io.splent_feature_settings.service_proxy") as proxy:
        proxy.return_value.get.return_value = "Hello"
        setting = inject_context_vars(None)["setting"]

        assert setting("demo_label", "fallback") == "Hello"
    proxy.return_value.get.assert_called_once_with("demo_label", "fallback")


def test_a_store_that_cannot_be_read_gives_the_default():
    with patch("splent_io.splent_feature_settings.service_proxy") as proxy:
        proxy.return_value.get.side_effect = RuntimeError("no database")
        setting = inject_context_vars(None)["setting"]

        assert setting("demo_label", "fallback") == "fallback"
