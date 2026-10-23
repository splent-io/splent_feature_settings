"""settings injects a single "Settings" entry into the admin sidebar, which
lists every feature that declared a settings schema (via register_settings).
Only the accounts the panel lets in see it.
"""

from flask import request, url_for
from flask_babel import gettext as _
from flask_login import current_user

from splent_framework.hooks.template_hooks import register_template_hook
from splent_io.splent_feature_settings.routes import PANEL_ROLES


def _may_open_the_panel() -> bool:
    """Whether the signed-in account gets past the panel's gate.

    The same three questions ``role_required(*PANEL_ROLES)`` asks, so the
    sidebar never offers a door that answers 403: plain users and staff used
    to see the entry and be refused on click.
    """
    return bool(
        getattr(current_user, "is_authenticated", False)
        and getattr(current_user, "active", False)
        and getattr(current_user, "role", None) in PANEL_ROLES
    )


def settings_admin_link():
    if not _may_open_the_panel():
        return ""
    active = (
        "active"
        if request.endpoint and request.endpoint.startswith("settings.admin")
        else ""
    )
    return (
        f'<li class="sidebar-item {active}">'
        f'<a class="sidebar-link" href="{url_for("settings.admin_index")}">'
        '<i class="align-middle" data-feather="settings"></i> '
        f'<span class="align-middle">{_("Settings")}</span>'
        "</a>"
        "</li>"
    )


# The same entry is in the menu registry (see _register_menu in __init__.py).
# This hook stays for one minor, for the shells that still render the slot
# instead of the registry.
register_template_hook("layout.authenticated_sidebar", settings_admin_link)
