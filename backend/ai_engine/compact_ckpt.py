import hashlib
import json
import os
import re
from pathlib import Path

FORMAT = "fakelens-compact-v1"
MANIFEST = "compact.json"
DEFAULT_SHARD_MB = 40
GITHUB_SAFE_FILE_MB = 95


def is_compact(path):
    return (Path(path) / MANIFEST).is_file()


def read_manifest(path):
    try:
        man = json.loads((Path(path) / MANIFEST).read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise ValueError(f"{path}: cannot read {MANIFEST}: {exc}") from exc
    if (
        not isinstance(man, dict)
        or man.get("format") != FORMAT
        or not isinstance(man.get("weight_map"), dict)
        or not man["weight_map"]
        or not isinstance(man.get("base_model"), str)
        or not man["base_model"].strip()
        or not isinstance(man.get("files"), dict)
    ):
        raise ValueError(f"{path}: {MANIFEST} is not a {FORMAT} manifest")
    shard_values = list(man["weight_map"].values())
    valid_shards = all(
        isinstance(name, str)
        and name
        and name not in {".", ".."}
        and ":" not in name
        and Path(name).name == name
        and "/" not in name
        and "\\" not in name
        for name in shard_values
    )
    if (
        not valid_shards
        or set(shard_values) != set(man["files"])
    ):
        raise ValueError(f"{path}: {MANIFEST} has an invalid shard mapping")
    for name in set(shard_values):
        metadata = man["files"][name]
        if (
            not isinstance(metadata, dict)
            or not isinstance(metadata.get("bytes"), int)
            or metadata["bytes"] < 0
            or not isinstance(metadata.get("sha256"), str)
            or not re.fullmatch(r"[0-9a-f]{64}", metadata["sha256"])
        ):
            raise ValueError(f"{path}: {MANIFEST} has invalid metadata for shard {name}")
    return man


def sha256_file(path, chunk=1 << 20):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(chunk), b""):
            h.update(block)
    return h.hexdigest()


def plan_shards(sizes, limit_bytes):
    shards, cur, cur_bytes = [], [], 0
    for name, n in sizes.items():
        if cur and cur_bytes + n > limit_bytes:
            shards.append(cur)
            cur, cur_bytes = [], 0
        cur.append(name)
        cur_bytes += n
    if cur:
        shards.append(cur)
    return shards


def is_trained_name(param_name, freeze):
    m = re.search(r"layer\.(\d+)\.", param_name)
    return not ("embeddings" in param_name or (m and int(m.group(1)) < freeze))


def is_loadable(path):
    p = Path(path)
    if not (p / "config.json").is_file():
        return False
    if is_compact(p):
        try:
            files = set(read_manifest(p)["weight_map"].values())
        except ValueError:
            return False
        return all((p / f).is_file() for f in files)
    if any((p / n).is_file() for n in ("model.safetensors", "pytorch_model.bin")):
        return True
    for index_name in ("model.safetensors.index.json", "pytorch_model.bin.index.json"):
        index_path = p / index_name
        if not index_path.is_file():
            continue
        try:
            index = json.loads(index_path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        weight_map = index.get("weight_map") if isinstance(index, dict) else None
        if not isinstance(weight_map, dict) or not weight_map:
            continue
        shards = list(weight_map.values())
        if any(
            not isinstance(shard, str)
            or not shard
            or shard in {".", ".."}
            or ":" in shard
            or Path(shard).name != shard
            or "/" in shard
            or "\\" in shard
            for shard in shards
        ):
            continue
        if all((p / shard).is_file() for shard in set(shards)):
            return True
    return False


def check_files(path, manifest=None, verify_hash=True):
    p = Path(path)
    man = manifest or read_manifest(p)
    for fname, meta in man["files"].items():
        f = p / fname
        if not f.is_file():
            raise ValueError(f"{p}: shard {fname} is missing")
        if f.stat().st_size != meta["bytes"]:
            raise ValueError(f"{p}: shard {fname} has {f.stat().st_size} bytes, expected {meta['bytes']} "
                             "(incomplete copy or git-lfs pointer?)")
        if verify_hash and sha256_file(f) != meta["sha256"]:
            raise ValueError(f"{p}: shard {fname} is corrupted (SHA-256 mismatch)")


def folder_report(path):
    sizes = [f.stat().st_size for f in Path(path).rglob("*") if f.is_file()]
    return sum(sizes) / 1e6, max(sizes, default=0) / 1e6, len(sizes)


def save_compact(model, tokenizer, out_dir, base_hf, shard_mb=DEFAULT_SHARD_MB, names=None, revision=None):
    import torch
    params = dict(model.named_parameters())
    if names is None:
        names = [n for n, p in params.items() if p.requires_grad]
    if not names:
        raise ValueError("No trained parameters to save (everything is frozen?)")
    tensors = {n: params[n].detach().to("cpu", torch.float16).contiguous().clone() for n in names}
    if revision is None:
        revision = getattr(model.config, "_commit_hash", None)
    _write(tensors, model.config, tokenizer, out_dir, base_hf, revision, shard_mb)


def _write(tensors, config, tokenizer, out_dir, base_hf, revision, shard_mb):
    from safetensors.torch import save_file
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    for pattern in ("delta-*.safetensors", "model*.safetensors", "model*.safetensors.index.json",
                    "pytorch_model*.bin", "pytorch_model*.bin.index.json"):
        for old in out.glob(pattern):
            old.unlink()

    sizes = {n: t.numel() * t.element_size() for n, t in tensors.items()}
    shards = plan_shards(sizes, int(shard_mb * 1024 * 1024))
    weight_map, files = {}, {}
    for i, group in enumerate(shards, 1):
        fname = f"delta-{i:05d}-of-{len(shards):05d}.safetensors"
        save_file({n: tensors[n] for n in group}, str(out / fname), metadata={"format": "pt"})
        for n in group:
            weight_map[n] = fname
        files[fname] = {"sha256": sha256_file(out / fname), "bytes": (out / fname).stat().st_size}

    config.save_pretrained(out)
    if tokenizer is not None:
        tokenizer.save_pretrained(out)
    manifest = {"format": FORMAT, "base_model": base_hf, "base_revision": revision, "dtype": "float16",
                "num_tensors": len(tensors), "trained_params": int(sum(t.numel() for t in tensors.values())),
                "weight_map": weight_map, "files": files}
    tmp = out / (MANIFEST + ".tmp")
    tmp.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    os.replace(tmp, out / MANIFEST)


def convert_full_to_compact(src_dir, dst_dir, base_hf, freeze, tokenizer=None, shard_mb=DEFAULT_SHARD_MB):
    import torch
    from transformers import AutoConfig, AutoModelForSequenceClassification, AutoTokenizer
    if Path(src_dir).resolve() == Path(dst_dir).resolve():
        raise ValueError("dst_dir must differ from src_dir (the full weights would be deleted)")
    model = AutoModelForSequenceClassification.from_pretrained(str(src_dir), torch_dtype=torch.float32)
    names = [n for n, _ in model.named_parameters() if is_trained_name(n, freeze)]
    revision = getattr(AutoConfig.from_pretrained(base_hf), "_commit_hash", None)
    tok = tokenizer or AutoTokenizer.from_pretrained(str(src_dir))
    save_compact(model, tok, dst_dir, base_hf, shard_mb=shard_mb, names=names, revision=revision)


def load_compact(path, torch_dtype=None, verify=True, base=None):
    import torch
    from safetensors.torch import load_file
    from transformers import AutoConfig, AutoModelForSequenceClassification

    p = Path(path)
    man = read_manifest(p)
    check_files(p, man, verify_hash=verify)
    config = AutoConfig.from_pretrained(str(p))
    source = str(base) if base else man["base_model"]
    try:
        model = AutoModelForSequenceClassification.from_pretrained(
            source, config=config, revision=None if base else man.get("base_revision"))
    except Exception as exc:
        raise RuntimeError(
            f"Cannot load the pretrained base '{source}' needed by the compact checkpoint {p}. It is "
            "downloaded once from the Hugging Face Hub and cached; connect to the internet once "
            "(or pass base=<local folder>).") from exc

    params = dict(model.named_parameters())
    seen = set()
    with torch.no_grad():
        for fname in sorted(set(man["weight_map"].values())):
            for name, tensor in load_file(str(p / fname)).items():
                if name not in params:
                    raise ValueError(f"{p}: tensor '{name}' does not exist in {source}")
                if tuple(params[name].shape) != tuple(tensor.shape):
                    raise ValueError(f"{p}: tensor '{name}' has shape {tuple(tensor.shape)}, "
                                     f"expected {tuple(params[name].shape)}")
                params[name].copy_(tensor.to(params[name].dtype))
                seen.add(name)
    missing = set(man["weight_map"]) - seen
    if missing:
        raise ValueError(f"{p}: {len(missing)} tensors listed in {MANIFEST} were not found in the shards")
    if torch_dtype is not None:
        model = model.to(torch_dtype)
    return model.eval()


def load_classifier(path, torch_dtype=None, **kwargs):
    if is_compact(path):
        return load_compact(path, torch_dtype=torch_dtype, **kwargs)
    from transformers import AutoModelForSequenceClassification
    return AutoModelForSequenceClassification.from_pretrained(str(path), torch_dtype=torch_dtype, **kwargs)


def verify_equivalence(full_dir, compact_dir, texts, max_len=128, tol=0.02):
    import torch
    from transformers import AutoTokenizer
    tok = AutoTokenizer.from_pretrained(str(compact_dir))
    enc = tok([str(t) for t in texts], truncation=True, max_length=max_len, padding=True, return_tensors="pt")
    inputs = {k: v for k, v in enc.items() if k in ("input_ids", "attention_mask")}
    probs = []
    for folder in (full_dir, compact_dir):
        model = load_classifier(folder, torch_dtype=torch.float32)
        with torch.inference_mode():
            probs.append(torch.softmax(model(**inputs).logits.float(), -1))
        del model
    diff = (probs[0] - probs[1]).abs().max().item()
    same = bool((probs[0].argmax(1) == probs[1].argmax(1)).all())
    return {"max_abs_prob_diff": diff, "same_labels": same, "ok": same and diff < tol}
