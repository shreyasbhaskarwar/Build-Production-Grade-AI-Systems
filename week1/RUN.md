# Week 1 — How to run the lab

**What you will run:** package a versioned model artifact, start a FastAPI service that loads it, call `/classify` and `/ask`, then (optional) run the same thing in Docker.

Offline by default — no API keys required. Python 3.11+ recommended.

---

**PowerShell tip:** JSON bodies use single quotes around the payload (`-d '{...}'`) so PowerShell does not strip the double quotes. Always call `curl.exe`, not the `curl` alias.


## 0. One-time setup

From the repo root:

```powershell
cd "new material\labs\week1"
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

On macOS/Linux:

```bash
cd "new material/labs/week1"
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

---

## 1. See the anti-pattern 

```powershell
python before\ask.py
python before\ask.py "What is parental leave at Acme?"
```

Expect: a script with a hard-coded fake key, no API, no versioned model.

---

## 2. Train and serialize the artifact (required before the API)

```powershell
python -m app.packaging.train_and_serialize
```

**Expect:**

- `artifacts\model_v1.json` — the model payload
- `artifacts\model_v1.meta.json` — sha256 digest + metadata

The API will refuse to start usefully without these files (or will fail health checks for a missing version).

---

## 3. Start the FastAPI service

```powershell
uvicorn app.main:app --reload --port 8000
```

Leave this terminal open. Open a second terminal, activate the same venv, and stay in `week1`.

---

## 4. Call the endpoints

```powershell
# Liveness + loaded model version
curl.exe http://127.0.0.1:8000/health

# Traditional ML path: intent classifier from the artifact
curl.exe -X POST http://127.0.0.1:8000/classify `
  -H "Content-Type: application/json" `
  -d '{"text":"Please approve my PTO request"}'

# LLM path: mock assistant
curl.exe -X POST http://127.0.0.1:8000/ask `
  -H "Content-Type: application/json" `
  -d '{"question":"What is Acme Manufacturing?"}'
```

**Expect from `/health`:** `model_version` of `model_v1` (or whatever `MODEL_VERSION` is in `.env`).

**Expect from `/classify`:** an intent label such as `hr` for PTO text.

---

## 5. Same service in Docker

Build **after** step 2 so `artifacts/` exists (the Dockerfile `COPY`s them in):

```powershell
docker build -t acme-week1 .
docker run --rm -p 8000:8000 acme-week1
```

Then repeat the curl commands from step 4 against `http://127.0.0.1:8000`.

---

## Troubleshooting

| Symptom | Fix |
|---------|-----|
| `ModuleNotFoundError` | Activate `.venv` and re-run `pip install -r requirements.txt` |
| Missing artifact / wrong version | Re-run `python -m app.packaging.train_and_serialize`; check `MODEL_VERSION` in `.env` |
| Port 8000 in use | `uvicorn ... --port 8001` or stop the other process |
| Docker image has no model | Rebuild after artifacts exist; do not build an empty `artifacts/` folder |

---

## What “done” looks like

1. `before/ask.py` demonstrated the prototype failure mode  
2. `artifacts/model_v1.*` on disk with a digest  
3. `/health` reports the pinned version  
4. `/classify` and `/ask` return JSON  
5. Container serves the same pinned version  
