from django.db import models

<<<<<<< HEAD
class Explanation(models.Model):
=======

class Explanation(models.Model):
    """
    The XAI evidence for one DetectionResult.

    `lime_data` and `shap_data` hold [word, weight] pairs as returned by the
    explainers, with weights signed toward Real (class 1) — the same
    convention as `exp.as_list(label=1)` in the notebook. Empty lists mean the
    method did not run; they are never filled with placeholder values.
    """

>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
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
<<<<<<< HEAD
=======
    
    
>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
    notes = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("-created_at",)

    def __str__(self):
        return f"Explanation for result {self.detection_result_id}"
