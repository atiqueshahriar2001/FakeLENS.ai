from django.shortcuts import get_object_or_404
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
<<<<<<< HEAD
from config.throttling import DetectionThrottle
from detection.models import DetectionResult
=======

from config.throttling import DetectionThrottle
from detection.models import DetectionResult

>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
from .models import Explanation
from .serializers import ExplanationSerializer
from .services import explain_result

<<<<<<< HEAD
class ExplanationDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get_throttles(self):
=======

class ExplanationDetailView(APIView):
    """
    GET  /api/explainability/{result_id}/   -> the stored LIME/SHAP evidence
    POST /api/explainability/{result_id}/   -> recompute it

    404 covers both "no such result" and "not yours", so result IDs belonging
    to other users cannot be enumerated.
    """

    permission_classes = [IsAuthenticated]

    def get_throttles(self):
        
        
>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
        if self.request.method == "POST":
            return [DetectionThrottle()]
        return super().get_throttles()

    def get_result(self, request, result_id):
        return get_object_or_404(
            DetectionResult.objects.filter(user=request.user), pk=result_id
        )

    def get(self, request, result_id):
        result = self.get_result(request, result_id)
        explanation = Explanation.objects.filter(detection_result=result).first()
        if explanation is None:
            return Response(
                {
                    "lime": [],
                    "shap": [],
                    "generated_explanation": "",
                    "explanation_source": "",
                    "notes": {
                        "xai": "No explanation has been computed for this result yet. "
                               "POST to this endpoint to compute one."
                    },
                }
            )
        return Response(ExplanationSerializer(explanation).data)

    def post(self, request, result_id):
        result = self.get_result(request, result_id)
        explanation = explain_result(result)
        return Response(ExplanationSerializer(explanation).data)
