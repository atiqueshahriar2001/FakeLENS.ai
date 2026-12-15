from django.db import models

class Explanation(models.Model):
    class Source(models.TextChoices):
        FLAN_T5 = "FLAN-T5", "FLAN-T5"
        TEMPLATE = "template", "Evidence template"

    detection_result = models.OneToOneField(
        "detection.DetectionResult",
        on_delete=models.CASCADE,
        related_name="explanation",
    )
    lime_data = models.JSONField(default=list, blank=True)
    shap_data = models.JSONField(default=list, blank=True)
    generated_explanation = models.TextField(blank=True)
    explanation_source = models.CharField(
        max_length=16, choices=Source.choices, blank=True
    )
    notes = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("-created_at",)

    def __str__(self):
        return f"Explanation for result {self.detection_result_id}"
