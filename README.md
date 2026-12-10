# FakeLENS.ai

**See Beyond the Headlines.**
*Analyze. Detect. Understand. Verify.*

A Generative-AI-powered multilingual (Bangla + English) fake-news detection and
analysis chatbot. Paste an article, get a classification from fine-tuned
transformers, see the LIME/SHAP evidence behind it, and ask follow-up questions
in either language.

FakeLENS.ai is not just a classifier — it is a conversational news-analysis
platform. It is also not a fact checker, and it says so everywhere it matters.

---

## Stack

| Layer | Technology |
|---|---|
| Frontend | React 18, JavaScript, Tailwind CSS, React Router DOM, Axios, Lucide React, Recharts |
| Backend | Python, Django, Django REST Framework, django-cors-headers, DRF token auth |
| Database | PostgreSQL 14+ (tested target: 18) |
| AI/ML | PyTorch, Hugging Face Transformers, mBERT, XLM-RoBERTa base, DistilBERT multilingual, BanglaBERT |
| XAI | LIME, SHAP |
| Generation | FLAN-T5 base (local) |

---

## Quick start

Two terminals.

**Terminal 1 — backend**

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
docker compose -f ../docker-compose.yml up -d db   # or use your own PostgreSQL
cp -n .env.example .env           # then set DB_PASSWORD (default dev value: fakelens_dev_password)
python manage.py makemigrations accounts chatbot detection explainability
python manage.py migrate
python manage.py check_models   # shows which checkpoints are installed
python manage.py runserver      # http://127.0.0.1:8000
```

**Terminal 2 — frontend**

```bash
cd frontend
npm install
cp -n .env.example .env
npm run dev                     # http://localhost:5173
```

Register an account in the UI and paste an article.

**Frontend only, no backend:** leave `VITE_USE_MOCK=true` and run just
terminal 2. The whole interface works; nothing is classified, and every
analysis card is labelled a placeholder rather than a prediction.

---

## Install the trained weights

The notebook's last section writes the four fine-tuned models as small compact folders
(trained layers only, fp16, files of at most 40 MB, safe to commit to GitHub) to Google Drive:

```
<Drive>/fake_news_colab/fake_news/models_compact/{mbert,xlmr_base,distilbert,banglabert}/
```

Copy all four folders into `backend/ai_engine/models/`, then run
`python manage.py check_models`. Until then, detection endpoints return HTTP
503 naming the path they searched — the backend will not substitute an
untrained base model or a guessed label. The pretrained base of each model is
downloaded once from the Hugging Face Hub on first use and cached.

---

## Layout

```
fakelens/
├── README.md                  this file
├── STRUCTURE.md               annotated tree + phase status
├── frontend/                  React + Tailwind SPA   (see frontend/README.md)
└── backend/                   Django REST API        (see backend/README.md)
    ├── config/                settings, urls, throttling, exception handler
    ├── accounts/              register / login / logout / profile
    ├── chatbot/               Conversation, Message, turn orchestration
    ├── detection/             language detection, model selection, DetectionResult
    ├── explainability/        LIME + SHAP runners, Explanation
    └── ai_engine/             registry, loader, inference, generation
```

---

## Configuration from the research notebook

Served values are copied from
`A_Generative_AI_Assisted_Fake_News_Detection.ipynb` so the deployment cannot
drift from training. They live in `backend/ai_engine/registry.py` and are
mirrored in the frontend's model list.

| Key | Value |
|---|---|
| Labels | `Fake = 0`, `Real = 1` |
| Max length | 128 tokens |
| Input format | `"{title} | {text}"` |
| mBERT | `google-bert/bert-base-multilingual-cased` — Bangla + English |
| XLM-R base | `FacebookAI/xlm-roberta-base` — Bangla + English |
| DistilBERT | `distilbert/distilbert-base-multilingual-cased` — Bangla + English |
| BanglaBERT | `csebuetnlp/banglabert` — **Bangla only** |
| LIME | `LimeTextExplainer`, bow, 12 features, 500 samples, `label=1` |
| SHAP | Kernel SHAP over word presence, 30 words, 300 samples |
| XAI window | first 120 words |
| Generation | FLAN-T5 base for English; evidence template for Bangla |

The models were **not** retrained. The backend loads the existing weights.

---

## Phase status

| Phase | Scope | State |
|---|---|---|
| 1 | Frontend UI/UX, branding, chat, sidebar, theme, responsive | Done |
| 2 | Django, DRF, PostgreSQL, token auth | Done |
| 3 | Conversation/Message models, history, per-user access | Done |
| 4 | Model loading, language-aware selection, prediction API | Done — needs the weights copied in |
| 5 | LIME + SHAP endpoints and visualisation | Done |
| 6 | FLAN-T5 generation for English explanations and follow-ups | Done |
| 7 | Integration, tests, security, performance, deployment docs | Done |

### Known limits, stated plainly

- **Follow-up questions.** English follow-ups are generated by the local
  FLAN-T5 model using the stored analysis and conversation. If generation
  fails, the app returns a deterministic summary. Bengali follow-ups use that
  summary because FLAN-T5 does not support Bengali script reliably.
- **Bangla generation.** FLAN-T5's vocabulary has no Bengali script, so Bangla
  explanations come from the LIME/SHAP template — the notebook's own approach.
- **CPU speed.** Classification is fast; LIME + SHAP at notebook settings add
  roughly 800 forward passes and can take 30–90 s on CPU. Use a GPU, lower
  `FAKELENS_LIME_SAMPLES`/`FAKELENS_SHAP_SAMPLES`, or defer evidence with
  `explain: false`.
- **PostgreSQL** handles concurrent writes, so multiple gunicorn workers are safe.

---

## What FakeLENS.ai does and does not claim

It classifies *text*. It compares an article's wording against patterns learned
from a labelled Bangla/English dataset, and it explains which words moved that
decision.

It does not verify claims against the world. There is no retrieval step and no
external fact-check source, so:

- a prediction is always presented as a **model classification**, never as
  confirmation;
- "Likely Real" carries an explicit note that the article has **not** been
  independently fact-checked;
- `confidence` is the winning probability — the model's certainty, not its
  accuracy and not a probability of truth;
- LIME and SHAP explain **model behaviour**, not truth, and render an
  "unavailable" state rather than invented weights;
- the generative layer receives the prediction as fixed input and cannot
  change it; if it fails, the response degrades to an evidence template rather
  than to a different verdict;
- a missing checkpoint produces an error naming the path, never a fallback
  prediction from an untrained model.

Analytics counts describe what the classifiers predicted on text you
submitted. They are not a measure of model accuracy, nor of how much
misinformation exists.

---

## Tests

```bash
cd backend && python manage.py test     # 39 tests, no model weights required
```

Covers language detection, the training input format, every model-selection
rule, auth and token invalidation, per-user isolation on all endpoints, chat
routing, and the honesty guarantees above.
