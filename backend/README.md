# FakeLENS.ai — Backend (Phases 2–6)

Django + Django REST Framework + PostgreSQL API for FakeLENS.ai: classification
with four fine-tuned multilingual transformers, LIME/SHAP explanations, and a
generative layer that describes predictions without ever changing them.

---

## 1. Setup

```bash
cd backend
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
# PostgreSQL must be running and match DB_* in .env (see ../docker-compose.yml)
cp -n .env.example .env            # PowerShell: if (!(Test-Path .env)) { Copy-Item .env.example .env }
python -c "from django.core.management.utils import get_random_secret_key as k; print(k())"
# paste the output into DJANGO_SECRET_KEY in .env

python manage.py makemigrations accounts chatbot detection explainability
python manage.py migrate
python manage.py createsuperuser        # optional, for /admin/
python manage.py check_models           # tells you exactly what is installed
python manage.py runserver
```

The API is then at **http://127.0.0.1:8000/api/**, and the admin at `/admin/`.

For the DigitalOcean Droplet Docker deployment configuration, see
[`DEPLOY_DIGITALOCEAN.md`](./DEPLOY_DIGITALOCEAN.md).

`torch` is the heavy install. The CPU wheel in `requirements.txt` works
everywhere; for GPU inference install the CUDA build first:

```bash
pip install torch --index-url https://download.pytorch.org/whl/cu121
pip install -r requirements.txt
```

## 2. Install the trained weights

**This is the one dependency the code cannot supply.** The notebook's last section
(**10. Compact checkpoints for GitHub**) writes four small folders to Google Drive:

```
<Drive>/fake_news_colab/fake_news/models_compact/
├── mbert/
├── xlmr_base/
├── distilbert/
└── banglabert/
```

Each folder holds only the trained layers (fp16, shards of at most 40 MB, about 45-90 MB per model instead of
220-556 MB) plus `config.json`, the tokenizer files and `compact.json`, so it can be committed to GitHub.
Copy all four into `backend/ai_engine/models/` (or point `FAKELENS_MODEL_DIR` elsewhere).

On first use the loader downloads the pretrained base once from the Hugging Face Hub (pinned to the revision
used for training and cached), checks every shard's SHA-256 and copies the trained tensors over it. A machine
without internet needs the base in the Hub cache once. Old full `save_pretrained` folders still load; they are
git-ignored because of GitHub's 100 MB limit.

Then verify:

```bash
python manage.py check_models
```

```
FakeLENS.ai model check
  Model directory : /…/backend/ai_engine/models
  Max length      : 128 tokens
  Label mapping   : {'Fake': 0, 'Real': 1}
  Device          : cpu

  [ready]   mBERT                      /…/models/mbert
  [MISSING] BanglaBERT                 /…/models/banglabert
            missing: <the folder itself>
```

Until a checkpoint is present, `/api/detection/analyze/` returns **503** with
the path it searched. It does not fall back to an untrained base model and it
does not return a guessed label — a wrong prediction presented as a real one
would be worse than an error.

## 3. Endpoints

### Authentication — `/api/auth/`
| Method | Path | Body | Returns |
|---|---|---|---|
| POST | `register/` | `username, email, password, password2` | `{ token, user }` |
| POST | `login/` | `username, password` | `{ token, user }` |
| POST | `logout/` | — | deletes the token |
| GET/PATCH | `profile/` | — | the requesting user |

Send the token as `Authorization: Token <key>`.

### Chat — `/api/chat/`
| Method | Path | Notes |
|---|---|---|
| GET/POST | `conversations/` | list / create |
| GET | `conversations/{id}/` | includes all messages, results and explanations |
| PATCH | `conversations/{id}/` | rename |
| DELETE | `conversations/{id}/` | cascades to messages, results, explanations |
| GET | `conversations/{id}/messages/` | the thread |
| POST | `conversations/{id}/messages/` | **runs the whole pipeline** |

`POST …/messages/` returns:

```json
{
  "user_message": { "id": 11, "role": "user", "content": "…" },
  "assistant_message": {
    "id": 12, "role": "assistant", "content": "…explanation…",
    "detection_result": { "predicted_label": "Fake", "…": "…",
                          "explanation": { "lime": [], "shap": [] } }
  },
  "conversation": { "id": 3, "title": "…" },
  "meta": { "route": "analysis", "detected_language": "English", "model_name": "xlmr_base" }
}
```

### Detection — `/api/detection/`
| Method | Path | Notes |
|---|---|---|
| POST | `analyze/` | `text` or a `.txt`/`.md` `file`, plus `model`, `conversation`, `explain` |
| GET | `history/` | filters: `?label=Fake&language=Bangla&q=search` |
| GET | `results/{id}/` | one result with its explanation |
| GET | `status/` | which checkpoints exist, which are missing, and where |
| POST | `language/` | script-ratio language detection, no model loaded |

### Explainability — `/api/explainability/{result_id}/`
`GET` returns the stored evidence; `POST` recomputes it.

### Analytics — `/api/analytics/overview/`
Counts and averages over the requesting user's own results.

## 4. How a turn is processed

```
POST /api/chat/conversations/{id}/messages/
   │
   ├─ normalise + detect language        detection/language.py   (Bengali-block ratio)
   ├─ route the message                  chatbot/orchestration.py
   │     ≥25 words or ≥180 chars         -> classify
   │     short + a prior analysis        -> follow-up question
   │     short + nothing analysed        -> ask for an article
   ├─ select the model                   detection/selection.py
   │     Bangla  -> BanglaBERT
   │     English -> XLM-RoBERTa base
   │     Mixed   -> bilingual fallback (never BanglaBERT)
   ├─ classify                           ai_engine/inference.py  -> [P(Fake), P(Real)]
   ├─ explain                            explainability/services.py
   │     LIME  (12 features, 500 samples, label=1)
   │     SHAP  (Kernel SHAP over word presence, 30 words, 300 samples)
   └─ describe                           ai_engine/generation.py
         English + flan-t5  -> FLAN-T5 base
         Bangla / no model  -> LIME/SHAP evidence template
```

The generative layer is handed the specified context — original text,
detected language, predicted label, both probabilities, model name, LIME and
SHAP — and the label and probabilities in the response always come from
`inference.classify()`. The FLAN-T5 path appends the numbers and the caveat
*after* generation, so they cannot be paraphrased away.

## 5. Model selection rules

| Input | Model | Why |
|---|---|---|
| Bangla | BanglaBERT | fine-tuned on Bangla only |
| English | XLM-RoBERTa base | best bilingual validation macro-F1 in the notebook |
| Mixed / Unknown | XLM-R → mBERT → DistilBERT | validated multilingual fallback |

All four stay selectable from the UI so model comparison remains possible.
One rule is not negotiable: BanglaBERT is **refused** for English input
(HTTP 503 with an explanation) because it never saw English in training —
applying it there would be an unvalidated extrapolation, not a prediction.

## 6. Configuration

Every value lives in `.env` (see `.env.example`). The ones that matter most:

| Variable | Default | Effect |
|---|---|---|
| `FAKELENS_MODEL_DIR` | `ai_engine/models` | where the checkpoints live |
| `FAKELENS_PRELOAD_MODELS` | `False` | load at boot vs. on first request |
| `FAKELENS_PRELOAD_GENERATION` | `True` | load FLAN-T5 at backend startup so generation status reports its real loaded state |
| `FAKELENS_DEVICE` | `auto` | `cpu` / `cuda` / `auto` |
| `FAKELENS_MAX_LEN` | `128` | **must match training** |
| `FAKELENS_LIME_SAMPLES` | `500` | lower if CPU requests time out |
| `FAKELENS_SHAP_SAMPLES` | `300` | lower if CPU requests time out |
| `FAKELENS_XAI_TIMEOUT` | `120` | budget checked between LIME and SHAP |
| `FLAN_T5_MODEL` | `google/flan-t5-base` | Hugging Face checkpoint used for English explanations and follow-ups |
| `FAKELENS_THROTTLE_DETECTION` | `20/min` | per-user cap on inference endpoints |

**Performance note.** On CPU, classification is fast (tens of milliseconds)
but LIME at 500 samples and SHAP at 300 means ~800 extra forward passes per
analysis and can take 30–90 seconds. Options: run on GPU, lower the sample
counts, or send `explain: false` to `/analyze/` and compute evidence later via
`POST /api/explainability/{id}/`. The frontend and deployment examples allow
180 s for a full CPU request.

## 7. Tests

```bash
python manage.py test
```

45 tests covering language detection, the notebook's `title | text` format,
model-selection rules, auth and token invalidation, per-user isolation on
every endpoint, message routing, and the honesty guarantees (a missing
checkpoint yields 503 and leaves **no** result and **no** assistant turn
behind; a generation failure degrades to the template rather than to a
different verdict).

Inference is patched where a prediction is needed, so the suite runs without
the weights. Nothing in it asserts a model's accuracy.

## 8. Security

- DRF `TokenAuthentication`; logout deletes the token server-side
- `IsAuthenticated` is the global default; every queryset filters on
  `request.user`, so another user's IDs return 404 rather than 403 and cannot
  be enumerated
- Passwords hashed by `create_user`, validated by Django's validators
  (length, common, numeric, similarity); login responses are identical for a
  bad password and an unknown username
- Throttling: `20/min` on inference endpoints, `240/hour` per user
- CORS restricted to `CORS_ALLOWED_ORIGINS`; no wildcard
- Uploads: extension, size and UTF-8 decode all validated before any model
  sees the bytes
- Secrets only in `.env`, which `.gitignore` excludes; nothing is exposed to
  the frontend
- With `DJANGO_DEBUG=False`: HSTS, SSL redirect, secure cookies, nosniff,
  `X-Frame-Options: DENY`, and a hard requirement that `DJANGO_SECRET_KEY` is set

## 9. Deployment

```bash
export DJANGO_DEBUG=False
export DJANGO_SECRET_KEY="<generated>"
export DJANGO_ALLOWED_HOSTS=api.example.com
export CORS_ALLOWED_ORIGINS=https://app.example.com

python manage.py migrate
python manage.py collectstatic --noinput
python manage.py check --deploy
python manage.py check_models

pip install gunicorn
gunicorn config.wsgi:application --bind 0.0.0.0:8000 --workers 2 --threads 4 --timeout 180
```

Sizing notes:
- Each worker loads its own copy of the weights. Four transformers at fp32 is
  roughly 2–3 GB per worker; the default FLAN-T5 preload adds about 1 GB per
  worker. Keep `--workers` low and use `--threads`.
- `--timeout 180` because a LIME + SHAP analysis can outlast the 30 s default.
- `FAKELENS_PRELOAD_MODELS=True` trades boot time for a warm first request.
- The database is PostgreSQL (`DB_*` variables in `.env`). Use a managed or
  dedicated instance, set `DB_SSLMODE=require` for remote hosts, and keep
  `DB_CONN_MAX_AGE` > 0 to reuse connections across requests.

## 10. What this backend does not claim

- A prediction is a model judgement about *text*, not a verified fact. Nothing
  here checks a claim against the world; `/analyze/` says so in its payload.
- `confidence` is the winning softmax probability — the model's certainty, not
  its accuracy, and not a probability that the article is true.
- LIME and SHAP explain how the model responded to this wording. They are not
  evidence that a statement is true or false.
- If a checkpoint's own `id2label` disagrees with `Fake=0, Real=1`, the loader
  logs a warning rather than silently reading the probability columns the
  wrong way round.
