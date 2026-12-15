<<<<<<< HEAD
import logging
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import exception_handler as drf_exception_handler
=======
"""A single place that turns backend failures into the shape the frontend expects."""
import logging

from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import exception_handler as drf_exception_handler

>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
from ai_engine.exceptions import (
    GenerationUnavailable,
    ModelUnavailable,
    ExplanationUnavailable,
)

log = logging.getLogger("fakelens.api")


def fakelens_exception_handler(exc, context):
<<<<<<< HEAD
    if isinstance(exc, ModelUnavailable):
=======
    """
    Adds handling for the AI engine's own failures.

    A missing checkpoint is reported as 503 with the path that was searched —
    FakeLENS.ai never substitutes a guessed prediction for a real one.
    """
    if isinstance(exc, ModelUnavailable):
        # This is a handled availability response, not an unexpected server error.
>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
        log.warning("Model unavailable: %s", exc)
        return Response(
            {
                "detail": str(exc),
                "error_code": "model_unavailable",
                "missing_dependency": exc.as_dict(),
            },
            status=status.HTTP_503_SERVICE_UNAVAILABLE,
        )

    if isinstance(exc, (ExplanationUnavailable, GenerationUnavailable)):
<<<<<<< HEAD
=======
        
>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
        log.warning("%s: %s", type(exc).__name__, exc)
        return Response(
            {"detail": str(exc), "error_code": exc.error_code},
            status=status.HTTP_503_SERVICE_UNAVAILABLE,
        )

    response = drf_exception_handler(exc, context)
    if response is None:
        log.exception("Unhandled error in %s", context.get("view"))
    return response
