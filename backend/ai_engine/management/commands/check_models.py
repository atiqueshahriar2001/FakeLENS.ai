<<<<<<< HEAD
from django.conf import settings
from django.core.management.base import BaseCommand
from ai_engine import generation, loader
from ai_engine.registry import LABEL2ID, MODELS

=======
"""
`python manage.py check_models`

Prints exactly which trained checkpoints are present, which are missing, and
what the generative layer can do. Run this before trusting /api/detection/.
"""
from django.conf import settings
from django.core.management.base import BaseCommand

from ai_engine import generation, loader
from ai_engine.registry import LABEL2ID, MODELS


>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
class Command(BaseCommand):
    help = "Report the availability of the trained models and the generative layer."

    def add_arguments(self, parser):
        parser.add_argument(
            "--load",
            action="store_true",
            help="Actually load each available checkpoint and FLAN-T5 (slow, uses real memory).",
        )

    def handle(self, *args, **options):
        conf = settings.FAKELENS
        self.stdout.write(self.style.MIGRATE_HEADING("FakeLENS.ai model check"))
        self.stdout.write(f"  Model directory : {conf['MODEL_DIR']}")
        self.stdout.write(f"  Max length      : {conf['MAX_LEN']} tokens")
        self.stdout.write(f"  Label mapping   : {LABEL2ID}")

        try:
            device = loader.get_device()
            self.stdout.write(f"  Device          : {device}")
        except Exception as exc:
            self.stdout.write(self.style.ERROR(f"  Device          : unavailable ({exc})"))

        self.stdout.write("")
        status = loader.checkpoint_status()
        ok = 0
        for key in MODELS:
            info = status[key]
            if info["available"]:
                ok += 1
                self.stdout.write(self.style.SUCCESS(f"  [ready]   {info['label']:<26} {info['path']}"))
            else:
                self.stdout.write(self.style.ERROR(f"  [MISSING] {info['label']:<26} {info['path']}"))
                self.stdout.write(f"            missing: {', '.join(info['missing'])}")
                self.stdout.write(f"            expected: the notebook's models_compact/{key}/ folder (or an old save_pretrained() folder)")

        self.stdout.write("")
        if options["load"]:
            for key in loader.available_models():
                try:
                    loader.load(key)
                    self.stdout.write(self.style.SUCCESS(f"  loaded {key}"))
                except Exception as exc:
                    self.stdout.write(self.style.ERROR(f"  failed to load {key}: {exc}"))
            if generation.preload():
                self.stdout.write(self.style.SUCCESS("  loaded FLAN-T5"))
            else:
                self.stdout.write(self.style.ERROR("  failed to load FLAN-T5"))
            self.stdout.write("")

        gen = generation.generation_status()
        self.stdout.write(self.style.MIGRATE_HEADING("Generative layer"))
        for k, v in gen.items():
            self.stdout.write(f"  {k}: {v}")

        self.stdout.write("")
        if ok == 0:
            self.stdout.write(self.style.ERROR(
                "No classifier is available. /api/detection/analyze/ will return 503 "
                "naming the missing path — it will not invent a prediction."
            ))
        elif ok < len(MODELS):
            self.stdout.write(self.style.WARNING(
                f"{ok} of {len(MODELS)} checkpoints are available. Requests for the "
                "others will return 503."
            ))
        else:
            self.stdout.write(self.style.SUCCESS("All four checkpoints are available."))
