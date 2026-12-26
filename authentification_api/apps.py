from django.apps import AppConfig


class AuthentificationApiConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'authentification_api'

    def ready(self):
        from . import signals  # noqa: F401