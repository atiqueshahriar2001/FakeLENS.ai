"""
Language detection by script ratio.

The dataset is Bangla + English, which use disjoint scripts, so counting
Bengali-block letters is both sufficient and predictable — no extra dependency
and no silent misclassification of transliterated text. The thresholds here
match the heuristic mirrored in the frontend.
"""
import re

BENGALI_BLOCK = re.compile(r"[ঀ-৿]")
LETTERS = re.compile(r"[^\W\d_]", re.UNICODE)

BANGLA = "Bangla"
ENGLISH = "English"
MIXED = "Mixed"
UNKNOWN = "Unknown"

BANGLA_THRESHOLD = 0.60   
ENGLISH_THRESHOLD = 0.10  


def bangla_ratio(text):
    """Share of alphabetic characters that sit in the Bengali block."""
    letters = LETTERS.findall(text or "")
    if not letters:
        return 0.0
    bengali_letters = sum(1 for char in letters if BENGALI_BLOCK.fullmatch(char))
    return bengali_letters / len(letters)


def detect_language(text):
    """Returns 'Bangla', 'English', 'Mixed' or 'Unknown'."""
    if not text or not LETTERS.search(text):
        return UNKNOWN
    ratio = bangla_ratio(text)
    if ratio >= BANGLA_THRESHOLD:
        return BANGLA
    if ratio <= ENGLISH_THRESHOLD:
        return ENGLISH
    return MIXED


def describe(text):
    ratio = bangla_ratio(text)
    return {
        "detected_language": detect_language(text),
        "bangla_ratio": round(ratio, 4),
    }
