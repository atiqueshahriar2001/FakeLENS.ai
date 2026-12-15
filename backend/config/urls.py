from django.contrib import admin
from django.http import JsonResponse
from django.urls import include, path
<<<<<<< HEAD
from detection.views import AnalyticsOverviewView

def health(_request):
    return JsonResponse({"status": "ok", "service": "FakeLENS.ai"})

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/health/", health, name="health"),
=======

from detection.views import AnalyticsOverviewView


def health(_request):
    """Liveness probe. Deliberately says nothing about model state."""
    return JsonResponse({"status": "ok", "service": "FakeLENS.ai"})


urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/health/", health, name="health"),

>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
    path("api/auth/", include("accounts.urls")),
    path("api/chat/", include("chatbot.urls")),
    path("api/detection/", include("detection.urls")),
    path("api/explainability/", include("explainability.urls")),
<<<<<<< HEAD
=======

>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
    path("api/analytics/overview/", AnalyticsOverviewView.as_view(), name="analytics-overview"),
]
