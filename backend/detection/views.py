from django.db.models import Avg, Count
from django.db.models.functions import TruncDate
from rest_framework import status
from rest_framework.generics import ListAPIView, RetrieveAPIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
<<<<<<< HEAD
=======

>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
from ai_engine import generation, loader
from ai_engine.registry import LABEL2ID, MODELS
from chatbot.models import Conversation
from chatbot.orchestration import analyse_text
from config.throttling import DetectionThrottle
<<<<<<< HEAD
=======

>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
from .language import describe
from .models import DetectionResult
from .serializers import (
    AnalyzeSerializer,
    DetectionResultListSerializer,
    DetectionResultSerializer,
)

<<<<<<< HEAD
class AnalyzeView(APIView):
=======

class AnalyzeView(APIView):
    """
    POST /api/detection/analyze/

    Body: { text | file, model?, conversation?, explain? }

    Returns the full DetectionResult with its explanation. If no usable
    checkpoint is installed this returns 503 naming the path that was
    searched — never a substituted or simulated prediction.
    """

>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
    permission_classes = [IsAuthenticated]
    throttle_classes = [DetectionThrottle]

    def post(self, request):
        payload = AnalyzeSerializer(data=request.data)
        payload.is_valid(raise_exception=True)
        data = payload.validated_data

        conversation = None
        if data.get("conversation"):
            conversation = Conversation.objects.filter(
                pk=data["conversation"], user=request.user
            ).first()
            if conversation is None:
                return Response(
                    {"detail": "That conversation does not exist."},
                    status=status.HTTP_404_NOT_FOUND,
                )

        result = analyse_text(
            request.user,
            data["text"],
            requested_model=data.get("model") or "auto",
            explain=data.get("explain", True),
        )
        if conversation:
            conversation.touch()

        return Response(
            DetectionResultSerializer(result).data, status=status.HTTP_201_CREATED
        )

<<<<<<< HEAD
class DetectionHistoryView(ListAPIView):
=======

class DetectionHistoryView(ListAPIView):
    """GET /api/detection/history/ — only the requesting user's results."""

>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
    serializer_class = DetectionResultListSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        qs = DetectionResult.objects.filter(user=self.request.user)
        label = self.request.query_params.get("label")
        if label in dict(DetectionResult.Label.choices):
            qs = qs.filter(predicted_label=label)
        language = self.request.query_params.get("language")
        if language:
            qs = qs.filter(detected_language=language)
        search = self.request.query_params.get("q")
        if search:
            qs = qs.filter(original_text__icontains=search)
        return qs

<<<<<<< HEAD
class DetectionResultDetailView(RetrieveAPIView):
=======

class DetectionResultDetailView(RetrieveAPIView):
    """GET /api/detection/results/{id}/"""

>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
    serializer_class = DetectionResultSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return DetectionResult.objects.filter(user=self.request.user).select_related(
            "explanation"
        )

<<<<<<< HEAD
class AnalyticsOverviewView(APIView):
=======

class AnalyticsOverviewView(APIView):
    """
    GET /api/analytics/overview/

    Counts describe what the classifiers predicted on this user's own
    submissions. They are not a measure of model accuracy, and not a measure
    of how much misinformation exists.
    """

>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
    permission_classes = [IsAuthenticated]

    def get(self, request):
        qs = DetectionResult.objects.filter(user=request.user)
        total = qs.count()

        by_label = dict(
            qs.values_list("predicted_label").annotate(n=Count("id")).values_list(
                "predicted_label", "n"
            )
        )
        by_language = dict(
            qs.values_list("detected_language").annotate(n=Count("id")).values_list(
                "detected_language", "n"
            )
        )
        by_model = dict(
            qs.values_list("model_name").annotate(n=Count("id")).values_list(
                "model_name", "n"
            )
        )
        recent = [
            {"date": row["day"].isoformat(), "count": row["n"]}
            for row in qs.annotate(day=TruncDate("created_at"))
            .values("day")
            .annotate(n=Count("id"))
            .order_by("-day")[:14]
            if row["day"]
        ]

        return Response(
            {
                "total_analyses": total,
                "fake_count": by_label.get(DetectionResult.Label.FAKE, 0),
                "real_count": by_label.get(DetectionResult.Label.REAL, 0),
                "unscored_count": 0,
                "average_confidence": qs.aggregate(v=Avg("confidence"))["v"],
                "average_processing_time": qs.aggregate(v=Avg("processing_time"))["v"],
                "by_language": by_language,
                "by_model": by_model,
                "recent": list(reversed(recent)),
                "note": (
                    "Counts reflect classifier predictions on text you submitted. "
                    "They are not an accuracy measure and a Real prediction is not a fact check."
                ),
            }
        )

<<<<<<< HEAD
class DetectionStatusView(APIView):
=======

class DetectionStatusView(APIView):
    """
    GET /api/detection/status/

    What the engine can actually do right now: which checkpoints are on disk,
    which are missing and where they were expected. The UI uses this to
    explain an unavailable model instead of guessing.
    """

>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
    permission_classes = [IsAuthenticated]

    def get(self, request):
        status_map = loader.checkpoint_status()
        available = [k for k, v in status_map.items() if v["available"]]
        return Response(
            {
                "models": status_map,
                "available_models": available,
                "ready": bool(available),
                "label_mapping": LABEL2ID,
                "registry": {k: {"label": v["label"], "scope": v["scope"], "hf": v["hf"]}
                             for k, v in MODELS.items()},
                "generation": generation.generation_status(),
            }
        )

<<<<<<< HEAD
class LanguageDetectView(APIView):
=======

class LanguageDetectView(APIView):
    """POST /api/detection/language/ — cheap helper, no model involved."""

>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
    permission_classes = [IsAuthenticated]

    def post(self, request):
        text = str(request.data.get("text") or "")
        return Response(describe(text))
