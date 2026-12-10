from django.contrib import admin
from django.http import JsonResponse
from django.urls import include, path

from detection.views import AnalyticsOverviewView


def health(_request):
    """Liveness probe. Deliberately says nothing about model state."""
    return JsonResponse({"status": "ok", "service": "FakeLENS.ai"})


urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/health/", health, name="health"),

    path("api/auth/", include("accounts.urls")),
    path("api/chat/", include("chatbot.urls")),
    path("api/detection/", include("detection.urls")),
    path("api/explainability/", include("explainability.urls")),

    path("api/analytics/overview/", AnalyticsOverviewView.as_view(), name="analytics-overview"),
]
