from django.conf import settings
from ai_engine import loader
from ai_engine.exceptions import ModelUnavailable
from ai_engine.registry import MODELS, is_valid_key, model_label, supports_language
from .language import BANGLA, ENGLISH

PREFERRED = {
    BANGLA: ["banglabert", "xlmr_base", "mbert", "distilbert"],
    ENGLISH: ["xlmr_base", "mbert", "distilbert"],
}

MULTILINGUAL_FALLBACK = ["xlmr_base", "mbert", "distilbert"]

def candidates_for(language):
    return PREFERRED.get(language, MULTILINGUAL_FALLBACK)

def select_model(language, requested=None):
    available = loader.available_models()
    if not available:
        model_dir = settings.FAKELENS["MODEL_DIR"]
        raise ModelUnavailable(
            "No trained checkpoint is available, so this text cannot be classified. "
            f"Searched: {model_dir}. Copy the notebook's "
            "models/{mbert,xlmr_base,distilbert,banglabert} folders into that "
            "directory, then run: python manage.py check_models",
            path=model_dir,
            hint="python manage.py check_models",
        )

    if requested and requested != "auto":
        if not is_valid_key(requested):
            raise ModelUnavailable(
                f"Unknown model '{requested}'. Choose one of: {', '.join(MODELS)}, or 'auto'.",
                model_key=requested,
            )
        if requested not in available:
            info = loader.inspect_checkpoint(requested)
            raise ModelUnavailable(
                f"You selected {model_label(requested)}, but its checkpoint is not "
                f"installed. Searched: {info['path']}. Missing: {', '.join(info['missing'])}.",
                model_key=requested,
                path=info["path"],
                missing=info["missing"],
            )
        if not supports_language(requested, language):
            raise ModelUnavailable(
                f"{model_label(requested)} was fine-tuned on "
                f"{MODELS[requested]['trained_on']}, so it cannot be applied to "
                f"{language} text. Pick a bilingual model or leave the selection on Auto.",
                model_key=requested,
            )
        return requested, f"explicitly selected by the user ({model_label(requested)})"

    for key in candidates_for(language):
        if key in available and supports_language(key, language):
            if key == candidates_for(language)[0]:
                reason = f"{language} input routed to {model_label(key)}"
            else:
                reason = (
                    f"{model_label(key)} used as fallback — the preferred model for "
                    f"{language} is not installed"
                )
            return key, reason

    for key in MULTILINGUAL_FALLBACK:
        if key in available:
            return key, f"multilingual fallback ({model_label(key)}) for {language} input"

    raise ModelUnavailable(
        f"No installed checkpoint can classify {language} text. "
        f"Installed: {', '.join(available)}.",
    )
