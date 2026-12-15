<<<<<<< HEAD
import logging
import inspect
import time
from django.conf import settings
=======
"""
Classification. Mirrors `load_predictor()` from the notebook: the same
tokenizer settings, the same length-sorted batching, and the same output
shape — an (n, 2) array of [P(Fake), P(Real)].
"""
import logging
import inspect
import time

from django.conf import settings

>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
from . import loader
from .registry import FAKE_INDEX, ID2LABEL, REAL_INDEX, model_label

log = logging.getLogger("fakelens.inference")

<<<<<<< HEAD
=======

>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
def _max_len():
    return settings.FAKELENS.get("MAX_LEN", 128)


def predict_proba(texts, model_key, batch_size=32):
<<<<<<< HEAD
=======
    """
    Returns a numpy array of shape (len(texts), 2): [P(Fake), P(Real)].

    Sorting by length before batching means each batch pads to its own longest
    item, exactly as in the notebook. Results are written back in input order.
    """
>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
    import numpy as np
    import torch

    tokenizer, model, device = loader.load(model_key)
    texts = [str(t) for t in texts]
    if not texts:
        return np.zeros((0, 2), dtype=np.float32)

    order = np.argsort([len(t) for t in texts])
    probs = np.zeros((len(texts), 2), dtype=np.float32)

    with torch.inference_mode():
        for start in range(0, len(texts), batch_size):
            idx = order[start:start + batch_size]
            encoded = tokenizer(
                [texts[i] for i in idx],
                truncation=True,
                max_length=_max_len(),
                padding=True,
                return_tensors="pt",
            ).to(device)
<<<<<<< HEAD
=======
            # Some tokenizers (including BertTokenizer used with the local
            # DistilBERT checkpoint) emit token_type_ids even when the model
            # forward method does not accept them. Pass only inputs supported
            # by this model architecture.
>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
            accepted_inputs = inspect.signature(model.forward).parameters
            model_inputs = {key: value for key, value in encoded.items()
                            if key in accepted_inputs}
            logits = model(**model_inputs).logits.float()
            probs[idx] = torch.softmax(logits, dim=-1).cpu().numpy()

    return probs


def make_predictor(model_key, batch_size=32):
<<<<<<< HEAD
    loader.load(model_key)
=======
    """
    Returns f(texts) -> (n, 2) probabilities, for LIME and SHAP.

    The closure loads the model once, so the thousands of perturbed texts an
    explainer sends do not each trigger a cache lookup.
    """
    loader.load(model_key)  
>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17

    def predict(texts):
        return predict_proba(texts, model_key, batch_size=batch_size)

    return predict


def classify(text, model_key):
<<<<<<< HEAD
=======
    """
    Classifies one text and returns the structured result the API exposes.

    `confidence` is the winning class probability — the model's own certainty,
    which is not a measure of factual accuracy.
    """
>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
    started = time.perf_counter()
    probs = predict_proba([text], model_key)[0]
    elapsed = time.perf_counter() - started

    p_fake = float(probs[FAKE_INDEX])
    p_real = float(probs[REAL_INDEX])
    predicted_id = REAL_INDEX if p_real > p_fake else FAKE_INDEX
    label = ID2LABEL[predicted_id]

    log.info("%s -> %s (p_fake=%.4f p_real=%.4f) in %.3fs",
             model_key, label, p_fake, p_real, elapsed)

    return {
        "predicted_label": label,
        "fake_probability": p_fake,
        "real_probability": p_real,
        "confidence": max(p_fake, p_real),
        "model_name": model_key,
        "model_label": model_label(model_key),
        "processing_time": round(elapsed, 4),
    }
