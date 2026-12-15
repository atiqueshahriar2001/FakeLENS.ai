class AIEngineError(Exception):
    error_code = "ai_engine_error"


class ModelUnavailable(AIEngineError):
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
    error_code = "explanation_unavailable"


class GenerationUnavailable(AIEngineError):
    error_code = "generation_unavailable"
