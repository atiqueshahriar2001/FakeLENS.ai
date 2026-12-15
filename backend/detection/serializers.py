from django.conf import settings
from rest_framework import serializers
<<<<<<< HEAD
from ai_engine.registry import MODELS
from explainability.serializers import ExplanationSerializer
from .models import DetectionResult
from .preprocessing import max_chars

=======

from ai_engine.registry import MODELS
from explainability.serializers import ExplanationSerializer

from .models import DetectionResult
from .preprocessing import max_chars


>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
class DetectionResultSerializer(serializers.ModelSerializer):
    explanation = ExplanationSerializer(read_only=True)
    model_label = serializers.SerializerMethodField()

    class Meta:
        model = DetectionResult
        fields = (
            "id",
            "original_text",
            "predicted_label",
            "fake_probability",
            "real_probability",
            "confidence",
            "model_name",
            "model_label",
            "detected_language",
            "processing_time",
            "created_at",
            "explanation",
        )
        read_only_fields = fields

    def get_model_label(self, obj):
        return MODELS.get(obj.model_name, {}).get("label", obj.model_name)

<<<<<<< HEAD
class DetectionResultListSerializer(serializers.ModelSerializer):
=======

class DetectionResultListSerializer(serializers.ModelSerializer):
    """Lighter shape for /history/: no explanation payload, excerpt only."""

>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
    model_label = serializers.SerializerMethodField()
    original_text = serializers.CharField(source="excerpt", read_only=True)

    class Meta:
        model = DetectionResult
        fields = (
            "id",
            "original_text",
            "predicted_label",
            "fake_probability",
            "real_probability",
            "confidence",
            "model_name",
            "model_label",
            "detected_language",
            "processing_time",
            "created_at",
        )
        read_only_fields = fields

    def get_model_label(self, obj):
        return MODELS.get(obj.model_name, {}).get("label", obj.model_name)

<<<<<<< HEAD
class AnalyzeSerializer(serializers.Serializer):
=======

class AnalyzeSerializer(serializers.Serializer):
    """
    Input for POST /api/detection/analyze/.

    Accepts either `text` or a plain-text `file` upload. Validation happens
    here so no oversized or undecodable payload reaches a transformer.
    """

>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
    text = serializers.CharField(required=False, allow_blank=True, trim_whitespace=False)
    file = serializers.FileField(required=False)
    model = serializers.ChoiceField(
        choices=list(MODELS) + ["auto"], required=False, default="auto"
    )
    conversation = serializers.IntegerField(required=False, allow_null=True)
    explain = serializers.BooleanField(required=False, default=True)

    ALLOWED_SUFFIXES = (".txt", ".md")

    def validate_file(self, upload):
        limit_kb = settings.FAKELENS.get("MAX_UPLOAD_KB", 1024)
        if upload.size > limit_kb * 1024:
            raise serializers.ValidationError(
                f"That file is {upload.size // 1024} KB. The limit is {limit_kb} KB."
            )
        name = (upload.name or "").lower()
        if not name.endswith(self.ALLOWED_SUFFIXES):
            raise serializers.ValidationError(
                "Only plain-text files are accepted (" + ", ".join(self.ALLOWED_SUFFIXES) + ")."
            )
        try:
            decoded = upload.read().decode("utf-8-sig")
        except UnicodeDecodeError:
            raise serializers.ValidationError(
                "That file is not valid UTF-8 text. Export it as UTF-8 and try again."
            )
        finally:
            upload.seek(0)
        self._decoded_file = decoded
        return upload

    def validate(self, attrs):
        text = (attrs.get("text") or "").strip()
        if not text and attrs.get("file"):
            text = getattr(self, "_decoded_file", "").strip()
        if not text:
            raise serializers.ValidationError(
                {"text": "Provide the article text, or attach a .txt/.md file."}
            )
        limit = max_chars()
        if len(text) > limit:
            raise serializers.ValidationError(
                {"text": f"That is {len(text)} characters. The limit is {limit}."}
            )
        if len(text) < 2:
            raise serializers.ValidationError({"text": "That is too short to analyse."})
        attrs["text"] = text
        return attrs
