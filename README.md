# Contract Risk Studio

**Contract Risk Studio** is an open-source prototype for the Clio **“Legal Doc Simplifier + Risk Flagger”** idea from the internship design brief. It is a **FastAPI** backend plus a **React** split-pane UI that gives lawyers a **first-pass** on pasted contract text: clause segmentation, plain-English summaries, a document heat map, rules-based risk tiers, and market-style negotiation language for flagged clauses.

> **Disclaimer:** Demo only — not legal advice. Outputs require review by a licensed attorney.

## Features

| Feature | Description |
|--------|-------------|
| **Clause extractor** | Splits text on numbered headings and section breaks |
| **Plain English** | Rules-first summaries by clause type (liability, IP, indemnity, etc.) |
| **Risk flagger** | Low / medium / high with transparent signal list |
| **Heat map** | Color strip + sidebar ranked by risk score |
| **Negotiation hints** | Suggested alternative language for high/medium clauses |
| **Demo contracts** | Balanced vs. aggressive MSA samples (no API key) |

## Quick start

### Backend (port 8003)

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8003
```

### Frontend (port 5176)

```bash
cd frontend
npm install
npm run dev
```

Open **http://localhost:5176**, load a demo contract, and click **Analyze contract**.

## API

- `GET /api/health` — liveness
- `GET /api/demos` — sample agreements
- `POST /api/analyze` — `{ "title": "...", "text": "..." }`

## Design notes (portfolio angle)

- **Risk taxonomy** drives scoring (unlimited liability, auto-renewal, broad IP assignment) instead of opaque model intuition.
- **Conservative framing** — tool is explicitly a first-pass assistant; disclaimer on every response.
- **Actionable output** — high-risk clauses include negotiation snippets, not just flags.

## Stack

FastAPI · Pydantic · React · TypeScript · Vite

## License

MIT
