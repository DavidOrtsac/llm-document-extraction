# LLM OCR Prototype

A full-stack prototype for document extraction using GPT-5.2 Structured Outputs.

- Frontend: Next.js 16 + React 19 + TypeScript + Tailwind CSS 4
- Backend: FastAPI + Pydantic v2 + OpenAI Responses API + SQLite history
- OCR approach: one LLM extraction call per page, no Tesseract/OpenCV pipeline

## Project Layout

- `frontend/` Next.js app (`/`, `/results/[jobId]`, `/docs`, `/history`, `/ledgers`, `/receipts`)
- `backend/` FastAPI app (`/api/v1/extract`, `/api/v1/jobs/{job_id}`, `/api/v1/schemas`, `/api/v1/history`, `/api/v1/receipts`, `/api/v1/ledgers`, `/api/v1/health`)

## Fastest Start

After setting `OPENAI_API_KEY` in `backend/.env`, run:

```bash
./run.sh
```

This launches backend (`:8000`) and frontend (`:3000`) together.

## 1) Backend Setup

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Set your key in `backend/.env`:

```env
OPENAI_API_KEY=...
FRONTEND_ORIGIN=http://localhost:3000
```

Run backend:

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## 2) Frontend Setup

```bash
cd frontend
npm install
cp .env.local.example .env.local
```

Run frontend:

```bash
npm run dev
```

Open `http://localhost:3000`.

## API Notes

### `POST /api/v1/extract`

`multipart/form-data`

- `file` (required)
- `schema` (`auto|invoice|receipt|form|general`, default `auto`)
- `language` (default `en`)

Model is fixed to `gpt-5.2` for all requests.

Single-page returns completed result immediately.
Multi-page PDF returns processing state and should be polled via `GET /api/v1/jobs/{job_id}`.

## Receipt-First Features

- Receipt Mode on the upload page simplifies extraction to receipt schema only.
- Completed receipt extractions are auto-saved to the Receipt Vault.
- Receipt Vault endpoints:
  - `GET /api/v1/receipts`
  - `GET /api/v1/receipts/{receipt_id}`
  - `POST /api/v1/receipts/{job_id}/save` (manual re-save, idempotent)

## Prototype Constraints

- Max file size: 20MB
- Supported formats: JPEG, PNG, WebP, TIFF, PDF
- Max PDF pages: 10
- Retry once on extraction failures
- Refusals are surfaced as errors
