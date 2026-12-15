import logging
import os
from django.apps import AppConfig
from django.conf import settings

log = logging.getLogger("fakelens.ai_engine")
class AiEngineConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "ai_engine"
    verbose_name = "AI engine"

    def ready(self):
        import sys

        command = sys.argv[1] if len(sys.argv) > 1 else ""
        skip_preload = command in {
            "check", "makemigrations", "migrate", "collectstatic", "test",
            "check_models", "createsuperuser", "shell", "flush",
        }
        if command == "runserver" and os.environ.get("RUN_MAIN") != "true":
            skip_preload = True

        from . import loader

        try:
            available = loader.available_models()
        except Exception as exc:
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

        if settings.FAKELENS.get("PRELOAD_GENERATION", False) and not skip_preload:
            from . import generation

            log.info("FAKELENS_PRELOAD_GENERATION is on; loading FLAN-T5 now.")
            generation.preload()
