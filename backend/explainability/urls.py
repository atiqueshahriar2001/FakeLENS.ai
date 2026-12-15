from django.urls import path
<<<<<<< HEAD
=======

>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
from .views import ExplanationDetailView

urlpatterns = [
    path("<int:result_id>/", ExplanationDetailView.as_view(), name="explanation-detail"),
]
