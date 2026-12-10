# FakeLENS.ai — Project Structure

This document describes the files currently present in the repository. The
frontend is a React single-page app; the backend is a Django REST API. Generated
frontend output, and the model checkpoint files are
also present in this working copy.

```text
FakeLENS/
├── README.md                         project overview and setup
├── STRUCTURE.md                      this project map
├── docker-compose.yml                local PostgreSQL service
│
├── frontend/                         React 18, Vite, Tailwind CSS
│   ├── index.html                     Vite entry HTML
│   ├── package.json                   scripts and dependencies
│   ├── package-lock.json              locked npm dependency tree
│   ├── vite.config.js                 Vite configuration
│   ├── tailwind.config.js             Tailwind theme and extensions
│   ├── postcss.config.js              PostCSS configuration
│   ├── README.md                      frontend setup and API contract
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
    ├── README.md                      backend setup, API, and deployment notes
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
    └── ai_engine/                     model loading, inference, and generation
        ├── registry.py                 model names, labels, and configuration
        ├── loader.py                   checkpoint loading and availability
        ├── compact_ckpt.py             compact checkpoint save/load (trained layers + pretrained base)
        ├── inference.py                classification
        ├── generation.py               generated explanation text
        ├── exceptions.py               model and explanation errors
        ├── apps.py
        ├── models.py                   model-related Django module
        ├── tests.py
        ├── management/commands/
        │   └── check_models.py         checkpoint availability command
        └── models/                     checkpoint folders currently present
            ├── mbert/
            ├── xlmr_base/
            ├── distilbert/
            └── banglabert/
```

## Main API routes

| Prefix | Purpose |
|---|---|
| `/api/health/` | Service liveness |
| `/api/auth/` | Register, login, logout, and profile |
| `/api/chat/` | Conversations and chat messages |
| `/api/detection/` | Analyze text, results, history, status, and language |
| `/api/explainability/` | Retrieve or recompute evidence for a result |
| `/api/analytics/overview/` | Current user's analysis summary |

## Analysis flow

```text
ChatPage / ChatInput
  → frontend chatService
  → POST /api/chat/conversations/{id}/messages/
  → chatbot.orchestration
  → detection.language + detection.selection + detection.preprocessing
  → ai_engine.inference
  → explainability.services (LIME and SHAP)
  → ai_engine.generation
  → assistant message with detection result and explanation
  → AIResponse and explanation components
```

The four checkpoint directories are present under `backend/ai_engine/models/`.
`frontend/dist/` is a local generated artifact, not a source module.
The database is PostgreSQL (see `docker-compose.yml` and `backend/.env.example`).
