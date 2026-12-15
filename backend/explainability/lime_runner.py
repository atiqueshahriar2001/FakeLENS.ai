<<<<<<< HEAD
import logging
from django.conf import settings
=======
"""
LIME, configured exactly as in the notebook:

    LimeTextExplainer(class_names=["Fake", "Real"],
                      split_expression=WORD_RE, bow=True, random_state=SEED)
    exp = explainer.explain_instance(article, predict_fn,
                                     num_features=12, num_samples=500, labels=(1,))
    exp.as_list(label=1)

Weights are therefore signed toward Real: positive pushes the model toward
Real, negative toward Fake, whatever the predicted label turned out to be.
"""
import logging

from django.conf import settings

>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
from ai_engine.exceptions import ExplanationUnavailable
from ai_engine.registry import REAL_INDEX, WORD_RE

log = logging.getLogger("fakelens.xai")
<<<<<<< HEAD
SEED = 42
=======

SEED = 42  

>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17

def _explainer():
    try:
        from lime.lime_text import LimeTextExplainer
    except ImportError as exc:
        raise ExplanationUnavailable(
            "The 'lime' package is not installed, so LIME evidence cannot be "
            "produced. Run: pip install -r requirements.txt"
        ) from exc

    return LimeTextExplainer(
        class_names=["Fake", "Real"],
        split_expression=WORD_RE,
        bow=True,
        random_state=SEED,
    )

<<<<<<< HEAD
def explain(text, predict_fn, num_features=None, num_samples=None):
=======

def explain(text, predict_fn, num_features=None, num_samples=None):
    """
    Returns [[word, weight], ...] ordered by LIME's own ranking.

    Raises ExplanationUnavailable rather than returning invented weights.
    """
>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
    conf = settings.FAKELENS
    num_features = num_features or conf.get("LIME_FEATURES", 12)
    num_samples = num_samples or conf.get("LIME_SAMPLES", 500)

    if not (text or "").strip():
        raise ExplanationUnavailable("There is no text to explain.")

    try:
        explanation = _explainer().explain_instance(
            text,
            predict_fn,
            num_features=num_features,
            num_samples=num_samples,
            labels=(REAL_INDEX,),
        )
        pairs = explanation.as_list(label=REAL_INDEX)
    except ExplanationUnavailable:
        raise
    except Exception as exc:
        raise ExplanationUnavailable(f"LIME failed on this input: {exc}") from exc

    return [[str(word), float(weight)] for word, weight in pairs]
