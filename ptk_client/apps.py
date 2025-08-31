from django.apps import AppConfig


class PtkClientConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'ptk_client'

    def ready(self):
        """Démarre le consumer RabbitMQ quand l'app est prête"""
        import os
        if os.environ.get('RUN_MAIN', None) != 'true':
            from .rabbitmq import start_consumer_thread
            start_consumer_thread()
