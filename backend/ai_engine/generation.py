<<<<<<< HEAD
import logging
import threading
from django.conf import settings
=======
"""
The generative layer.

Its job is to put the classifier's result into words. It is given the
structured facts and is never allowed to change them: the label and the
probabilities in a response always come from `inference.classify()`, and the
template path below is what runs whenever a generative model is unavailable.

FLAN-T5 is the only generative model. Deterministic evidence templates are
used for Bangla and as a safe fallback if the model cannot be loaded.
"""
import logging
import threading

from django.conf import settings

>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
from . import loader
from .exceptions import GenerationUnavailable
from .registry import model_label

log = logging.getLogger("fakelens.generation")
<<<<<<< HEAD
=======

>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
_flan = None
_flan_lock = threading.RLock()

DISCLAIMER = (
    "This is a model classification, not an independent fact check. "
    "The article has not been verified against external sources."
)


def _conf(key, default=None):
    return settings.FAKELENS.get(key, default)


<<<<<<< HEAD
def _words_for(evidence, predicted, supports, k):
=======

def _words_for(evidence, predicted, supports, k):
    """
    Words pushing toward (supports=True) or against the predicted class.

    Identical to `words_for()` in the notebook: weights are signed toward
    Real, so for a Fake prediction the sign test inverts.
    """
>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
    want_real = predicted == "Real"
    ranked = sorted(evidence, key=lambda item: -abs(item[1]))
    picked = [w for w, v in ranked if ((v > 0) == want_real) == supports]
    return list(dict.fromkeys(picked))[:k]


def collect_evidence(explanation):
<<<<<<< HEAD
=======
    """Flattens the LIME and SHAP pairs into one signed list."""
>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
    if not explanation:
        return []
    out = []
    for key in ("lime", "shap"):
        for pair in explanation.get(key) or []:
            if isinstance(pair, (list, tuple)) and len(pair) >= 2:
                try:
                    out.append((str(pair[0]), float(pair[1])))
                except (TypeError, ValueError):
                    continue
    return out


<<<<<<< HEAD
def _template_explanation(context):
=======

def _template_explanation(context):
    """
    The guaranteed path: a readable explanation built only from facts we hold.
    Used for Bangla and whenever FLAN-T5 is unavailable or returns no text.
    """
>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
    label = context["predicted_label"]
    conf = context["confidence"]
    evidence = collect_evidence(context.get("explanation"))
    supporting = _words_for(evidence, label, True, 5)
    opposing = _words_for(evidence, label, False, 3)
    bangla = context.get("detected_language") == "Bangla"

    if bangla:
        verdict = "ভুয়া" if label == "Fake" else "সত্য"
        parts = [
            f"মডেলটি এই সংবাদটিকে **{verdict}** হিসেবে চিহ্নিত করেছে "
            f"({conf:.0%} আত্মবিশ্বাস, {model_label(context['model_name'])} মডেল)।",
            f"P(ভুয়া) = {context['fake_probability']:.1%}, P(সত্য) = {context['real_probability']:.1%}।",
        ]
        if supporting:
            parts.append("এই সিদ্ধান্তের দিকে সবচেয়ে বেশি প্রভাব ফেলেছে: " + ", ".join(supporting) + "।")
        if opposing:
            parts.append("বিপরীত দিকে প্রভাব ফেলেছে: " + ", ".join(opposing) + "।")
        parts.append(
            "মনে রাখুন: এটি একটি মডেলের পূর্বাভাস, স্বাধীন তথ্য-যাচাই নয়। "
            "গুরুত্বপূর্ণ দাবি সবসময় নির্ভরযোগ্য সূত্র থেকে যাচাই করুন।"
        )
        return "\n\n".join(parts)

    parts = [
        f"The classifier predicts this article is **Likely {label}** with "
        f"{conf:.0%} confidence, using {model_label(context['model_name'])}.",
        f"P(Fake) = {context['fake_probability']:.1%}, P(Real) = {context['real_probability']:.1%}.",
    ]
    if supporting:
        parts.append(f"The words that pushed hardest toward '{label}': {', '.join(supporting)}.")
    if opposing:
        parts.append(f"Pushing the other way: {', '.join(opposing)}.")
    parts.append(DISCLAIMER)
    return "\n\n".join(parts)


<<<<<<< HEAD
=======

>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
def _load_flan():
    global _flan
    if _flan is not None:
        return _flan
    with _flan_lock:
        if _flan is not None:
            return _flan
        try:
            import torch
            from transformers import AutoModelForSeq2SeqLM, AutoTokenizer
        except ImportError as exc:
            raise GenerationUnavailable("transformers/torch are not installed.") from exc

        name = _conf("FLAN_T5_MODEL", "google/flan-t5-base")
        try:
            device = loader.get_device()
            tok = AutoTokenizer.from_pretrained(name)
            model = AutoModelForSeq2SeqLM.from_pretrained(name).to(device).eval()
        except Exception as exc:
            raise GenerationUnavailable(
                f"FLAN-T5 ('{name}') could not be loaded: {exc}. "
                "It is downloaded from Hugging Face on first use, so this host needs "
                "network access, or the model must be cached locally."
            ) from exc
        _flan = (tok, model, device)
        log.info("FLAN-T5 ready: %s", name)
        return _flan


def preload():
<<<<<<< HEAD
=======
    """Load FLAN-T5 before serving requests; report failure without hiding it."""
>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
    try:
        _load_flan()
        return True
    except GenerationUnavailable as exc:
        log.warning("FLAN-T5 preload failed: %s", exc)
        return False


def _flan_generate(prompt, max_new_tokens=110):
    import torch

    tok, model, device = _load_flan()
    encoded = tok(prompt, return_tensors="pt", truncation=True, max_length=512).to(device)
    with torch.inference_mode():
        out = model.generate(
            **encoded,
            max_new_tokens=max_new_tokens,
            num_beams=4,
            no_repeat_ngram_size=3,
        )
    return tok.decode(out[0], skip_special_tokens=True).strip()


def _context_block(context):
    evidence = collect_evidence(context.get("explanation"))
    supporting = _words_for(evidence, context["predicted_label"], True, 8)
    opposing = _words_for(evidence, context["predicted_label"], False, 5)
    excerpt = (context.get("original_text") or "")[:1200]
    return (
        f"Classifier: {model_label(context['model_name'])}\n"
        f"Detected language: {context.get('detected_language')}\n"
        f"Predicted label: {context['predicted_label']}\n"
        f"P(Fake): {context['fake_probability']:.4f}\n"
        f"P(Real): {context['real_probability']:.4f}\n"
        f"Confidence: {context['confidence']:.4f}\n"
        f"LIME/SHAP words supporting the prediction: {', '.join(supporting) or 'none'}\n"
        f"LIME/SHAP words opposing it: {', '.join(opposing) or 'none'}\n"
        f"Article excerpt:\n{excerpt}"
    )


<<<<<<< HEAD
def explain_prediction(context):
    language = context.get("detected_language")

=======

def explain_prediction(context):
    """
    Turns a classification into prose.

    Returns (text, source) where source is 'FLAN-T5' or 'template'.
    Always returns something: a model failure degrades to the template and
    is logged, never surfaced as a different prediction.
    """
    language = context.get("detected_language")

    
>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
    if language == "English":
        try:
            evidence = collect_evidence(context.get("explanation"))
            supporting = _words_for(evidence, context["predicted_label"], True, 5)
            opposing = _words_for(evidence, context["predicted_label"], False, 3)
            prompt = (
                f"Article: {(context.get('original_text') or '')[:900]}\n\n"
                f"A classifier predicts this article is {context['predicted_label']} news "
                f"with {context['confidence']:.0%} confidence. "
                f"Words that supported this: {', '.join(supporting) or 'none'}. "
                f"Words that argued against: {', '.join(opposing) or 'none'}. "
                "Write two sentences explaining why the classifier may have made this prediction."
            )
            text = _flan_generate(prompt)
            if text:
<<<<<<< HEAD
=======
                
                
>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
                return (
                    f"{text}\n\n"
                    f"Prediction: **Likely {context['predicted_label']}** "
                    f"({context['confidence']:.0%} confidence, "
                    f"{model_label(context['model_name'])}). "
                    f"P(Fake) = {context['fake_probability']:.1%}, "
                    f"P(Real) = {context['real_probability']:.1%}.\n\n{DISCLAIMER}"
                ), "FLAN-T5"
        except GenerationUnavailable as exc:
            log.warning("FLAN-T5 unavailable, using template: %s", exc)
<<<<<<< HEAD
        except Exception as exc:
=======
        except Exception as exc:  
>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
            log.warning("FLAN-T5 generation failed, using template: %s", exc)
    else:
        log.info("Language is %s; FLAN-T5 has no Bengali script, using the template.", language)

    return _template_explanation(context), "template"


def answer_followup(question, context, history=None):
<<<<<<< HEAD
=======
    """
    Answers a follow-up about an analysis already in the conversation.

    FLAN-T5 answers English follow-ups from stored evidence. Bengali follow-ups
    use the deterministic evidence template because FLAN-T5 lacks Bengali.
    """
>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
    language = context.get("detected_language")
    if language == "English":
        try:
            turns = ""
            for msg in (history or [])[-6:]:
                role = "User" if msg.get("role") == "user" else "FakeLENS.ai"
                turns += f"{role}: {(msg.get('content') or '')[:600]}\n"
            prompt = (
                "You are FakeLENS.ai. Answer the user's follow-up using only "
                "the stored analysis and article wording below. Do not change "
                "the classifier's verdict or probabilities. Say when the "
                "information is insufficient, and do not claim external fact-checking.\n\n"
                f"{_context_block(context)}\n\n"
                f"Recent conversation:\n{turns}\n"
                f"User question: {question}\n\nAnswer concisely."
            )
            text = _flan_generate(prompt, max_new_tokens=160)
            if text:
                return text, "FLAN-T5"
        except Exception as exc:
            log.warning("FLAN-T5 follow-up unavailable, using template: %s", exc)

    base = _template_explanation(context)
    if language == "Bangla":
        note = (
            "FLAN-T5 বাংলা সমর্থন না করায় এখানে সংরক্ষিত বিশ্লেষণের সারাংশ দেওয়া হয়েছে।"
        )
    else:
        note = (
            "FLAN-T5 could not produce a follow-up, so this reply uses only the "
            "stored analysis. It cannot independently verify the article."
        )
    return f"{note}\n\n{base}", "template"


def generation_status():
<<<<<<< HEAD
=======
    """What the generative layer can currently do, for the status endpoint."""
>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
    status = {"provider": "flan-t5", "followups_supported": True}
    status["model"] = _conf("FLAN_T5_MODEL", "google/flan-t5-base")
    status["loaded"] = _flan is not None
    status["note"] = "FLAN-T5 generates English explanations and follow-ups; Bangla uses the evidence template."
    return status
