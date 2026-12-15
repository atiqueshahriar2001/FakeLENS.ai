import os
<<<<<<< HEAD
from django.core.wsgi import get_wsgi_application
=======

from django.core.wsgi import get_wsgi_application

>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
application = get_wsgi_application()
