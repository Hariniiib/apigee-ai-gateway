import hmac, json, logging, os, time, uuid
import httpx
from fastapi import Depends, FastAPI, Header, HTTPException
from pydantic import BaseModel, Field

BACKEND_KEY = os.getenv("BACKEND_KEY") or "local-dev-key"
if os.getenv("K_SERVICE") and BACKEND_KEY == "local-dev-key":
    raise RuntimeError("Set a strong BACKEND_KEY before deploying to Cloud Run")

logging.basicConfig(level=logging.INFO, format="%(message)s")
log = logging.getLogger("ai-backend")
app = FastAPI(title="AI Backend", version="1.0.0")

class ChatIn(BaseModel):
    prompt: str = Field(min_length=1, max_length=4000)
    provider: str = "mock"

def check_key(x_backend_key: str = Header(default="")):
    if not hmac.compare_digest(x_backend_key.encode(), BACKEND_KEY.encode()):
        raise HTTPException(401, "Direct access denied")

async def post(url, headers, body):
    try:
        async with httpx.AsyncClient(timeout=45) as c:
            r = await c.post(url, headers=headers, json=body)
            r.raise_for_status()
            return r.json()
    except httpx.HTTPError as e:
        log.error(json.dumps({"severity": "ERROR", "upstream_error": str(e)}))
        raise HTTPException(502, "Upstream AI provider failed")

async def gemini(prompt):
    key, model = os.getenv("GEMINI_API_KEY"), os.getenv("GEMINI_MODEL") or "gemini-3.8-flash"
    if not key:
        raise HTTPException(503, "GEMINI_API_KEY not configured")
    d = await post(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
                   {"x-goog-api-key": key}, {"contents": [{"parts": [{"text": prompt}]}]})
    parts = (d.get("candidates") or [{}])[0].get("content", {}).get("parts", [])
    return "".join(p.get("text", "") for p in parts), model

async def third_party(prompt):
    key, model, base = (os.getenv(k) for k in ("LLM_API_KEY", "LLM_MODEL", "LLM_BASE_URL"))
    if not (key and model and base):
        raise HTTPException(503, "Third-party LLM not configured")
    d = await post(f"{base.rstrip('/')}/chat/completions", {"Authorization": f"Bearer {key}"},
                   {"model": model, "messages": [{"role": "user", "content": prompt}]})
    return d["choices"][0]["message"]["content"], model

async def custom(prompt):
    words = prompt.lower().split()
    score = sum(w.strip(".,!?") in {"good", "great", "love"} for w in words) - \
            sum(w.strip(".,!?") in {"bad", "poor", "hate"} for w in words)
    label = "positive" if score > 0 else "negative" if score < 0 else "neutral"
    return f"Sentiment: {label} ({len(words)} words)", "keyword-sentiment"

async def mock(prompt):
    return f"Mock reply to: {prompt}", "mock-1"

PROVIDERS = {"gemini": gemini, "third_party": third_party, "custom": custom, "mock": mock}

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/v1/chat", dependencies=[Depends(check_key)])
async def chat(body: ChatIn, x_request_id: str = Header(default="")):
    if body.provider not in PROVIDERS:
        raise HTTPException(400, f"provider must be one of {list(PROVIDERS)}")
    start, rid = time.perf_counter(), x_request_id or str(uuid.uuid4())
    text, model = await PROVIDERS[body.provider](body.prompt)
    ms = round((time.perf_counter() - start) * 1000)
    log.info(json.dumps({"request_id": rid, "provider": body.provider, "latency_ms": ms}))
    return {"text": text, "provider": body.provider, "model": model, "request_id": rid, "latency_ms": ms}
