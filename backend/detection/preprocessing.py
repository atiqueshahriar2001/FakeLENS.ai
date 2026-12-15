<<<<<<< HEAD
import re
=======
"""
Input preparation.

`build_content` reproduces the notebook's training format exactly:

    content = f"{title} | {text}" if title and text else (title or text)

Text submitted through the chat has no separate title field, so it is passed
through as the text half. Nothing else about the string is altered before
tokenisation — the tokenizer's own truncation to MAX_LEN is the only cut, as
in training.
"""
import re

>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
from django.conf import settings

WHITESPACE = re.compile(r"[ \t ]+")
NEWLINES = re.compile(r"\n{3,}")

<<<<<<< HEAD
=======

>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
def build_content(title="", text=""):
    title, text = (title or "").strip(), (text or "").strip()
    if title and text:
        return f"{title} | {text}"
    return title or text

<<<<<<< HEAD
def normalise(text):
    text = WHITESPACE.sub(" ", (text or "").replace("\r\n", "\n").replace("\r", "\n"))
    return NEWLINES.sub("\n\n", text).strip()

def max_chars():
    return settings.FAKELENS.get("MAX_TEXT_CHARS", 20000)

def word_count(text):
    return len((text or "").split())

def truncate_for_xai(text):
=======

def normalise(text):
    """Collapses runs of spaces and blank lines. Does not touch words."""
    text = WHITESPACE.sub(" ", (text or "").replace("\r\n", "\n").replace("\r", "\n"))
    return NEWLINES.sub("\n\n", text).strip()


def max_chars():
    return settings.FAKELENS.get("MAX_TEXT_CHARS", 20000)


def word_count(text):
    return len((text or "").split())


def truncate_for_xai(text):
    """
    LIME and SHAP are quadratic-ish in input length, so the notebook explains
    the first XAI_WORDS words (120). Classification still sees the full text.
    """
>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
    limit = settings.FAKELENS.get("XAI_WORDS", 120)
    return " ".join((text or "").split()[:limit])
