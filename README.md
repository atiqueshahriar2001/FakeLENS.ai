# FakeLENS.ai

**See Beyond the Headlines.**
*Analyze. Detect. Understand. Verify.*

FakeLENS.ai is a full-stack, Generative-AI-assisted fake-news analysis platform for
Bangla and English text. Users sign in, paste a news article (or attach a `.txt` /
`.md` file) into a conversational interface, and receive a classifier prediction —
Fake or Real, with probabilities — together with explainable-AI evidence (LIME and
SHAP) showing which words drove the decision, and a generated explanation in the
user's language.

FakeLENS.ai is a **text classifier with explanations**, not a fact checker. It never
claims to verify an article against external sources, and the interface labels every
result accordingly. See [Scope and honesty guarantees](#scope-and-honesty-guarantees).

---

## Table of Contents

- [Features](#features)
- [Tech Stack](#tech-stack)
- [Architecture](#architecture)
- [How the Frontend and Backend Interact](#how-the-frontend-and-backend-interact)
- [Repository Layout and Project Structure](#repository-layout-and-project-structure)
- [Prerequisites](#prerequisites)
- [Quick Start (Full-Stack)](#quick-start-full-stack)
- [Frontend-Only Demo Mode](#frontend-only-demo-mode)
- [Configuration](#configuration)
- [Model Weights](#model-weights)
- [AI/ML Pipeline](#aiml-pipeline)
- [API Overview](#api-overview)
- [Deployment](#deployment)
- [Testing](#testing)
- [Troubleshooting](#troubleshooting)
- [Security Notes](#security-notes)
- [Scope and Honesty Guarantees](#scope-and-honesty-guarantees)

---

## Features

- **Conversational analysis** — a ChatGPT-style workspace with a collapsible,
  searchable sidebar, conversation history, rename/delete, and recency grouping.
- **Bangla + English support** — automatic language detection (Bengali-script
  ratio), language-aware model selection, and Bangla or English responses.
- **Four fine-tuned transformers** — mBERT, XLM-RoBERTa base, multilingual
  DistilBERT, and BanglaBERT, selectable per chat or chosen automatically.
- **Explainable AI** — LIME word-level evidence and SHAP contribution scores
  rendered as bars, highlighting, charts, and tables; positive weights push
  toward Real, negative toward Fake.
- **Generated explanations** — FLAN-T5 (`google/flan-t5-base`) describes English
  predictions and answers English follow-ups; Bangla explanations use a
  deterministic LIME/SHAP evidence template. Generation can describe a verdict
  but can never change it.
- **Follow-up questions** — short questions about an already-analysed article are
  routed to the generative layer using the stored analysis and conversation.
- **Dashboard, history, and settings** — per-user analytics (Recharts),
  filterable analysis history with a detail drawer, and account settings.
- **Polished UX** — dark/light theme persisted in the browser, responsive
  mobile layout, loading skeletons, toasts, keyboard-accessible controls, and
  normalised API error messages.

## Tech Stack

| Layer | Technology |
|---|---|
| Frontend | React 18, Vite 6, JavaScript (ES modules), React Router DOM 7, Tailwind CSS 3, Axios, Lucide React, Recharts |
| Backend | Python, Django 6.1, Django REST Framework 3.18, django-cors-headers, DRF token authentication, WhiteNoise, Gunicorn |
| Database | PostgreSQL 14+ (via `DATABASE_URL` or individual `DB_*` variables) |
| AI/ML | PyTorch, Hugging Face Transformers, Safetensors |
| Classifier models | mBERT, XLM-RoBERTa base, multilingual DistilBERT, BanglaBERT (fine-tuned checkpoints) |
| Explainability | LIME, SHAP, scikit-learn |
| Generation | FLAN-T5 base (local) |
| Deployment | Frontend: Vercel; Backend: Dockerized Django application hosted on a CloudJinix VPS; Database: Neon PostgreSQL |

## Architecture

FakeLENS.ai is a decoupled full-stack application: a React single-page
application (SPA) in `frontend/` talks to a Django REST API in `backend/` over
HTTP/JSON. In production, the frontend is hosted on Vercel, the Dockerized
Django backend runs on a CloudJinix VPS, and Neon PostgreSQL stores users,
conversations, messages, detection results, and explanations. Model inference
runs inside the Django process (`backend/ai_engine/`).

```mermaid
flowchart TB
    U["User browser"]

    subgraph VERCEL["Frontend hosting — Vercel"]
        FE["FakeLENS.ai frontend<br/>React.js · Vite · Tailwind CSS"]
        P["Application pages<br/>Chat · Dashboard · History · Settings · Login · Register"]
        S["Frontend services<br/>authService · chatService · detectionService"]
        A["api.js — Axios client<br/>Token authentication"]
        FE --> P --> S --> A
    end

    subgraph VPS["Backend hosting — CloudJinix VPS"]
        DOCKER["Docker container"]
        subgraph DJANGO["Django REST API"]
            AC["accounts<br/>register · login · logout · profile"]
            CB["chatbot<br/>conversations · messages · orchestration"]
            DT["detection<br/>language · model selection · results"]
            EX["explainability<br/>LIME · SHAP runners"]
            AI["ai_engine<br/>model loading · inference · generation"]
            MODELS["AI model files / checkpoints<br/>mBERT · XLM-RoBERTa · DistilBERT<br/>BanglaBERT · FLAN-T5"]
            CB --> DT --> AI
            DT --> EX
            AI <--> MODELS
        end
        DOCKER --> DJANGO
    end

    DB[("Neon PostgreSQL<br/>users · conversations · messages<br/>detection results · explanations")]

    U --> FE
    A -- "HTTPS / JSON<br/>https://api.fakelens-ai.xyz/api" --> DOCKER
    AC --> DB
    CB --> DB
    DT --> DB
    EX --> DB
```

### Backend modules

| Module | Responsibility |
|---|---|
| `config/` | Django settings, root URLs, throttling, exception handler, WSGI/ASGI entry points |
| `accounts/` | Registration, login, logout, and user profile |
| `chatbot/` | `Conversation` and `Message` models; `orchestration.py` routes each user turn (article → classify, short follow-up → answer, otherwise prompt for an article) |
| `detection/` | Bengali-script language detection, language-aware model selection, input preprocessing, and `DetectionResult` storage |
| `explainability/` | LIME and SHAP runners, stored `Explanation` evidence |
| `ai_engine/` | Model registry (values copied from the research notebook), checkpoint loading, classification inference, and FLAN-T5/template generation |

## How the Frontend and Backend Interact

### Request path

1. The user interacts with the React SPA (routes: `/`, `/c/:conversationId`,
   `/dashboard`, `/history`, `/settings`, plus public `/login` and `/register`;
   protected routes redirect unauthenticated users).
2. Page components call the service layer (`frontend/src/services/`):
   `authService.js`, `chatService.js`, and `detectionService.js`. In demo mode
   (`VITE_USE_MOCK=true`) these call the in-browser `mockBackend.js` adapter
   instead — no request leaves the browser and no prediction is fabricated.
3. Services use the shared Axios instance in `api.js`, which attaches
   `Authorization: Token <key>` from the stored token (`localStorage` key
   `fakelens.token`) and normalises errors (including timeouts and 503s from
   missing checkpoints) for display.
4. Django authenticates the token (DRF `TokenAuthentication`), enforces
   `IsAuthenticated` by default, and filters every queryset by the requesting
   user, so another user's resources return `404`, not `403`.

### Base URL resolution

`VITE_API_BASE_URL` is read from the **repository-root `.env`** (Vite is
configured with `envDir: '..'`):

| Environment | API base URL |
|---|---|
| Development | `VITE_API_BASE_URL` if set (`.env.example` sets `http://127.0.0.1:8000/api`); otherwise `http://127.0.0.1:8000/api`. `vite.config.js` also defines an `/api` dev proxy to `http://127.0.0.1:8000` for relative requests. |
| Production | `https://api.fakelens-ai.xyz/api` (Django API hosted separately from the Vercel frontend). |

Cross-origin development calls are permitted by the backend's
`CORS_ALLOWED_ORIGINS` (defaults to `http://localhost:5173` and
`http://127.0.0.1:5173`); there is no wildcard.

### Authentication flow

- `POST /api/auth/register/` and `POST /api/auth/login/` return
  `{ token, user }`; the frontend persists the token and sends it as
  `Authorization: Token <key>` on subsequent requests.
- `POST /api/auth/logout/` deletes the token server-side.
- Passwords are hashed by Django and validated by Django's password validators.

### Analysis flow (one chat turn)

```text
ChatPage / ChatInput
  → chatService.sendMessage()
  → POST /api/chat/conversations/{id}/messages/        { content }
  → chatbot.orchestration.handle_user_message()
      ├─ route: ≥25 words or ≥180 chars → analysis
      │         short + prior analysis  → follow-up
      │         short + nothing analysed → prompt for an article
      ├─ detection.language    Bengali-script ratio → Bangla / English / Mixed
      ├─ detection.selection   language-aware model choice (see AI/ML Pipeline)
      ├─ ai_engine.inference   → [P(Fake), P(Real)]  (Fake = 0, Real = 1)
      ├─ explainability        LIME + SHAP evidence (stored on the result)
      └─ ai_engine.generation  FLAN-T5 (English) or evidence template (Bangla)
  → assistant message carrying detection_result + explanation inline
  → AIResponse / DetectionResultCard / Lime·ShapExplanation components
```

The same pipeline is available without chat via
`POST /api/detection/analyze/` (`{ text }` or a `.txt`/`.md` upload, optional
`model`, `conversation`, and `explain` flags).

## Repository Layout and Project Structure

The tree below describes the files currently present in the repository. The
frontend is a React single-page app; the backend is a Django REST API.
Generated frontend output (`frontend/dist/`) and the model checkpoint files
are also present in this working copy.

```text
FakeLENS/
├── README.md                         this file — project overview and setup
├── .env.example                      shared frontend and backend environment template
├── .gitignore                        ignores the local root .env
├── .vercelignore                     deployment exclusions (full-size weights, node_modules, …)
├── vercel.json                       Vercel Services config (frontend + backend)
├── frontend/                         React 18, Vite, Tailwind CSS
│   ├── index.html                     Vite entry HTML
│   ├── package.json                   scripts and dependencies
│   ├── package-lock.json              locked npm dependency tree
│   ├── vite.config.js                 Vite configuration (dev server, /api proxy, root envDir)
│   ├── tailwind.config.js             Tailwind theme and extensions
│   ├── postcss.config.js              PostCSS configuration
│   ├── public/
│   │   └── favicon.svg
│   ├── dist/                          generated production build currently present
│   │   ├── index.html
│   │   ├── favicon.svg
│   │   └── assets/                    bundled JS and CSS
│   └── src/
│       ├── main.jsx                   mounts app and context providers
│       ├── App.jsx                    lazy routes and auth guards
│       ├── index.css                  Tailwind layers and app styles
│       ├── layouts/
│       │   └── MainLayout.jsx         protected workspace and sidebar shell
│       ├── pages/
│       │   ├── ChatPage.jsx
│       │   ├── LoginPage.jsx
│       │   ├── RegisterPage.jsx
│       │   ├── DashboardPage.jsx
│       │   ├── HistoryPage.jsx
│       │   └── SettingsPage.jsx
│       ├── components/                chat, result, explanation, and UI components
│       ├── context/
│       │   ├── AuthContext.jsx         session and authentication state
│       │   ├── ThemeContext.jsx        persisted light/dark theme
│       │   └── ToastContext.jsx        notifications
│       ├── hooks/
│       │   └── useChat.js              conversation and message actions
│       ├── services/
│       │   ├── api.js                  Axios client and API error handling
│       │   ├── authService.js          authentication requests
│       │   ├── chatService.js          conversation and message requests
│       │   ├── detectionService.js     detection, history, and analytics requests
│       │   └── mockBackend.js          explicit demo-mode adapter
│       └── utils/
│           ├── format.js               display formatting helpers
│           └── storage.js              browser storage helpers
│
└── backend/                           Django and Django REST Framework
    ├── manage.py                      Django management entry point
    ├── requirements.txt               Python dependencies
    ├── config/
    │   ├── settings.py                project settings
    │   ├── urls.py                    API, admin, and health routes
    │   ├── throttling.py              request throttling
    │   ├── exception_handler.py       API exception responses
    │   ├── asgi.py
    │   └── wsgi.py
    ├── accounts/                      registration, authentication, profile
    │   ├── models.py
    │   ├── serializers.py
    │   ├── views.py
    │   ├── urls.py
    │   ├── admin.py
    │   ├── tests.py
    │   └── migrations/
    ├── chatbot/                       conversations, messages, turn orchestration
    │   ├── models.py
    │   ├── orchestration.py            routes article analysis and follow-ups
    │   ├── serializers.py
    │   ├── views.py
    │   ├── urls.py
    │   ├── admin.py
    │   ├── tests.py
    │   └── migrations/
    ├── detection/                     language detection and classifier results
    │   ├── language.py                 Bengali-script ratio detection
    │   ├── selection.py               language-aware model selection
    │   ├── preprocessing.py            classifier input and explanation text prep
    │   ├── models.py
    │   ├── serializers.py
    │   ├── views.py                    analyze, status, history, and analytics views
    │   ├── urls.py
    │   ├── admin.py
    │   ├── tests.py
    │   └── migrations/
    ├── explainability/                 LIME and SHAP evidence
    │   ├── models.py                   stored explanation data
    │   ├── lime_runner.py
    │   ├── shap_runner.py
    │   ├── services.py                 runs and stores explanation stages
    │   ├── serializers.py
    │   ├── views.py
    │   ├── urls.py
    │   ├── admin.py
    │   └── migrations/
    ├── ai_engine/                     model loading, inference, and generation
    │   ├── registry.py                 model names, labels, and configuration
    │   ├── loader.py                   checkpoint loading and availability
    │   ├── compact_ckpt.py             compact checkpoint save/load (trained layers + pretrained base)
    │   ├── inference.py                classification
    │   ├── generation.py               generated explanation text
    │   ├── exceptions.py               model and explanation errors
    │   ├── apps.py
    │   ├── models.py                   model-related Django module
    │   ├── tests.py
    │   ├── test_compact.py
    │   ├── management/commands/
    │   │   └── check_models.py         checkpoint availability command
    │   └── models/                     checkpoint folders currently present
    │       ├── mbert/
    │       ├── xlmr_base/
    │       ├── distilbert/
    │       └── banglabert/
    └── scripts/
        └── create_postgres_db.sql      local PostgreSQL user/database bootstrap
```

Notes:

- The four checkpoint directories are present under `backend/ai_engine/models/`
  in this working copy; see [Model Weights](#model-weights) if a fresh clone
  does not include them.
- `frontend/dist/` is a local generated artifact (`npm run build` output), not
  a source module.
- The database is PostgreSQL (see the root `.env.example`); use a local
  PostgreSQL service or a managed instance.

## Prerequisites

| Tool | Version | Notes |
|---|---|---|
| Python | 3.12+ | with `venv` and `pip` |
| Node.js | 18 LTS or newer | with npm 9 or newer (`node -v && npm -v`) |
| PostgreSQL | 14+ | local service or a managed instance; see [Database setup](#database-setup) |
| Git | any recent | to clone the repository |

A GPU is optional. CPU inference works for classification; LIME/SHAP evidence
takes roughly 30–90 seconds per article on CPU (see
[Performance](#performance-notes)). For GPU inference, install the CUDA build
of PyTorch matching your GPU and driver first (see
https://pytorch.org/get-started/locally/ for the current index URL), then run
`pip install -r requirements.txt`.

## Quick Start (Full-Stack)

### 1. Create the shared environment file

Both tiers read a single `.env` at the repository root: Django loads it via
`python-dotenv`, and Vite is configured with `envDir: '..'`. Create it once,
before starting either server:

```bash
<<<<<<< HEAD
cp .env.example .env
=======
# from the repository root
cp .env.example .env          # Windows PowerShell: Copy-Item .env.example .env
>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
```

Then edit `.env` and set at least:

- `DJANGO_SECRET_KEY` — generate one with
  `python -c "from django.core.management.utils import get_random_secret_key as k; print(k())"`
  (required whenever `DJANGO_DEBUG=False`; a dev-only fallback is used otherwise).
- `DB_PASSWORD` — matching your PostgreSQL user (or configure `DATABASE_URL`
  instead; it takes precedence when set).
- `VITE_USE_MOCK=false` — the default in `.env.example` — so the frontend talks
  to Django.

Restart a server after editing `.env` (Vite and Django both read it at startup).

### 2. Database setup

PostgreSQL must be running and reachable before the backend starts. Either
point `DB_*` at an existing/managed instance, or create the local development
database (as a PostgreSQL superuser):

```bash
psql -U postgres -f backend/scripts/create_postgres_db.sql
```

This creates user `fakelens` / database `fakelens`, matching the defaults in
`.env.example` (`DB_HOST=localhost`, `DB_PORT=5432`).

### 3. Backend (Terminal 1)

```bash
cd backend
python -m venv .venv
<<<<<<< HEAD
source .venv/bin/activate
pip install -r requirements.txt
python manage.py makemigrations accounts chatbot detection explainability
python manage.py migrate
python manage.py check_models
python manage.py runserver
=======
source .venv/bin/activate            # Windows: .venv\Scripts\activate
pip install -r requirements.txt

python manage.py makemigrations accounts chatbot detection explainability
python manage.py migrate
python manage.py check_models        # verify model checkpoints (see Model Weights)
python manage.py runserver           # http://127.0.0.1:8000
>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
```

Optional: `python manage.py createsuperuser` for the Django admin at
`/admin/`. Verify the API with `curl http://127.0.0.1:8000/api/health/`.

### 4. Frontend (Terminal 2)

```bash
cd frontend
npm install
<<<<<<< HEAD
npm run dev
=======
npm run dev                          # http://localhost:5173
>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
```

Open **http://localhost:5173**, register an account, and paste an article into
the chat composer.

### Useful commands

| Location | Command | Effect |
|---|---|---|
| `frontend/` | `npm run dev` | Vite dev server (:5173) |
| `frontend/` | `npm run build` | production bundle into `frontend/dist/` |
| `frontend/` | `npm run preview` | serve the production bundle locally |
| `backend/` | `python manage.py runserver` | Django dev server (:8000) |
| `backend/` | `python manage.py check_models` | report installed/missing model checkpoints |
| `backend/` | `python manage.py test` | backend test suite (45 tests, no weights required) |
| `backend/` | `python manage.py migrate` | apply database migrations |

## Frontend-Only Demo Mode

To explore the UI without a backend or database, set `VITE_USE_MOCK=true` in
the root `.env`, then run only the frontend:

```bash
cd frontend
npm install
<<<<<<< HEAD
npm run dev
=======
npm run dev                          # http://localhost:5173
>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
```

The whole interface works locally — any credentials sign in, conversations are
kept in the browser — but **nothing is classified**: every analysis card is
explicitly labelled a layout placeholder ("No model prediction", neutral
0.5 / 0.5 values). Demo mode never fabricates a verdict.

## Configuration

All configuration lives in the repository-root `.env`; `.env.example`
documents every variable. The most important ones:

| Variable | Default | Effect |
|---|---|---|
| `DJANGO_DEBUG` | `True` locally | `False` enables production security settings and requires `DJANGO_SECRET_KEY` |
| `DJANGO_SECRET_KEY` | — | signing secret; generate one, never commit it |
| `DJANGO_ALLOWED_HOSTS` | `localhost,127.0.0.1` | allowed hosts (`.vercel.app` is added automatically on Vercel) |
| `DATABASE_URL` | unset | full PostgreSQL connection string; overrides `DB_*` when set |
| `DB_NAME` / `DB_USER` / `DB_PASSWORD` / `DB_HOST` / `DB_PORT` | `fakelens` / `fakelens` / dev password / `localhost` / `5432` | local PostgreSQL connection |
| `DB_SSLMODE` | `prefer` | use `require` for managed/remote databases |
| `CORS_ALLOWED_ORIGINS` | `http://localhost:5173,http://127.0.0.1:5173` | browser origins allowed to call the API |
| `VITE_API_BASE_URL` | `http://127.0.0.1:8000/api` (dev), `https://api.fakelens-ai.xyz/api` (prod) | Django REST API root used by the frontend |
| `VITE_USE_MOCK` | `false` | `true` = standalone demo mode, no backend calls |
| `FAKELENS_MODEL_DIR` | `ai_engine/models` | directory holding the four checkpoints |
| `FAKELENS_PRELOAD_MODELS` / `FAKELENS_PRELOAD_GENERATION` | `False` / `True` in code (both `False` in `.env.example`) | load classifier / FLAN-T5 weights at startup vs. on first request |
| `FAKELENS_DEVICE` | `auto` | `cpu`, `cuda`, or `auto` |
| `FAKELENS_MAX_LEN` | `128` | **must match training** — do not change casually |
| `FAKELENS_ENABLE_XAI` | `True` | enable LIME/SHAP evidence generation |
| `FAKELENS_LIME_SAMPLES` / `FAKELENS_LIME_FEATURES` | `500` / `12` | LIME cost/granularity |
| `FAKELENS_SHAP_SAMPLES` / `FAKELENS_SHAP_WORDS` | `300` / `30` | SHAP cost/granularity |
| `FAKELENS_XAI_TIMEOUT` | `120` | seconds budgeted between LIME and SHAP stages |
| `FAKELENS_THROTTLE_DETECTION` | `20/min` | rate limit on inference endpoints |
| `FLAN_T5_MODEL` | `google/flan-t5-base` | Hugging Face checkpoint for English generation |

#### Performance notes

Classification itself is fast (tens of milliseconds), but LIME (500 samples)
plus SHAP (300 samples) means roughly 800 additional forward passes per
article and can take 30–90 seconds on CPU. To speed up analysis, lower
`FAKELENS_LIME_SAMPLES` / `FAKELENS_SHAP_SAMPLES`, send `explain: false` to
`/api/detection/analyze/` and compute evidence later via
`POST /api/explainability/{result_id}/`, or use a GPU. The frontend allows
180 seconds per request.

## Model Weights

The backend loads **existing fine-tuned checkpoints**; models served by this
codebase were trained in the research notebook
(`A_Generative_AI_Assisted_Fake_News_Detection.ipynb`) and are **not retrained
at runtime**. Served values (labels, max length, input format, XAI settings)
are copied from that notebook into `backend/ai_engine/registry.py` so
deployment cannot drift from training.

Each model lives in `backend/ai_engine/models/{mbert,xlmr_base,distilbert,banglabert}/`
as a compact checkpoint (trained layers only, fp16, shards ≤ 40 MB, plus
`config.json`, tokenizer files, and `compact.json`). If your clone does not
include them, copy the four `models_compact/` folders produced by the
notebook's final section (Google Drive:
`<Drive>/fake_news_colab/fake_news/models_compact/`) into
`backend/ai_engine/models/`, then verify:

```bash
cd backend
<<<<<<< HEAD
python manage.py check_models
=======
python manage.py check_models     # [ready] / [MISSING] per model, with paths
>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
```

On first use, the loader downloads each model's pretrained base from the
Hugging Face Hub once (pinned to the training revision, SHA-256-checked, and
cached), then overlays the trained tensors. An offline machine needs that Hub
cache populated once. FLAN-T5 is likewise downloaded and cached on first use.

**Missing checkpoints are hard errors, by design:** detection endpoints return
HTTP 503 naming the exact path searched. The backend never substitutes an
untrained base model and never guesses a label.

## AI/ML Pipeline

### Models and selection rules

| Key | Base model | Trained on | Selected when |
|---|---|---|---|
| `banglabert` | `csebuetnlp/banglabert` | Bangla only | input detected as Bangla |
| `xlmr_base` | `FacebookAI/xlm-roberta-base` | Bangla + English | input detected as English (default) |
| `mbert` | `google-bert/bert-base-multilingual-cased` | Bangla + English | manual selection, or fallback |
| `distilbert` | `distilbert/distilbert-base-multilingual-cased` | Bangla + English | manual selection, or fallback |

Mixed/unknown language falls back through XLM-R → mBERT → DistilBERT.
BanglaBERT is **refused for English input** (HTTP 503 with an explanation): it
never saw English in training, so applying it there would be an unvalidated
extrapolation. All four models remain selectable from the UI for comparison.

### Fixed training contract

| Key | Value |
|---|---|
| Labels | `Fake = 0`, `Real = 1` |
| Max sequence length | 128 tokens |
| Classifier input | `"{title} | {text}"` |
| XAI window | first 120 words; LIME: 12 features, 500 samples, `label=1`; SHAP: Kernel SHAP over word presence, 30 words, 300 samples |
| Generation | FLAN-T5 base for English; LIME/SHAP evidence template for Bangla and on generation failure |

### Turn processing

```text
POST /api/chat/conversations/{id}/messages/
  ├─ normalise/preprocess + detect language  (Bengali-block ratio)
  ├─ route the message                 (article / follow-up / prompt-for-article)
  ├─ select the model                  (language-aware; see table above)
  ├─ classify                          → [P(Fake), P(Real)]
  ├─ explain                           LIME + SHAP evidence, stored
  └─ describe                          FLAN-T5 (English) or evidence template (Bangla)
```

The generative layer receives the prediction as fixed input — original text,
language, label, both probabilities, model name, and LIME/SHAP evidence — and
the label and probabilities in the response always come from
`inference.classify()`. Numerical results and the "not fact-checked" caveat are
appended after generation so they cannot be paraphrased away.

## API Overview

Base URL: `http://127.0.0.1:8000/api` in development; `/api` on the production
origin. All endpoints except registration/login require
`Authorization: Token <key>`.

| Prefix | Endpoints | Purpose |
|---|---|---|
| `/api/health/` | `GET` | service liveness (`{"status": "ok"}`) |
| `/api/auth/` | `POST register/ · login/ · logout/`, `GET/PATCH profile/` | token authentication and user profile |
| `/api/chat/conversations/` | `GET/POST`, `GET/PATCH/DELETE {id}/`, `GET/POST {id}/messages/` | conversations; posting a message runs the full analysis pipeline and returns `{ user_message, assistant_message, conversation, meta }` |
| `/api/detection/` | `POST analyze/`, `GET history/`, `GET results/{id}/`, `GET status/`, `POST language/` | one-shot analysis (`text` or `.txt`/`.md` file; optional `model`, `conversation`, `explain`), per-user history with filters (`?label=&language=&q=`), checkpoint status, and model-free language detection |
| `/api/explainability/{result_id}/` | `GET`, `POST` | stored LIME/SHAP evidence; `POST` recomputes it |
| `/api/analytics/overview/` | `GET` | counts and averages over the requesting user's own results |

An assistant message carries its analysis inline, including
`detection_result` (`predicted_label`, `fake_probability`, `real_probability`,
`confidence`, `model_name`, `detected_language`, `processing_time`) and
`explanation` (`lime` and `shap` as `[word, weight]` pairs, plus
`generated_explanation` and `explanation_source`). Positive weights push toward
Real (class 1); negative weights push toward Fake — the notebook's
`exp.as_list(label=1)` convention.

## Deployment

FakeLENS.ai is deployed using a **separate frontend, backend, and database setup**.

| Component | Hosting provider | Deployment details | URL |
|---|---|---|---|
| Frontend | Vercel | React, Vite, and Tailwind CSS application | [https://fakelens-ai.vercel.app](https://fakelens-ai.vercel.app) |
| Backend | CloudJinix VPS | Dockerized Django REST API, hosted on a VPS | [https://api.fakelens-ai.xyz](https://api.fakelens-ai.xyz) |
| Database | Neon | Managed PostgreSQL database | [Neon](https://neon.tech/) |
| Domain | CloudJinix | Custom domain purchased for the backend API | `fakelens-ai.xyz` |

### Frontend deployment (Vercel)

The frontend is deployed independently on Vercel.

1. Import the repository into Vercel and configure the project to use the `frontend/` directory as the Root Directory.
2. Set the production environment variables:

   ```env
   VITE_API_BASE_URL=https://api.fakelens-ai.xyz/api
   VITE_USE_MOCK=false
   ```

3. Build and deploy the frontend. The deployed website is available at:

   **[https://fakelens-ai.vercel.app](https://fakelens-ai.vercel.app)**

### Backend deployment (CloudJinix VPS + Docker)

The Django REST API is containerized with Docker and hosted on a VPS purchased from **CloudJinix.com**. The custom domain `fakelens-ai.xyz` was also purchased through CloudJinix and is used for the API subdomain.

- **Backend API:** [https://api.fakelens-ai.xyz](https://api.fakelens-ai.xyz)
- **Hosting:** CloudJinix VPS
- **Deployment method:** Dockerized Django application

Configure the backend's production environment with the appropriate values for your VPS and domain. At minimum, the deployment needs:

```env
DJANGO_DEBUG=False
DJANGO_SECRET_KEY=<long-random-secret>
DJANGO_ALLOWED_HOSTS=api.fakelens-ai.xyz
CORS_ALLOWED_ORIGINS=https://fakelens-ai.vercel.app
DATABASE_URL=<neon-postgresql-connection-string>
DB_SSLMODE=require
FAKELENS_PRELOAD_MODELS=False
FAKELENS_PRELOAD_GENERATION=False
```

Keep secrets and database credentials in the VPS environment; do not commit them to the repository. Apply database migrations after configuring the production database:

```bash
python manage.py migrate
python manage.py collectstatic --noinput
python manage.py check --deploy
python manage.py check_models
```

The Docker container should run Django using a production WSGI server such as Gunicorn. Ensure it listens on the port exposed by the VPS or its reverse proxy.

### Database deployment (Neon PostgreSQL)

FakeLENS.ai uses **Neon PostgreSQL** as its production database. The Django backend connects to Neon using the `DATABASE_URL` environment variable.

- Create or select a PostgreSQL project/database in Neon.
- Copy the connection string from the Neon dashboard.
- Set it as `DATABASE_URL` in the backend's production environment.
- Set `DB_SSLMODE=require` for the managed database connection.

Do not put the Neon connection string in frontend environment variables or commit it to Git.

### Production API configuration

The frontend sends API requests to the separately hosted Django backend. Configure these frontend environment variables in Vercel:

```env
VITE_API_BASE_URL=https://api.fakelens-ai.xyz/api
VITE_USE_MOCK=false
```

The backend must allow the deployed frontend origin through `CORS_ALLOWED_ORIGINS` and include `api.fakelens-ai.xyz` in `DJANGO_ALLOWED_HOSTS`.

## Testing

```bash
cd backend
python manage.py test
```

45 tests, runnable **without model weights** (inference is patched where a
prediction is needed). Coverage includes language detection, the training
input format (`title | text`), every model-selection rule, auth and token
invalidation, per-user isolation on all endpoints, chat routing, and the
honesty guarantees (missing checkpoint → 503 with no result and no assistant
turn stored; generation failure → template fallback, never a different
verdict). The suite asserts no model's accuracy — it validates application
behaviour, not model quality.

## Troubleshooting

| Symptom | Likely cause and fix |
|---|---|
| Detection returns HTTP 503 naming a model path | Checkpoint missing. Run `python manage.py check_models`, copy the four compact folders into `backend/ai_engine/models/` (see [Model Weights](#model-weights)). |
| Frontend shows "Cannot reach the FakeLENS.ai API" | Backend not running, or `VITE_API_BASE_URL` wrong. Start Django on :8000, verify `curl http://127.0.0.1:8000/api/health/`, and restart `npm run dev` after editing `.env`. |
| Login always fails / unexpected demo behaviour | `VITE_USE_MOCK=true` in the root `.env`. Set it to `false` and restart the frontend for real authentication. |
| Database connection errors at startup | PostgreSQL not running or `DB_*` mismatch. Start PostgreSQL, apply `backend/scripts/create_postgres_db.sql`, and confirm credentials in the root `.env` (or set `DATABASE_URL`). |
| `DJANGO_SECRET_KEY must be set…` error | `DJANGO_DEBUG=False` without a secret. Generate one (see [Quick Start](#1-create-the-shared-environment-file)) and set it in `.env`. |
| Analyses time out or are very slow | CPU-bound LIME/SHAP. Lower `FAKELENS_LIME_SAMPLES` / `FAKELENS_SHAP_SAMPLES`, use `explain: false` and recompute evidence later, or move to a GPU. |
| CORS errors in the browser console | The frontend origin is not in `CORS_ALLOWED_ORIGINS`. Add e.g. `http://localhost:5173` in the root `.env` and restart Django. |
| Port already in use | Another process holds 5173 or 8000. Stop it, or run Django with `python manage.py runserver 8001` and update `VITE_API_BASE_URL` accordingly. |

## Security Notes

- DRF `TokenAuthentication`; logout deletes the token server-side. Token keys
  are kept in browser `localStorage` (`fakelens.token`) and never sent to any
  third party.
- `IsAuthenticated` is the global default permission, and every queryset is
  filtered by `request.user` — cross-user IDs return `404` and cannot be
  enumerated.
- Passwords are hashed with Django's `create_user` and validated (length,
  common, numeric, similarity); login errors do not reveal whether a username
  exists.
- Rate throttling: `20/min` on inference endpoints, `240/hour` per user
  (configurable via `FAKELENS_THROTTLE_*`).
- Uploads are validated (extension, size, UTF-8 decoding) before any model
  sees the bytes; text is capped at 20,000 characters by default.
- Secrets live only in the git-ignored root `.env` and are never exposed to
  the frontend (only `VITE_*` variables reach the browser).
- With `DJANGO_DEBUG=False`: HSTS, SSL redirect, secure cookies,
  `nosniff`, and `X-Frame-Options: DENY` are enabled.

## Scope and Honesty Guarantees

FakeLENS.ai classifies *text*: it compares an article's wording against
patterns learned from a labelled Bangla/English dataset and explains which
words moved that decision. It does **not** verify claims against the world —
there is no retrieval step and no external fact-check source. Consequently:

- a prediction is always presented as a **model classification**, never as
  confirmation;
- "Likely Real" carries an explicit note that the article has **not** been
  independently fact-checked;
- `confidence` is the winning softmax probability — the model's certainty, not
  its accuracy and not a probability that the article is true;
- LIME and SHAP explain **model behaviour**, not truth, and render an
  "unavailable" state rather than invented weights;
- the generative layer receives the prediction as fixed input and cannot
  change it; if it fails, the response degrades to an evidence template, not
  to a different verdict;
- a missing checkpoint produces an error naming the path, never a fallback
  prediction from an untrained model;
- analytics counts describe what the classifiers predicted on text you
  submitted — they are not a measure of model accuracy or of how much
  misinformation exists.

Known limits: English follow-ups are generated by the local FLAN-T5 model
(with a deterministic-summary fallback); Bengali follow-ups and Bangla
explanations use the evidence template because FLAN-T5 has no Bengali script.
Classification is fast, but full LIME + SHAP evidence is CPU-expensive
(30–90 s at notebook settings).
<<<<<<< HEAD
=======

>>>>>>> 2fe406cf7e32c4b50caa70aca4bbcc02c97cbf17
