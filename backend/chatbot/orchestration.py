<<<<<<< HEAD
import logging
from django.db import transaction
=======
"""
Turns one user message into an assistant reply.

Routing
-------
A message is either an article to classify or a question about one. The
decision uses an explicit, inspectable rule rather than a model:

  1. Long enough to be an article (>= ARTICLE_MIN_WORDS words, or
     >= ARTICLE_MIN_CHARS characters)                        -> classify
  2. Short, but the conversation already holds an analysis    -> follow-up
  3. Short, with nothing analysed yet                         -> ask for an article

The reason is returned alongside the reply, so a user can always see why their
message was treated the way it was.

Invariant
---------
Whatever the generative layer writes, the label and the probabilities attached
to the reply come from `inference.classify()`. Generation describes a result;
it never produces one.
"""
import logging

from django.db import transaction

>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
from ai_engine import generation, inference
from detection.language import detect_language
from detection.models import DetectionResult
from detection.preprocessing import normalise, word_count
from detection.selection import select_model
from explainability.services import explain_result

from .models import Message

log = logging.getLogger("fakelens.chat")

ARTICLE_MIN_WORDS = 25
ARTICLE_MIN_CHARS = 180


FOLLOWUP_HINTS = (
    "why", "how", "what", "which", "explain", "confidence", "sure", "evidence",
    "word", "model", "mean", "summar", "reason", "elaborate", "more",
    "কেন", "কীভাবে", "কিভাবে", "কি", "কী", "ব্যাখ্যা", "কোন", "মানে", "আরো", "আরও",
)

ASK_FOR_ARTICLE_EN = (
    "Paste the news article, headline or social-media post you want checked and "
    "I will classify it with the trained multilingual models, then show the LIME "
    "and SHAP evidence behind the prediction.\n\n"
    "I work in both Bangla and English. I classify text — I cannot look claims up "
    "in external sources, so anything important is still worth verifying yourself."
)
ASK_FOR_ARTICLE_BN = (
    "যে সংবাদ, শিরোনাম বা পোস্টটি যাচাই করতে চান সেটি পেস্ট করুন — আমি প্রশিক্ষিত "
    "মাল্টিলিঙ্গুয়াল মডেল দিয়ে এটি শ্রেণিবিন্যাস করব এবং LIME ও SHAP প্রমাণ দেখাব।\n\n"
    "আমি বাংলা ও ইংরেজি দুটোতেই কাজ করি। তবে আমি কেবল টেক্সট বিশ্লেষণ করি — বাইরের "
    "সূত্র থেকে তথ্য যাচাই করতে পারি না, তাই গুরুত্বপূর্ণ দাবি নিজে যাচাই করে নিন।"
)


def looks_like_article(text):
    return word_count(text) >= ARTICLE_MIN_WORDS or len(text) >= ARTICLE_MIN_CHARS


def looks_like_followup(text):
    lowered = text.lower()
    return any(hint in lowered for hint in FOLLOWUP_HINTS) or text.strip().endswith("?")


def latest_result(conversation):
    return (
        DetectionResult.objects.filter(message__conversation=conversation)
        .select_related("explanation")
        .order_by("-created_at")
        .first()
    )


def _context_from(result):
    explanation = getattr(result, "explanation", None)
    return {
        "original_text": result.original_text,
        "detected_language": result.detected_language,
        "predicted_label": result.predicted_label,
        "fake_probability": result.fake_probability,
        "real_probability": result.real_probability,
        "confidence": result.confidence,
        "model_name": result.model_name,
        "explanation": {
            "lime": explanation.lime_data if explanation else [],
            "shap": explanation.shap_data if explanation else [],
        },
    }


def _history(conversation, limit=8):
    rows = conversation.messages.order_by("-created_at")[:limit]
    return [{"role": m.role, "content": m.content} for m in reversed(list(rows))]


def analyse_text(user, text, *, requested_model="auto", message=None, explain=True):
<<<<<<< HEAD
=======
    """
    Classifies `text`, stores the result, and attaches XAI evidence.

    Returns the saved DetectionResult. Raises ModelUnavailable when no usable
    checkpoint exists — the caller surfaces that instead of a prediction.
    """
>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
    cleaned = normalise(text)
    language = detect_language(cleaned)
    model_key, reason = select_model(language, requested_model)
    log.info("Model selection: %s (%s)", model_key, reason)

    prediction = inference.classify(cleaned, model_key)

    result = DetectionResult.objects.create(
        user=user,
        message=message,
        original_text=cleaned,
        predicted_label=prediction["predicted_label"],
        fake_probability=prediction["fake_probability"],
        real_probability=prediction["real_probability"],
        confidence=prediction["confidence"],
        model_name=prediction["model_name"],
        detected_language=language,
        processing_time=prediction["processing_time"],
    )

    if explain:
        try:
            explain_result(result)
        except Exception as exc:
<<<<<<< HEAD
=======
            # XAI is additive: a failure to build evidence must not discard a
            # valid classifier prediction. The chat path can still produce its
            # normal fallback explanation from the stored prediction.
>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
            log.warning(
                "Could not build explanation for detection result %s: %s", result.pk, exc
            )
    result.refresh_from_db()
    return result


def handle_user_message(conversation, content, *, requested_model="auto"):
<<<<<<< HEAD
=======
    """
    Creates the user turn and the assistant turn for one message.

    Returns (user_message, assistant_message, meta). If analysis fails, the
    partial turn and any associated result are removed before the error is
    returned to the caller.
    """
>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
    user = conversation.user
    text = normalise(content)
    language = detect_language(text)
    original_title = conversation.title
    original_updated_at = conversation.updated_at

    with transaction.atomic():
        user_message = Message.objects.create(
            conversation=conversation, role=Message.Role.USER, content=text
        )
        if conversation.messages.count() == 1:
            conversation.derive_title(text)

    previous = latest_result(conversation)
    meta = {"detected_language": language}

    if looks_like_article(text):
        route = "analysis"
    elif previous and looks_like_followup(text):
        route = "followup"
    elif previous:
        route = "followup"
    else:
        route = "prompt_for_article"
    meta["route"] = route

    if route == "analysis":
<<<<<<< HEAD
=======
        
>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
        assistant_message = Message.objects.create(
            conversation=conversation, role=Message.Role.ASSISTANT, content=""
        )
        try:
            result = analyse_text(
                user, text, requested_model=requested_model, message=assistant_message
            )
        except Exception:
<<<<<<< HEAD
=======
            
            
            
>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
            with transaction.atomic():
                DetectionResult.objects.filter(message=assistant_message).delete()
                assistant_message.delete()
                user_message.delete()
                type(conversation).objects.filter(pk=conversation.pk).update(
                    title=original_title, updated_at=original_updated_at
                )
            conversation.title = original_title
            conversation.updated_at = original_updated_at
            raise

        explanation = getattr(result, "explanation", None)
        assistant_message.content = (
            explanation.generated_explanation if explanation and explanation.generated_explanation
            else generation.explain_prediction(_context_from(result))[0]
        )
        assistant_message.save(update_fields=["content"])
        meta["model_name"] = result.model_name
        meta["detection_result_id"] = result.id

    elif route == "followup":
        answer, source = generation.answer_followup(
            text, _context_from(previous), history=_history(conversation)
        )
        assistant_message = Message.objects.create(
            conversation=conversation, role=Message.Role.ASSISTANT, content=answer
        )
        meta["generation_source"] = source
        meta["referenced_result_id"] = previous.id

    else:
        assistant_message = Message.objects.create(
            conversation=conversation,
            role=Message.Role.ASSISTANT,
            content=ASK_FOR_ARTICLE_BN if language == "Bangla" else ASK_FOR_ARTICLE_EN,
        )

    conversation.touch()
    return user_message, assistant_message, meta
