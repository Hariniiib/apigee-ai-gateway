"""python scripts/test_client.py local            (backend on localhost)
python scripts/test_client.py https://YOUR_HOST  (through Apigee)"""
import base64, json, os, pathlib, sys, urllib.error, urllib.request

def post(url, data, headers):
    try:
        with urllib.request.urlopen(urllib.request.Request(url, data=data, headers=headers)) as r:
            return r.status, r.read().decode()
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()

target = sys.argv[1] if len(sys.argv) > 1 else "local"
J = {"Content-Type": "application/json"}
if target == "local":
    key = os.getenv("BACKEND_KEY", "local-dev-key")
    for p in ("mock", "custom", "gemini"):
        print(p, post("http://localhost:8080/v1/chat", json.dumps({"prompt": "APIs are great", "provider": p}).encode(), {**J, "x-backend-key": key}))
else:
    c = json.loads((pathlib.Path(__file__).parent.parent / ".secrets.json").read_text())
    basic = base64.b64encode(f"{c['client_id']}:{c['client_secret']}".encode()).decode()
    s, b = post(f"{target}/oauth/token", b"grant_type=client_credentials",
                {"Authorization": "Basic " + basic, "Content-Type": "application/x-www-form-urlencoded"})
    print("token", s)
    if s != 200: sys.exit(b)
    q = json.dumps({"question": "What is an API gateway?", "model": "mock"}).encode()
    bearer = {**J, "Authorization": "Bearer " + json.loads(b)["access_token"]}
    print("oauth", post(f"{target}/ai/v1/chat", q, bearer))
    print("api key", post(f"{target}/ai/v1/partner/chat", q, {**J, "x-api-key": c["client_id"]}))
    print("no auth (expect 401)", post(f"{target}/ai/v1/chat", q, J)[0])
    print("rate limit (expect some 429)", [post(f"{target}/ai/v1/chat", q, bearer)[0] for _ in range(8)])
