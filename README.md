# Enterprise AI API Gateway (Apigee X)

Client -> Apigee X (auth, spike arrest, quota, transforms) -> FastAPI on Cloud Run -> Gemini / third-party LLM / custom service

## Part A: run the backend locally (no cloud account)
Needs Docker Desktop (running) and Python 3.10+. In the project folder:

    docker compose up --build -d
    python scripts/test_client.py local

Docs UI: http://localhost:8080/docs . `gemini` returns 503 until you copy `.env.example` to `.env`,
add GEMINI_API_KEY and run `docker compose up -d` again.

Without Docker: `cd backend`, `pip install -r requirements.txt`, `uvicorn app.main:app --port 8080`
(this way `.env` is not read; set variables in the terminal).

## Part B: deploy to Google Cloud
Needs gcloud CLI, a project, and an Apigee X organisation with external access
(an evaluation org works for a limited time; provisioning takes a while; check billing terms first).

Windows PowerShell (on Mac/Linux use `export NAME=value`):

    gcloud auth login
    gcloud config set project YOUR_PROJECT_ID
    gcloud services enable run.googleapis.com cloudbuild.googleapis.com apigee.googleapis.com

    $env:BACKEND_KEY = python -c "import secrets;print(secrets.token_hex(32))"
    $env:JWT_SECRET  = python -c "import secrets;print(secrets.token_hex(32))"

    gcloud run deploy ai-backend --source backend --region asia-south1 --allow-unauthenticated --set-env-vars "BACKEND_KEY=$env:BACKEND_KEY,GEMINI_API_KEY=YOUR_KEY"

    $env:APIGEE_ORG = "YOUR_PROJECT_ID"
    $env:APIGEE_ENV = "eval"
    $env:BACKEND_URL = "https://THE_URL_PRINTED_BY_CLOUD_RUN"
    python scripts/deploy.py
    python scripts/test_client.py https://YOUR_APIGEE_HOSTNAME

Find the hostname under Apigee > Management > Environments > Environment groups.
Wait an hour or call slowly if you use up the 20 requests/hour quota.
Cloud Run is public here, protected by the shared key. For production use IAM auth and Secret Manager.

## Postman
Import `postman/ai-gateway.postman_collection.json`. Set host, client_id, client_secret
(from `.secrets.json`) and jwt (`python scripts/make_jwt.py`, valid 15 minutes).

## Monitoring
Apigee > Analytics: traffic, errors, latency. Use the Debug tab to trace each policy.
Cloud Run logs: JSON lines with request_id, provider, latency_ms.

## CI/CD
Tests and Docker build run on every push. Deploy is manual from main and needs Workload Identity
Federation plus the secrets and variables named in `.github/workflows/ci-cd.yml`.
Deploy Cloud Run once by hand first so its environment variables exist.

## Interview talking points
Why three auth methods; spike arrest (smooths bursts) vs quota (allowance per period);
why the backend rejects direct calls; why secrets live in an encrypted KVM.
Next steps: token-based LLM quotas, Model Armor, semantic caching, an AI agent client.
