# SupportIQ — AI-Powered Customer Support Ticket System

End-to-end pipeline:

```
Customer submits complaint
        ↓
FastAPI receives request              (Phase 1)
        ↓
Pydantic validates data                (Phase 1)
        ↓
Sentiment Model analyzes message       (Phase 3)
        ↓
Classification Model detects category  (Phase 4)
        ↓
Business Rules calculate priority      (Phase 5)
        ↓
Correct Department auto-assigned       (Phase 6)
        ↓
Unique Ticket ID generated             (Phase 2)
        ↓
AI generates acknowledgement response  (Phase 7)
        ↓
Complete ticket stored in PostgreSQL   (Phase 2)
        ↓
Customer receives Ticket ID
        ↓
Support Team sees ticket on Dashboard  (Phase 8)
```

## Project structure

```
supportiq/
├── app/
│   ├── main.py                # Phase 1 - FastAPI app, wires the full pipeline
│   ├── database.py            # Phase 2 - SQLAlchemy engine/session
│   ├── models.py              # Phase 2 - Ticket table
│   ├── schemas.py              # Phase 1 - Pydantic request/response models
│   ├── sentiment.py            # Phase 3 - DistilBERT sentiment analysis
│   ├── classification.py       # Phase 4 - BART zero-shot classification
│   ├── priority.py             # Phase 5 - priority business rules
│   ├── department.py           # Phase 6 - department auto-assignment
│   ├── response_generator.py   # Phase 7 - AI acknowledgement response
│   └── crud.py                 # DB helper functions
├── static/
│   └── index.html               # Phase 8 - Admin dashboard
├── requirements.txt
├── Dockerfile                    # Phase 9
├── docker-compose.yml            # Phase 9
├── .env.example
└── README.md
```

## 1. Local setup (without Docker)

### Step 1 — Install PostgreSQL and create a database
```bash
# inside psql
CREATE DATABASE supportiq;
```

### Step 2 — Create a virtual environment & install dependencies
```bash
cd supportiq
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### Step 3 — Configure environment variables
```bash
cp .env.example .env
# edit .env and set DATABASE_URL to match your Postgres credentials
```

### Step 4 — Run the API
```bash
uvicorn app.main:app --reload
```

- API docs (Swagger): http://localhost:8000/docs
- Admin dashboard: http://localhost:8000/dashboard

> Note: the first request will be slow because the sentiment and
> zero-shot classification models (DistilBERT + BART-large-MNLI, ~1.7GB)
> download from Hugging Face the first time they're used.

## 2. Run with Docker (Phase 9)

This spins up both the API and PostgreSQL together — no local Python or
Postgres install needed.

```bash
docker compose up --build
```

- API: http://localhost:8000
- Dashboard: http://localhost:8000/dashboard

## 3. Try it out

```bash
curl -X POST http://localhost:8000/tickets \
  -H "Content-Type: application/json" \
  -d '{
        "customer_name": "Rahul Sharma",
        "customer_email": "rahul@example.com",
        "message": "My payment got deducted twice but the order is not showing. This needs to be fixed immediately!"
      }'
```

Response includes the generated ticket ID, sentiment, category, priority,
assigned department, and an AI-written acknowledgement message.

List/filter tickets:
```bash
curl "http://localhost:8000/tickets?priority=URGENT"
```

Update status (used by the dashboard):
```bash
curl -X PATCH "http://localhost:8000/tickets/TCK-XXXXXXXX/status?status=RESOLVED"
```

## 4. Phase 7 — optional smarter AI responses

By default, acknowledgement messages are generated with a template
(works fully offline, no API key needed). If you want more natural,
LLM-written responses, set `OPENAI_API_KEY` in `.env` and add `openai`
to `requirements.txt` (`pip install openai`). The code in
`response_generator.py` automatically switches to OpenAI when the key
is present, and falls back to the template if the call fails.

## 5. Phase 10 — Cloud deployment options

Any of these work well for this stack (FastAPI + Postgres + Docker):

- **Render.com** — easiest: connect your GitHub repo, choose "Web
  Service" with the included Dockerfile, and add a managed Postgres
  instance from Render's dashboard. Set `DATABASE_URL` as an env var.
- **Railway.app** — similar one-click flow: deploy from repo, attach a
  Postgres plugin, Railway sets `DATABASE_URL` automatically.
- **AWS (ECS/Fargate + RDS)** — push the Docker image to ECR, run it on
  Fargate, use RDS PostgreSQL as the database. More setup, more control.
- **Fly.io** — `fly launch` detects the Dockerfile, `fly postgres
  create` for the database, then `fly deploy`.

General steps for any provider:
1. Push this project to a GitHub repo.
2. Create a managed PostgreSQL database on the provider and copy its
   connection string.
3. Set `DATABASE_URL` (and `OPENAI_API_KEY` if used) as environment
   variables on the provider.
4. Deploy using the included `Dockerfile`.
5. Point the platform's health check at `GET /`.

## Notes / things to customize

- `classification.py` — edit the `CATEGORIES` list to match your
  actual support categories.
- `department.py` — edit `CATEGORY_TO_DEPARTMENT` to match your real
  team names.
- `priority.py` — tune `URGENT_KEYWORDS` and the thresholds to match
  your business rules.
- Models run on CPU by default. For faster inference on GPU, install a
  CUDA-enabled `torch` build.
