import logging
import time
from django.conf import settings
from ai_engine import generation
from ai_engine.exceptions import ExplanationUnavailable
from ai_engine.inference import make_predictor
from detection.preprocessing import truncate_for_xai
from . import lime_runner, shap_runner
from .models import Explanation

log = logging.getLogger("fakelens.xai")

def build_evidence(text, model_key):
    conf = settings.FAKELENS
    notes = {}
    lime_pairs, shap_pairs = [], []
    xai_text = truncate_for_xai(text)

    if not conf.get("ENABLE_XAI", True):
        notes["xai"] = "Explainable AI is disabled (FAKELENS_ENABLE_XAI=False)."
        return lime_pairs, shap_pairs, notes, xai_text

    budget = conf.get("XAI_TIMEOUT", 120)
    started = time.perf_counter()

    try:
        predict_fn = make_predictor(model_key)
    except Exception as exc:
        notes["xai"] = f"Explainers could not load the model: {exc}"
        return lime_pairs, shap_pairs, notes, xai_text

    try:
        lime_pairs = lime_runner.explain(xai_text, predict_fn)
        notes["lime_samples"] = conf.get("LIME_SAMPLES", 500)
    except ExplanationUnavailable as exc:
        notes["lime"] = str(exc)
        log.warning("LIME unavailable: %s", exc)
    except Exception as exc:
        notes["lime"] = f"LIME failed: {exc}"
        log.exception("LIME crashed")

    elapsed = time.perf_counter() - started
    if elapsed >= budget:
        notes["shap"] = (
            f"Skipped: the {budget}s explanation budget was already used by LIME "
            f"({elapsed:.1f}s). Raise FAKELENS_XAI_TIMEOUT or lower "
            "FAKELENS_LIME_SAMPLES."
        )
        return lime_pairs, shap_pairs, notes, xai_text

    try:
        shap_pairs = shap_runner.explain(xai_text, predict_fn)
        notes["shap_samples"] = conf.get("SHAP_SAMPLES", 300)
    except ExplanationUnavailable as exc:
        notes["shap"] = str(exc)
        log.warning("SHAP unavailable: %s", exc)
    except Exception as exc:
        notes["shap"] = f"SHAP failed: {exc}"
        log.exception("SHAP crashed")

    notes["xai_seconds"] = round(time.perf_counter() - started, 2)
    return lime_pairs, shap_pairs, notes, xai_text

def explain_result(result, *, generate=True):
    lime_pairs, shap_pairs, notes, xai_text = build_evidence(
        result.original_text, result.model_name
    )

    text, source = "", ""
    if generate:
        context = {
            "original_text": result.original_text,
            "detected_language": result.detected_language,
            "predicted_label": result.predicted_label,
            "fake_probability": result.fake_probability,
            "real_probability": result.real_probability,
            "confidence": result.confidence,
            "model_name": result.model_name,
            "explanation": {"lime": lime_pairs, "shap": shap_pairs},
        }
        text, source = generation.explain_prediction(context)

    if xai_text and xai_text != result.original_text:
        notes["xai_text"] = xai_text

    explanation, _ = Explanation.objects.update_or_create(
        detection_result=result,
        defaults={
            "lime_data": lime_pairs,
            "shap_data": shap_pairs,
            "generated_explanation": text,
            "explanation_source": source,
            "notes": notes,
        },
    )
    return explanation
