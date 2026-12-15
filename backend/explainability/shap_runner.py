<<<<<<< HEAD
import logging
from django.conf import settings
=======
"""
Kernel SHAP over word presence/absence — `kernel_shap_words()` from the
notebook.

A word-masking formulation is used (rather than a token-level text explainer)
because it works identically for Bangla and English: each of the first
SHAP_WORDS words is one binary feature, and the model output being explained
is P(Real), so the signs line up with LIME's.
"""
import logging

from django.conf import settings

>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
from ai_engine.exceptions import ExplanationUnavailable
from ai_engine.registry import REAL_INDEX

log = logging.getLogger("fakelens.xai")

<<<<<<< HEAD
def explain(text, predict_fn, max_words=None, nsamples=None, top_k=12):
=======

def explain(text, predict_fn, max_words=None, nsamples=None, top_k=12):
    """
    Returns [[word, contribution], ...], strongest absolute contribution first.

    Raises ExplanationUnavailable rather than returning invented values.
    """
>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
    conf = settings.FAKELENS
    max_words = max_words or conf.get("SHAP_WORDS", 30)
    nsamples = nsamples or conf.get("SHAP_SAMPLES", 300)

    words = (text or "").split()[:max_words]
    if len(words) < 2:
        raise ExplanationUnavailable(
            "SHAP needs at least two words to attribute a contribution."
        )

    try:
        import numpy as np
        import shap
    except ImportError as exc:
        raise ExplanationUnavailable(
            "The 'shap' package is not installed, so SHAP evidence cannot be "
            "produced. Run: pip install -r requirements.txt"
        ) from exc

    def masked(masks):
        masks = np.atleast_2d(masks)
        texts = [
            " ".join(w for w, m in zip(words, row) if m > 0.5) or "."
            for row in masks
        ]
        return predict_fn(texts)[:, REAL_INDEX]

    try:
        explainer = shap.KernelExplainer(masked, np.zeros((1, len(words))))
        values = explainer.shap_values(
            np.ones((1, len(words))), nsamples=nsamples, silent=True
        )
        flat = np.asarray(values).reshape(-1)[: len(words)]
    except Exception as exc:
        raise ExplanationUnavailable(f"SHAP failed on this input: {exc}") from exc

    pairs = [[str(w), float(v)] for w, v in zip(words, flat.tolist())]
    pairs.sort(key=lambda item: -abs(item[1]))
    return pairs[:top_k]
