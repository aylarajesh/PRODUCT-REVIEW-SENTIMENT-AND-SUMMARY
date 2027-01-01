---
title: Product Review Sentiment And Summary
emoji: 📝
colorFrom: blue
colorTo: indigo
sdk: gradio
python_version: "3.11"
app_file: app.py
pinned: false
---

# Product Review Sentiment & Summary

**Product Review Sentiment & Summary** (`productreviewsentimentandsummary`) reads unstructured e-commerce customer reviews and produces structured insights—**sentiment**, **sentiment score**, **key points**, and a **one-sentence objective summary**—strictly grounded in the provided review text without adding external interpretations.

An extended pipeline also detects **severity**, **spam**, **topics**, and **guardrail flags** (`safety_risk`, `legal_or_social_threat`, `prompt_injection`, `personal_data`, `abusive_language`), with optional **routing and reply generation**.

## How it works

```mermaid
flowchart LR
    A["Review"] --> B["Preprocess"] --> C["Analyse (parallel)"] --> D["Structured JSON"]
    C -. "extended" .-> E["Route & reply"]
```

| Step | What happens | File |
|---|---|---|
| Clean | trims leading/trailing whitespace and blank lines | `pipeline.py` |
| Core analysis | classifies sentiment, computes `0.0`–`1.0` score, extracts key points, and summarizes in one sentence | `chains.py` |
| Extended analysis | detects severity, spam, topics, and safety/abuse/injection guardrails | `chains.py`, `guard.py` |
| Route & reply *(optional)* | picks the right reply chain (`critical`, `negative`, `neutral`, `positive`, spam, or held for human) | `routing.py`, `replies.py` |
| Serve & test | exposes a FastAPI REST API, Gradio web UI, Modal deployment, CLI runner, and evaluation script | `api.py`, `ui.py`, `modal_app.py`, `app.py`, `scripts/evaluate.py` |

It uses **Gemini** (`google_genai:gemini-3.5-flash-lite`) with an automatic **fallback model** (`google_genai:gemini-2.5-flash`), and supports **Langfuse** for optional prompt management and tracing (with local backups in `prompts.py` when Langfuse keys are not set).

## Output schema & baseline tests

### Core output (`workflow`)

Input:

```text
The phone looks good but battery drains quickly
```

Output:

```json
{
  "sentiment": "mixed",
  "sentiment_score": 0.5,
  "key_points": [
    "looks good",
    "battery drains quickly"
  ],
  "summary": "The phone looks good, but the battery drains quickly."
}
```

### Included test cases (`app.py` / `Project Intern.ipynb`)

| Expected | Input review | Predicted sentiment | Score |
|---|---|---|---|
| **Positive** | *Superb phone! Battery easily lasts a full day and the camera is excellent. Very happy with my purchase.* | `positive` | `0.95` |
| **Negative** | *Terrible customer service and the screen arrived cracked. Do not buy.* | `negative` | `0.0` |
| **Mixed** | *The design is wonderful, but the performance is incredibly sluggish.* | `mixed` | `0.5` |

## Folders

```text
productreviewsentimentandsummary/
├── src/productreviewsentimentandsummary/   the application
│   ├── __init__.py
│   ├── config.py                           API key & model settings
│   ├── llm.py                              Gemini main model, fallback & rate-limiter toggle
│   ├── prompts.py                          prompts (Langfuse + local backups)
│   ├── chains.py                           sentiment, score, key points, summary, severity, spam & topics
│   ├── guard.py                            safety, legal/social threat, injection, PII & abuse checks
│   ├── replies.py                          reply chains (critical, negative, neutral, positive)
│   ├── routing.py                          RunnableBranch reply routing rules
│   ├── pipeline.py                         core 4-chain workflow & extended pipeline
│   ├── api.py                              FastAPI REST API
│   ├── ui.py                               Gradio web interface
│   └── modal_app.py                        Modal cloud deployment (API + UI)
├── scripts/
│   └── evaluate.py                         scores the pipeline on the golden dataset
├── data/
│   └── reviews_eval.jsonl                  136 labeled reviews (English, Hinglish, sarcasm, safety, spam)
├── app.py                                  CLI runner for the example input & 3 test cases
├── Project Intern.ipynb                    original Google Colab workflow
├── ARCHITECTURE.md                         architecture diagrams, rules & troubleshooting
├── .env.example                            settings template to copy into .env
├── .gitignore                              excludes .env, caches & virtual environments
├── requirements.txt                        Python dependencies
└── README.md                               this file
```

## Get started

**1. Install** (needs Python 3.11 or later; works with `pip` or [uv](https://docs.astral.sh/uv/))

```bash
pip install -r requirements.txt
```

**2. Add your keys** by copying `.env.example` to `.env`. Only `GEMINI_API_KEY` is required (you can reuse the same key stored as `gemini1` in Colab Secrets).

```env
GEMINI_API_KEY=your_gemini_api_key_here
LANGFUSE_PUBLIC_KEY=
LANGFUSE_SECRET_KEY=
LANGFUSE_BASE_URL=
```

**3. Try it**

Run the problem statement example and baseline test cases in your terminal:

```bash
python app.py
```

Or launch the Gradio web page:

```bash
# macOS / Linux / Git Bash
PYTHONPATH=src python -m productreviewsentimentandsummary.ui

# Windows PowerShell
$env:PYTHONPATH="src"; python -m productreviewsentimentandsummary.ui
```

Open http://127.0.0.1:7860, type a review, and click **Submit**.

**4. Test it**

```bash
python scripts/evaluate.py
```

This checks reviews from `data/reviews_eval.jsonl` against their expected labels and prints accuracy for **sentiment**, **severity**, and **spam**.

**5. Improve it**

- **Local mode (no Langfuse):** Edit the prompt text in `src/productreviewsentimentandsummary/chains.py` (or `prompts.py`), then re-run `python scripts/evaluate.py`.
- **Langfuse mode:** Edit a prompt in Langfuse, assign the `production` label to the new version, restart the app, and test again.

## Other things you can do

| Task | How |
|---|---|
| Run the REST API (macOS / Linux) | `PYTHONPATH=src uvicorn productreviewsentimentandsummary.api:api --reload`, then open http://localhost:8000/docs |
| Run the REST API (Windows PowerShell) | `$env:PYTHONPATH="src"; uvicorn productreviewsentimentandsummary.api:api --reload`, then open http://localhost:8000/docs |
| Test a single review via API | `POST /review` (core 4 fields) or `POST /review/full` (extended analysis) |
| Batch-test reviews via API | `POST /reviews` (runs with `max_concurrency=2` and sorts critical/high first) |
| Check API health | `GET /health` |
| Run once on Modal | `modal run src/productreviewsentimentandsummary/modal_app.py` |
| Deploy API & UI to Modal | `modal deploy src/productreviewsentimentandsummary/modal_app.py` (create secret `app-keys` first) |
| Stop Modal deployment | `modal app stop productreviewsentimentandsummary` |
| Learn step by step | Open `Project Intern.ipynb` in Google Colab or VS Code |
| Understand the design & rules | See [ARCHITECTURE.md](ARCHITECTURE.md) |

## Remember

- **Gemini rate limits:** The free tier allows 15 calls per minute. For batch evaluation, uncomment the two `# [rate limit]` lines in `src/productreviewsentimentandsummary/llm.py` (`InMemoryRateLimiter` at 14 req/min).
- **Public Gradio link:** `src/productreviewsentimentandsummary/ui.py` calls `launch(share=True)`, which generates a public URL. Anyone with that link can use your Gemini quota.
- **Colab vs. VS Code vs. Modal secrets:** `google.colab.userdata` only exists inside Colab. Put the same `gemini1` key into `.env` as `GEMINI_API_KEY` locally, and into Modal via `modal secret create app-keys GEMINI_API_KEY=...` for cloud runs.
- **Langfuse prompt uploads:** If you enable Langfuse, call `upload_prompts()` only once—every run creates a new prompt version.
- **Keep secrets out of Git:** Never commit `.env` (it is already listed in `.gitignore`).
- **Keep `modal_app.py` named `modal_app.py`:** Do not rename it to `modal.py`, or it will shadow the installed `modal` package during import.
