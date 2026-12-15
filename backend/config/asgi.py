import os
<<<<<<< HEAD
from django.core.asgi import get_asgi_application
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
application = get_asgi_application()
=======

from django.core.asgi import get_asgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
application = get_asgi_application()
>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
