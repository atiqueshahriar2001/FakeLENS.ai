from django.conf import settings
from django.db import models
<<<<<<< HEAD
from ai_engine.registry import MODELS

class DetectionResult(models.Model):
=======

from ai_engine.registry import MODELS


class DetectionResult(models.Model):
    """
    One classifier run, stored verbatim.

    These are the model's own numbers. They are never recomputed or rounded
    into a different verdict after the fact, and `predicted_label` is always
    the argmax of the two probabilities below.
    """

>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
    class Label(models.TextChoices):
        FAKE = "Fake", "Likely Fake"
        REAL = "Real", "Likely Real"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="detection_results",
    )
<<<<<<< HEAD
=======
    
>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
    message = models.OneToOneField(
        "chatbot.Message",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="detection_result",
    )
    original_text = models.TextField()
    predicted_label = models.CharField(max_length=8, choices=Label.choices)
    fake_probability = models.FloatField()
    real_probability = models.FloatField()
    confidence = models.FloatField(help_text="Winning class probability — model certainty, not accuracy.")
    model_name = models.CharField(
        max_length=32,
        choices=[(k, v["label"]) for k, v in MODELS.items()],
    )
    detected_language = models.CharField(max_length=16)
    processing_time = models.FloatField(help_text="Seconds spent in the forward pass.")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
<<<<<<< HEAD
=======
        
        
>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
        ordering = ("-created_at", "-id")
        indexes = [
            models.Index(fields=["user", "-created_at"]),
            models.Index(fields=["user", "predicted_label"]),
        ]

    def __str__(self):
        return f"{self.predicted_label} ({self.confidence:.2f}) via {self.model_name}"

    @property
    def excerpt(self):
        return self.original_text[:160]
