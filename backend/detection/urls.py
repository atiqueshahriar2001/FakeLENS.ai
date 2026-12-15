from django.urls import path
<<<<<<< HEAD
=======

>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
from .views import (
    AnalyzeView,
    DetectionHistoryView,
    DetectionResultDetailView,
    DetectionStatusView,
    LanguageDetectView,
)

urlpatterns = [
    path("analyze/", AnalyzeView.as_view(), name="detection-analyze"),
    path("history/", DetectionHistoryView.as_view(), name="detection-history"),
    path("results/<int:pk>/", DetectionResultDetailView.as_view(), name="detection-result"),
    path("status/", DetectionStatusView.as_view(), name="detection-status"),
    path("language/", LanguageDetectView.as_view(), name="detection-language"),
]
