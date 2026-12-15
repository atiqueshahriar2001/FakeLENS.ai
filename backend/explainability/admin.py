from django.contrib import admin
<<<<<<< HEAD
from .models import Explanation

=======

from .models import Explanation


>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
@admin.register(Explanation)
class ExplanationAdmin(admin.ModelAdmin):
    list_display = ("id", "detection_result", "explanation_source", "created_at")
    list_filter = ("explanation_source", "created_at")
    readonly_fields = ("detection_result", "lime_data", "shap_data",
                       "generated_explanation", "explanation_source", "notes", "created_at")
