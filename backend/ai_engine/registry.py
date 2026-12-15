LABEL2ID = {"Fake": 0, "Real": 1}
ID2LABEL = {0: "Fake", 1: "Real"}
FAKE_INDEX = LABEL2ID["Fake"]
REAL_INDEX = LABEL2ID["Real"]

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
REQUIRED_CONFIG = "config.json"
WEIGHT_CANDIDATES = ("compact.json", "model.safetensors", "pytorch_model.bin", "model.safetensors.index.json")
TOKENIZER_CANDIDATES = ("tokenizer.json", "tokenizer_config.json", "vocab.txt", "sentencepiece.bpe.model", "spiece.model")

def model_label(key):
    return MODELS.get(key, {}).get("label", key)

def is_valid_key(key):
    return key in MODELS

def supports_language(key, language):
    scope = MODELS.get(key, {}).get("scope", "All")
    if scope == "All":
        return True
    return language == scope
