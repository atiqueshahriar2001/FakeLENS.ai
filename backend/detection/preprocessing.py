import re
from django.conf import settings

WHITESPACE = re.compile(r"[ \t ]+")
NEWLINES = re.compile(r"\n{3,}")

def build_content(title="", text=""):
    title, text = (title or "").strip(), (text or "").strip()
    if title and text:
        return f"{title} | {text}"
    return title or text

def normalise(text):
    text = WHITESPACE.sub(" ", (text or "").replace("\r\n", "\n").replace("\r", "\n"))
    return NEWLINES.sub("\n\n", text).strip()

def max_chars():
    return settings.FAKELENS.get("MAX_TEXT_CHARS", 20000)

def word_count(text):
    return len((text or "").split())

def truncate_for_xai(text):
    limit = settings.FAKELENS.get("XAI_WORDS", 120)
    return " ".join((text or "").split()[:limit])
