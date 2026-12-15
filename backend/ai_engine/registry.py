<<<<<<< HEAD
LABEL2ID = {"Fake": 0, "Real": 1}
ID2LABEL = {0: "Fake", 1: "Real"}
FAKE_INDEX = LABEL2ID["Fake"]
REAL_INDEX = LABEL2ID["Real"]

=======
"""
Model registry — copied from the research notebook so the served
configuration cannot drift from the trained one.

Source: A_Generative_AI_Assisted_Fake_News_Detection.ipynb

    LABEL2ID = {"Fake": 0, "Real": 1}
    MAX_LEN  = 128
    content  = f"{title} | {text}"

`scope` records the data each model was fine-tuned on: BanglaBERT saw Bangla
only, so it is never selected for English input.
"""

LABEL2ID = {"Fake": 0, "Real": 1}
ID2LABEL = {0: "Fake", 1: "Real"}

FAKE_INDEX = LABEL2ID["Fake"]
REAL_INDEX = LABEL2ID["Real"]



>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
WORD_RE = r"[^\wঀ-৿‌‍]+"

MODELS = {
    "mbert": {
        "hf": "google-bert/bert-base-multilingual-cased",
        "label": "mBERT",
        "scope": "All",
        "trained_on": "Bangla + English",
    },
    "xlmr_base": {
        "hf": "FacebookAI/xlm-roberta-base",
        "label": "XLM-RoBERTa base",
        "scope": "All",
        "trained_on": "Bangla + English",
    },
    "distilbert": {
        "hf": "distilbert/distilbert-base-multilingual-cased",
        "label": "DistilBERT multilingual",
        "scope": "All",
        "trained_on": "Bangla + English",
    },
    "banglabert": {
        "hf": "csebuetnlp/banglabert",
        "label": "BanglaBERT",
        "scope": "Bangla",
        "trained_on": "Bangla only",
    },
}

MODEL_KEYS = tuple(MODELS)
<<<<<<< HEAD
REQUIRED_CONFIG = "config.json"
WEIGHT_CANDIDATES = ("compact.json", "model.safetensors", "pytorch_model.bin", "model.safetensors.index.json")
TOKENIZER_CANDIDATES = ("tokenizer.json", "tokenizer_config.json", "vocab.txt", "sentencepiece.bpe.model", "spiece.model")

def model_label(key):
    return MODELS.get(key, {}).get("label", key)

def is_valid_key(key):
    return key in MODELS

def supports_language(key, language):
=======


REQUIRED_CONFIG = "config.json"
# "compact.json" = compact checkpoint (trained layers only, see compact_ckpt.py)
WEIGHT_CANDIDATES = ("compact.json", "model.safetensors", "pytorch_model.bin", "model.safetensors.index.json")
TOKENIZER_CANDIDATES = ("tokenizer.json", "tokenizer_config.json", "vocab.txt", "sentencepiece.bpe.model", "spiece.model")


def model_label(key):
    return MODELS.get(key, {}).get("label", key)


def is_valid_key(key):
    return key in MODELS


def supports_language(key, language):
    """BanglaBERT is Bangla-only; the other three are bilingual."""
>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
    scope = MODELS.get(key, {}).get("scope", "All")
    if scope == "All":
        return True
    return language == scope
