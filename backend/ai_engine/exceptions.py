<<<<<<< HEAD
class AIEngineError(Exception):
=======
"""Failures the AI engine reports honestly instead of working around."""


class AIEngineError(Exception):
    """Base class. `error_code` is what the frontend branches on."""

>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
    error_code = "ai_engine_error"


class ModelUnavailable(AIEngineError):
<<<<<<< HEAD
=======
    """
    A requested classifier cannot be used.

    Raised when the checkpoint folder is absent or incomplete, or when a
    required library is missing. Carries the searched path so the operator can
    fix it, and is never swallowed into a fabricated prediction.
    """

>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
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
<<<<<<< HEAD
=======
    """LIME or SHAP could not run (library missing, timeout, degenerate input)."""

>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
    error_code = "explanation_unavailable"


class GenerationUnavailable(AIEngineError):
<<<<<<< HEAD
=======
    """The FLAN-T5 generative model could not produce text."""

>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
    error_code = "generation_unavailable"
