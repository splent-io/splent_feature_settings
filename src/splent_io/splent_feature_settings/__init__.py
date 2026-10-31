from splent_framework.blueprints.base_blueprint import create_blueprint
from splent_framework.services.service_locator import register_service, service_proxy

from splent_io.splent_feature_settings.services import SettingsService

settings_bp = create_blueprint(__name__)


def init_feature(app):
    register_service(app, "SettingsService", SettingsService)
    _register_menu()


def _register_menu():
    """The settings panel's entry in the Administration section.

    No roles here: the entry takes the ones role_required gives the panel
    (splent_framework.roles.ADMIN_ROLES), so it shows to exactly the accounts the panel lets
    in. It is current on the list and on each feature's form. The
    layout.authenticated_sidebar hook in hooks.py draws the same entry for
    the shells that still render slots; it stays for one minor, and a shell
    draws one or the other, never both.
    """
    from flask_babel import lazy_gettext as _l
    from splent_framework.nav.menu_registry import register_menu_item

    register_menu_item(
        "settings",
        _l("Settings"),
        endpoint="settings.admin_index",
        icon="settings",
        section="admin",
        order=30,
        match="settings.admin",
    )


def inject_context_vars(app):
    # {{ setting('key', default) }} — read a runtime, admin-editable setting,
    # falling back to the given default. Safe to call even mid-request.
    def setting(key, default=""):
        try:
            return service_proxy("SettingsService").get(key, default)
        except Exception:
            return default

    return {"setting": setting}
