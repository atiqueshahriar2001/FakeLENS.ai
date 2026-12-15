#!/usr/bin/env python
<<<<<<< HEAD
import os
import sys

=======
"""Django's command-line utility for administrative tasks."""
import os
import sys


>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
def main():
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Couldn't import Django. Is it installed and is your virtual "
            "environment active? Try: pip install -r requirements.txt"
        ) from exc
    execute_from_command_line(sys.argv)

<<<<<<< HEAD
=======

>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
if __name__ == "__main__":
    main()
