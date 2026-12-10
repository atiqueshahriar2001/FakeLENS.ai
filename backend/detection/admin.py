from django.contrib import admin

from .models import DetectionResult


@admin.register(DetectionResult)
class DetectionResultAdmin(admin.ModelAdmin):
    list_display = (
        "id", "user", "predicted_label", "confidence",
        "model_name", "detected_language", "created_at",
    )
    list_filter = ("predicted_label", "model_name", "detected_language", "created_at")
    search_fields = ("original_text", "user__username")
    readonly_fields = tuple(
        f.name for f in DetectionResult._meta.fields
    )  
