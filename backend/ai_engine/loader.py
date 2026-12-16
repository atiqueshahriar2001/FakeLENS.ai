import json
import logging
import threading
from django.conf import settings
from .compact_ckpt import MANIFEST, load_classifier, read_manifest
from .exceptions import ModelUnavailable
from .registry import (
    ID2LABEL,
    LABEL2ID,
    MODELS,
    REQUIRED_CONFIG,
    TOKENIZER_CANDIDATES,
    WEIGHT_CANDIDATES,
    is_valid_key,
)

log = logging.getLogger("fakelens.ai_engine")

_cache = {}
_lock = threading.RLock()
_device = None


def _conf(key, default=None):
    return settings.FAKELENS.get(key, default)


def model_dir(model_key):
    return _conf("MODEL_DIR") / model_key


def _torch():
    try:
        import torch
    except ImportError as exc:
        raise ModelUnavailable(
            "PyTorch is not installed, so no classifier can run. "
            "Install it with: pip install -r requirements.txt",
            hint="pip install -r requirements.txt",
        ) from exc
    return torch


def get_device():
    global _device
    if _device is not None:
        return _device
    torch = _torch()
    requested = str(_conf("DEVICE", "cpu")).lower()
    if requested == "auto":
        requested = "cuda" if torch.cuda.is_available() else "cpu"
    if requested != "cpu" and requested != "cuda" and not requested.startswith("cuda:"):
        raise ModelUnavailable(
            f"Invalid FAKELENS_DEVICE '{requested}'. Use 'auto', 'cpu', 'cuda', or a valid CUDA device such as 'cuda:0'.",
            hint="Set FAKELENS_DEVICE=auto or FAKELENS_DEVICE=cpu in the repository root .env.",
        )
    try:
        device = torch.device(requested)
    except (RuntimeError, ValueError) as exc:
        raise ModelUnavailable(
            f"Invalid FAKELENS_DEVICE '{requested}'. Use 'auto', 'cpu', or a valid CUDA device such as 'cuda:0'.",
            hint="Set FAKELENS_DEVICE=auto or FAKELENS_DEVICE=cpu in the repository root .env.",
        ) from exc
    if device.type == "cuda" and not torch.cuda.is_available():
        log.warning("FAKELENS_DEVICE=cuda but no CUDA device is visible; using CPU.")
        device = torch.device("cpu")
    elif device.type == "cuda" and device.index is not None and device.index >= torch.cuda.device_count():
        raise ModelUnavailable(
            f"FAKELENS_DEVICE='{requested}' selects a CUDA device that is not available.",
            hint="Use FAKELENS_DEVICE=auto, FAKELENS_DEVICE=cpu, or an available CUDA index.",
        )
    _device = device
    log.info("AI engine device: %s", _device)
    return _device


def inspect_checkpoint(model_key):
    path = model_dir(model_key)
    try:
        if not path.is_dir():
            return {"available": False, "path": str(path), "missing": ["<the folder itself>"]}
        names = {p.name for p in path.iterdir() if p.is_file()}
    except OSError as exc:
        return {
            "available": False,
            "path": str(path),
            "missing": [f"could not inspect folder: {exc}"],
        }
    missing = []
    if REQUIRED_CONFIG not in names:
        missing.append(REQUIRED_CONFIG)
    if not names.intersection(WEIGHT_CANDIDATES):
        missing.append(" or ".join(WEIGHT_CANDIDATES))
    if not names.intersection(TOKENIZER_CANDIDATES):
        missing.append("a tokenizer file (" + ", ".join(TOKENIZER_CANDIDATES) + ")")

    if MANIFEST in names:
        try:
            manifest = read_manifest(path)
        except ValueError as exc:
            missing.append(str(exc))
        else:
            for shard in sorted(set(manifest["weight_map"].values())):
                if not (path / shard).is_file():
                    missing.append(shard)

    for index_name in ("model.safetensors.index.json", "pytorch_model.bin.index.json"):
        if index_name not in names:
            continue
        try:
            index = json.loads((path / index_name).read_text(encoding="utf-8"))
        except (OSError, ValueError) as exc:
            missing.append(f"{index_name} could not be read: {exc}")
            continue
        weight_map = index.get("weight_map") if isinstance(index, dict) else None
        if not isinstance(weight_map, dict) or not weight_map:
            missing.append(f"{index_name} has no valid weight_map")
            continue
        shards = list(weight_map.values())
        if any(
            not isinstance(shard, str)
            or not shard
            or shard in {".", ".."}
            or ":" in shard
            or "/" in shard
            or "\\" in shard
            for shard in shards
        ):
            missing.append(f"{index_name} has an invalid shard mapping")
            continue
        missing.extend(
            shard for shard in sorted(set(shards)) if not (path / shard).is_file()
        )

    return {"available": not missing, "path": str(path), "missing": missing}


def checkpoint_status():
    out = {}
    for key, meta in MODELS.items():
        info = inspect_checkpoint(key)
        out[key] = {
            "label": meta["label"],
            "hf": meta["hf"],
            "scope": meta["scope"],
            "loaded": key in _cache,
            **info,
        }
    return out


def available_models():
    return [key for key in MODELS if inspect_checkpoint(key)["available"]]


def _require_transformers():
    try:
        from transformers import AutoModelForSequenceClassification, AutoTokenizer
    except ImportError as exc:
        raise ModelUnavailable(
            "The transformers library is not installed, so no classifier can run.",
            hint="pip install -r requirements.txt",
        ) from exc
    return AutoTokenizer, AutoModelForSequenceClassification


def load(model_key):
    if not is_valid_key(model_key):
        raise ModelUnavailable(
            f"Unknown model '{model_key}'. Available keys: {', '.join(MODELS)}.",
            model_key=model_key,
        )

    cached = _cache.get(model_key)
    if cached:
        return cached

    with _lock:
        cached = _cache.get(model_key)
        if cached:
            return cached

        info = inspect_checkpoint(model_key)
        if not info["available"]:
            raise ModelUnavailable(
                f"The trained '{MODELS[model_key]['label']}' checkpoint was not found. "
                f"Searched: {info['path']}. Missing: {', '.join(info['missing'])}. "
                "Copy the folder produced by the notebook's section 10 "
                f"(models_compact/{model_key}/) into the model directory.",
                model_key=model_key,
                path=info["path"],
                missing=info["missing"],
                hint=f"cp -r <notebook>/fake_news/models_compact/{model_key} {info['path']}",
            )

        torch = _torch()
        AutoTokenizer, AutoModelForSequenceClassification = _require_transformers()
        device = get_device()
        path = str(model_dir(model_key))

        log.info("Loading %s from %s", MODELS[model_key]["label"], path)
        try:
            tokenizer = AutoTokenizer.from_pretrained(path)
            model = load_classifier(
                path,
                torch_dtype=torch.float16 if device.type == "cuda" else torch.float32,
            )
            model.to(device).eval()
            _warn_on_label_mismatch(model_key, model)
        except Exception as exc:
            raise ModelUnavailable(
                f"The '{model_key}' checkpoint at {path} could not be loaded: {exc}",
                model_key=model_key,
                path=path,
                hint="Re-copy the folder from the notebook output (the pretrained base needs internet once).",
            ) from exc

        _cache[model_key] = (tokenizer, model, device)
        return _cache[model_key]


def _warn_on_label_mismatch(model_key, model):
    config_labels = getattr(model.config, "id2label", None) or {}
    normalised = {int(k): str(v) for k, v in config_labels.items()}
    if not normalised or set(normalised.values()) <= {"LABEL_0", "LABEL_1"}:
        return
    expected = {int(k): v for k, v in ID2LABEL.items()}
    if normalised != expected:
        log.warning(
            "Checkpoint '%s' declares id2label=%s but FakeLENS.ai expects %s "
            "(LABEL2ID=%s from the notebook). Probability columns may be swapped — "
            "verify before trusting these predictions.",
            model_key, normalised, expected, LABEL2ID,
        )


def unload(model_key=None):
    with _lock:
        keys = [model_key] if model_key else list(_cache)
        for key in keys:
            _cache.pop(key, None)
    try:
        import gc
        import torch
        gc.collect()
        if torch.cuda.is_available():
            torch.cuda.empty_cache()
    except Exception:
        pass


def preload():
    for key in available_models():
        try:
            load(key)
        except ModelUnavailable as exc:
            log.warning("Preload skipped %s: %s", key, exc)
