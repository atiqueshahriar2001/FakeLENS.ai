from rest_framework import serializers
from .models import Explanation

class ExplanationSerializer(serializers.ModelSerializer):
    lime = serializers.JSONField(source="lime_data", read_only=True)
    shap = serializers.JSONField(source="shap_data", read_only=True)

    class Meta:
        model = Explanation
        fields = (
            "id",
            "lime",
            "shap",
            "generated_explanation",
            "explanation_source",
            "notes",
            "created_at",
        )
        read_only_fields = fields
