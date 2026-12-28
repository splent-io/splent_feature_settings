from flask import has_request_context

from splent_io.splent_feature_settings.models import Setting
from splent_io.splent_feature_settings.repositories import SettingsRepository
from splent_framework.db import db
from splent_framework.services.BaseService import BaseService
from splent_framework.settings.settings_schema import (
    forget_stored_settings,
    stored_setting,
)


class SettingsService(BaseService):
    """Runtime key/value settings, editable from the admin (WP-options style)."""

    def __init__(self):
        super().__init__(SettingsRepository())

    def get(self, key, default=None):
        """The value stored under ``key``, or ``default`` without one.

        A page asks for many, so within a request the store is read once.
        """
        if has_request_context():
            value = stored_setting(key)
        else:
            s = Setting.query.filter_by(key=key).first()
            value = s.value if s is not None else None
        return default if value in (None, "") else value

    def set(self, key, value):
        s = Setting.query.filter_by(key=key).first()
        if s is None:
            s = Setting(key=key, value=value or "")
            db.session.add(s)
        else:
            s.value = value or ""
        db.session.commit()
        forget_stored_settings()
        return s

    def set_many(self, mapping):
        for key, value in mapping.items():
            s = Setting.query.filter_by(key=key).first()
            if s is None:
                db.session.add(Setting(key=key, value=value or ""))
            else:
                s.value = value or ""
        db.session.commit()
        forget_stored_settings()

    def all_dict(self):
        return {s.key: s.value for s in Setting.query.all()}
