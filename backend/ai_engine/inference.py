import logging
import inspect
import time
from django.conf import settings
from . import loader
from .registry import FAKE_INDEX, ID2LABEL, REAL_INDEX, model_label

log = logging.getLogger("fakelens.inference")

def _max_len():
    return settings.FAKELENS.get("MAX_LEN", 128)


def predict_proba(texts, model_key, batch_size=32):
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
            accepted_inputs = inspect.signature(model.forward).parameters
            model_inputs = {key: value for key, value in encoded.items()
                            if key in accepted_inputs}
            logits = model(**model_inputs).logits.float()
            probs[idx] = torch.softmax(logits, dim=-1).cpu().numpy()

    return probs


def make_predictor(model_key, batch_size=32):
    loader.load(model_key)

    def predict(texts):
        return predict_proba(texts, model_key, batch_size=batch_size)

    return predict


def classify(text, model_key):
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
