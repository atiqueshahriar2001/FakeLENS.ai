import logging
import os
<<<<<<< HEAD
=======

>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
from django.apps import AppConfig
from django.conf import settings

log = logging.getLogger("fakelens.ai_engine")
<<<<<<< HEAD
=======


>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
class AiEngineConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "ai_engine"
    verbose_name = "AI engine"

    def ready(self):
<<<<<<< HEAD
        import sys

=======
        """
        Reports what is on disk at boot, and optionally loads it.

        Classifier loading is optional because four checkpoints use substantial
        RAM. FLAN-T5 generation is preloaded by default so its status is accurate
        before the first request; set FAKELENS_PRELOAD_GENERATION=False to defer it.
        """
        import sys

        
        
>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
        command = sys.argv[1] if len(sys.argv) > 1 else ""
        skip_preload = command in {
            "check", "makemigrations", "migrate", "collectstatic", "test",
            "check_models", "createsuperuser", "shell", "flush",
        }
<<<<<<< HEAD
=======
        
        
        
>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
        if command == "runserver" and os.environ.get("RUN_MAIN") != "true":
            skip_preload = True

        from . import loader

        try:
            available = loader.available_models()
<<<<<<< HEAD
        except Exception as exc:
=======
        except Exception as exc:  
>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
            log.warning("Could not inspect the model directory: %s", exc)
            available = []

        model_dir = settings.FAKELENS["MODEL_DIR"]
        if available:
            log.info("Trained checkpoints found in %s: %s", model_dir, ", ".join(available))
        else:
            log.warning(
                "No trained checkpoints found in %s. Detection requests will return "
                "503 with the missing path until the notebook's models/ folders are "
                "copied there. Run: python manage.py check_models",
                model_dir,
            )

        if settings.FAKELENS.get("PRELOAD_MODELS") and available and not skip_preload:
            log.info("FAKELENS_PRELOAD_MODELS is on; loading now.")
            loader.preload()

<<<<<<< HEAD
        if settings.FAKELENS.get("PRELOAD_GENERATION", False) and not skip_preload:
=======
        if settings.FAKELENS.get("PRELOAD_GENERATION", True) and not skip_preload:
>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
            from . import generation

            log.info("FAKELENS_PRELOAD_GENERATION is on; loading FLAN-T5 now.")
            generation.preload()
