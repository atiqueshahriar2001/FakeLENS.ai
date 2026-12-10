"""Failures the AI engine reports honestly instead of working around."""


class AIEngineError(Exception):
    """Base class. `error_code` is what the frontend branches on."""

    error_code = "ai_engine_error"


class ModelUnavailable(AIEngineError):
    """
    A requested classifier cannot be used.

    Raised when the checkpoint folder is absent or incomplete, or when a
    required library is missing. Carries the searched path so the operator can
    fix it, and is never swallowed into a fabricated prediction.
    """

    error_code = "model_unavailable"

    def __init__(self, message, *, model_key=None, path=None, missing=None, hint=None):
        super().__init__(message)
        self.model_key = model_key
        self.path = str(path) if path else None
        self.missing = list(missing or [])
        self.hint = hint

    def as_dict(self):
        return {
            "model": self.model_key,
            "searched_path": self.path,
            "missing_files": self.missing,
            "hint": self.hint,
        }


class ExplanationUnavailable(AIEngineError):
    """LIME or SHAP could not run (library missing, timeout, degenerate input)."""

    error_code = "explanation_unavailable"


class GenerationUnavailable(AIEngineError):
    """The FLAN-T5 generative model could not produce text."""

    error_code = "generation_unavailable"
