from django.apps import AppConfig
import os

class MyAppConfig(AppConfig):
    name = 'my_app'
    verbose_name = "My Application"
    path = os.path.join(os.path.dirname(__file__), 'my_app')  # Atur path ke lokasi yang benar

