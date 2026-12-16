import re
import unicodedata

BENGALI_BLOCK = re.compile(r"[ঀ-৿]")
LETTERS = re.compile(r"[^\W\d_]", re.UNICODE)
BANGLA = "Bangla"
ENGLISH = "English"
MIXED = "Mixed"
UNKNOWN = "Unknown"
BANGLA_THRESHOLD = 0.60
ENGLISH_THRESHOLD = 0.10
LATIN_THRESHOLD = 0.60

def bangla_ratio(text):
    letters = LETTERS.findall(text or "")
    if not letters:
        return 0.0
    bengali_letters = sum(1 for char in letters if BENGALI_BLOCK.fullmatch(char))
    return bengali_letters / len(letters)

def detect_language(text):
    letters = LETTERS.findall(text or "")
    if not letters:
        return UNKNOWN
    bengali_count = sum(1 for char in letters if BENGALI_BLOCK.fullmatch(char))
    latin_count = sum(
        1 for char in letters if "LATIN" in unicodedata.name(char, "")
    )
    bengali_ratio = bengali_count / len(letters)
    latin_ratio = latin_count / len(letters)
    if bengali_ratio >= BANGLA_THRESHOLD:
        return BANGLA
    if bengali_ratio <= ENGLISH_THRESHOLD and latin_ratio >= LATIN_THRESHOLD:
        return ENGLISH
    if bengali_count and latin_count:
        return MIXED
    if latin_ratio >= LATIN_THRESHOLD:
        return ENGLISH
    return UNKNOWN

def describe(text):
    ratio = bangla_ratio(text)
    return {
        "detected_language": detect_language(text),
        "bangla_ratio": round(ratio, 4),
    }
