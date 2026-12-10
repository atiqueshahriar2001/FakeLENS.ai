from django.urls import path

from .views import ExplanationDetailView

urlpatterns = [
    path("<int:result_id>/", ExplanationDetailView.as_view(), name="explanation-detail"),
]
