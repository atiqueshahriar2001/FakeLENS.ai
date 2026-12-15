<<<<<<< HEAD
=======
"""
Language detection by script ratio.

The dataset is Bangla + English, which use disjoint scripts, so counting
Bengali-block letters is both sufficient and predictable — no extra dependency
and no silent misclassification of transliterated text. The thresholds here
match the heuristic mirrored in the frontend.
"""
>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
import re

BENGALI_BLOCK = re.compile(r"[ঀ-৿]")
LETTERS = re.compile(r"[^\W\d_]", re.UNICODE)
<<<<<<< HEAD
=======

>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
BANGLA = "Bangla"
ENGLISH = "English"
MIXED = "Mixed"
UNKNOWN = "Unknown"
<<<<<<< HEAD
BANGLA_THRESHOLD = 0.60
ENGLISH_THRESHOLD = 0.10

def bangla_ratio(text):
=======

BANGLA_THRESHOLD = 0.60   
ENGLISH_THRESHOLD = 0.10  


def bangla_ratio(text):
    """Share of alphabetic characters that sit in the Bengali block."""
>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
    letters = LETTERS.findall(text or "")
    if not letters:
        return 0.0
    bengali_letters = sum(1 for char in letters if BENGALI_BLOCK.fullmatch(char))
    return bengali_letters / len(letters)

<<<<<<< HEAD
def detect_language(text):
=======

def detect_language(text):
    """Returns 'Bangla', 'English', 'Mixed' or 'Unknown'."""
>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
    if not text or not LETTERS.search(text):
        return UNKNOWN
    ratio = bangla_ratio(text)
    if ratio >= BANGLA_THRESHOLD:
        return BANGLA
    if ratio <= ENGLISH_THRESHOLD:
        return ENGLISH
    return MIXED

<<<<<<< HEAD
=======

>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
def describe(text):
    ratio = bangla_ratio(text)
    return {
        "detected_language": detect_language(text),
        "bangla_ratio": round(ratio, 4),
    }
