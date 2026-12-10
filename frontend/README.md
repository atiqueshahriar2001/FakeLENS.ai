# FakeLENS.ai — Frontend (Phase 1)

**See Beyond the Headlines.**

React 18 + Tailwind CSS frontend for FakeLENS.ai, a multilingual (Bangla + English)
Generative-AI fake-news detection and analysis chatbot.

This is **Phase 1**: the complete, working UI. It runs on its own in **demo mode**,
where nothing is classified and no prediction is produced — every analysis card is
explicitly labelled as a layout placeholder. Phase 2 adds the Django backend and
Phase 4 wires in the trained transformers.

---

## 1. Requirements

| Tool | Version |
|---|---|
| Node.js | 18 LTS or newer |
| npm | 9 or newer |

Check with `node -v && npm -v`.

## 2. Install and run

```bash
cd frontend
npm install
npm run dev
```

Open **http://localhost:5173**.

In demo mode any username and password sign you in — no account is created and no
request leaves the browser.

Other commands:

```bash
npm run build     # production bundle into dist/
npm run preview   # serve the production bundle locally
```

## 3. Environment variables

| Variable | Default | Meaning |
|---|---|---|
| `VITE_API_BASE_URL` | `http://127.0.0.1:8000/api` | Django REST API root |
| `VITE_USE_MOCK` | `false` | `true` = standalone demo mode (no model, no predictions). `false` = all calls go to Django |

Restart `npm run dev` after editing `.env` — Vite only reads it at startup.

## 4. Deploy to Vercel

Import the repository in Vercel and set **Root Directory** to `frontend`.
Vercel uses the included `vercel.json` to build with `npm run build`, publish
`dist/`, and send client-side routes back to the React app.

In the Vercel project's **Settings → Environment Variables**, configure:

- `VITE_API_BASE_URL` to the publicly reachable Django API root, including `/api`
  (for example, `https://api.example.com/api`). The local `127.0.0.1` default
  cannot be used by deployed visitors.
- `VITE_USE_MOCK` as `true` for the standalone demo, or `false` to use the API.

Redeploy after changing these values; Vite embeds them into the frontend build.

For a DigitalOcean App Platform spec, see [DEPLOY_DIGITALOCEAN.md](./DEPLOY_DIGITALOCEAN.md)
and `do-app.yaml`.

## 5. Folder structure

```
frontend/
├── index.html
├── package.json
├── vite.config.js            # dev server + /api proxy to Django on :8000
├── tailwind.config.js        # brand palette, fonts, animations
├── postcss.config.js
├── .env.example
├── public/
│   └── favicon.svg
└── src/
    ├── main.jsx              # providers: Router -> Theme -> Toast -> Auth
    ├── App.jsx               # routes + public/protected guards
    ├── index.css             # Tailwind layers + FakeLENS component classes
    ├── layouts/
    │   └── MainLayout.jsx    # sidebar + workspace shell, owns chat state
    ├── pages/
    │   ├── ChatPage.jsx          # welcome screen, messages, composer
    │   ├── LoginPage.jsx         # also exports AuthShell + Field
    │   ├── RegisterPage.jsx
    │   ├── DashboardPage.jsx     # analytics (Recharts)
    │   ├── HistoryPage.jsx       # saved analyses + detail drawer
    │   └── SettingsPage.jsx
    ├── components/
    │   ├── Logo.jsx              # SVG mark + Wordmark
    │   ├── Sidebar.jsx           # search, groups, rename, delete, collapse
    │   ├── ChatHeader.jsx
    │   ├── ChatInput.jsx         # multiline, Enter/Shift+Enter, file attach, model picker
    │   ├── MessageBubble.jsx     # user turn
    │   ├── AIResponse.jsx        # assistant turn + result + evidence
    │   ├── DetectionResultCard.jsx
    │   ├── ConfidenceChart.jsx   # chart + ProbabilityBar
    │   ├── ExplanationShell.jsx  # shared collapsible + weight rows
    │   ├── LimeExplanation.jsx   # bars + in-text highlighting
    │   ├── ShapExplanation.jsx   # contribution chart + table
    │   ├── WelcomeScreen.jsx     # headline + 4 suggested prompts
    │   ├── TypingIndicator.jsx
    │   ├── ThemeToggle.jsx
    │   ├── ConfirmDialog.jsx
    │   └── Skeleton.jsx
    ├── context/
    │   ├── AuthContext.jsx   # session restore, login/register/logout
    │   ├── ThemeContext.jsx  # dark/light, persisted
    │   └── ToastContext.jsx  # notifications
    ├── services/
    │   ├── api.js            # axios instance, token header, error normaliser
    │   ├── authService.js
    │   ├── chatService.js
    │   ├── detectionService.js  # analyze/history/explain/analytics + MODEL_REGISTRY
    │   └── mockBackend.js       # demo adapter (never fabricates a prediction)
    ├── hooks/
    │   └── useChat.js        # conversations, messages, send/stop/regenerate
    └── utils/
        └── format.js         # percentages, timestamps, grouping, model labels
```

## 6. What works right now

- ChatGPT-style layout: collapsible sidebar + chat workspace, responsive to mobile
- Conversations: create, open, **rename**, delete (with confirmation), search, recency groups
- Composer: autosizing multiline input, Bangla + English, Enter to send, Shift+Enter
  for a newline, `.txt`/`.md` attachment that loads into the message, 20 000-character
  validation, live counter, stop button, per-chat classifier selection
- Welcome screen with the four suggested prompt cards (they fill the composer so you
  can paste the article underneath)
- Result card and XAI panels fully built and bound to the API response shape
- Dashboard, detection history with a detail drawer, settings
- Dark/light theme persisted to the browser, keyboard-accessible controls,
  loading skeletons, toasts, empty states, API error handling

## 7. API contract this frontend expects (Phase 2–3)

```
POST   /api/auth/register/              -> { token, user }
POST   /api/auth/login/                 -> { token, user }
POST   /api/auth/logout/
GET    /api/auth/profile/               -> user
GET    /api/chat/conversations/         -> [ { id, title, created_at, updated_at, message_count } ]
POST   /api/chat/conversations/         <- { title }
GET    /api/chat/conversations/:id/
PATCH  /api/chat/conversations/:id/     <- { title }
DELETE /api/chat/conversations/:id/
GET    /api/chat/conversations/:id/messages/
POST   /api/chat/conversations/:id/messages/   <- { content }
                                        -> { user_message, assistant_message }
POST   /api/detection/analyze/          <- { text, model?, conversation? }
GET    /api/detection/history/
GET    /api/detection/results/:id/
GET    /api/explainability/:result_id/
GET    /api/analytics/overview/
```

Authentication uses DRF `TokenAuthentication`: the token is stored in
`localStorage` under `fakelens.token` and sent as `Authorization: Token <key>`.

An assistant message carries its analysis inline:

```json
{
  "id": 12, "role": "assistant", "content": "…generated explanation…",
  "created_at": "2026-12-02T10:00:00Z",
  "detection_result": {
    "id": 7, "original_text": "…", "predicted_label": "Fake",
    "fake_probability": 0.93, "real_probability": 0.07, "confidence": 0.93,
    "model_name": "banglabert", "detected_language": "Bangla",
    "processing_time": 0.42, "created_at": "2026-12-02T10:00:00Z",
    "explanation": {
      "lime": [["word", -0.21], ["…", 0.08]],
      "shap": [["token", -0.14]],
      "generated_explanation": "…",
      "explanation_source": "FLAN-T5"
    }
  }
}
```

`lime` and `shap` are `[word, weight]` pairs where **positive pushes toward Real**
(class 1) and negative toward Fake — the same sign convention as
`exp.as_list(label=1)` in the notebook.

## 8. Configuration taken from the research notebook

These values are read straight from `A_Generative_AI_Assisted_Fake_News_Detection.ipynb`
and are mirrored in `src/services/detectionService.js` and the settings page:

| Key | Value |
|---|---|
| Labels | `Fake = 0`, `Real = 1` |
| Max sequence length | 128 tokens |
| Input format | `"{title} | {text}"` |
| `mbert` | `google-bert/bert-base-multilingual-cased`, Bangla + English |
| `xlmr_base` | `FacebookAI/xlm-roberta-base`, Bangla + English |
| `distilbert` | `distilbert/distilbert-base-multilingual-cased`, Bangla + English |
| `banglabert` | `csebuetnlp/banglabert`, **Bangla only** |
| LIME | `LimeTextExplainer`, 12 features, 500 samples, label 1 |
| SHAP | Kernel SHAP over word presence/absence, 30 words, 300 samples |
| Generation | FLAN-T5 base for English; LIME/SHAP template for Bangla |

## 9. Required before Phase 4 (not available in this repo)

The trained weights are **not** included — the notebook writes them to Google Drive:

```
<Drive>/fake_news_colab/fake_news/models_compact/{mbert,xlmr_base,distilbert,banglabert}/
```

Each folder is a compact checkpoint (`config.json`, tokenizer files, `delta-*.safetensors`,
`compact.json`; trained layers only, files of at most 40 MB). Copy those four folders to `backend/ai_engine/models/` before
running the detection API. Without them the backend must report the missing
checkpoint — the UI will not invent a prediction.

## 10. Honesty rules baked into the UI

- Demo mode never shows a verdict: the card reads "No model prediction" with neutral
  0.5 / 0.5 placeholders and an explicit notice.
- A real result is always labelled a *classifier prediction*, never a verified fact.
- "Likely Real" is accompanied by a note that the article has not been independently
  fact-checked.
- LIME/SHAP panels say they explain model behaviour, not truth, and render an
  "unavailable" state rather than inventing weights.
- The composer carries the required disclaimer at all times.
