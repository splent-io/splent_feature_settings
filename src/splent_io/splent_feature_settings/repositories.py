from splent_io.splent_feature_settings.models import Setting
from splent_framework.repositories.BaseRepository import BaseRepository


class SettingsRepository(BaseRepository):
    def __init__(self):
        super().__init__(Setting)

    def by_key(self, key) -> Setting | None:
        return Setting.query.filter_by(key=key).first()

    def all(self) -> list[Setting]:
        return Setting.query.all()
