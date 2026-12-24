"""Deploy proxies, secrets, API product and test app to Apigee X.
Needs env vars APIGEE_ORG, APIGEE_ENV, BACKEND_URL, BACKEND_KEY, JWT_SECRET and a gcloud login."""
import io, json, os, pathlib, shutil, subprocess, sys, urllib.error, urllib.request, uuid, zipfile

need = ["APIGEE_ORG", "APIGEE_ENV", "BACKEND_URL", "BACKEND_KEY", "JWT_SECRET"]
missing = [n for n in need if not os.getenv(n)]
if missing: sys.exit(f"Missing env vars: {missing}")
ORG, ENV, URL, BKEY, JKEY = (os.environ[n] for n in need)
if not URL.startswith("https://"): sys.exit("BACKEND_URL must start with https://")
if len(JKEY) < 32: sys.exit("JWT_SECRET must be at least 32 characters")
API = f"https://apigee.googleapis.com/v1/organizations/{ORG}"
ROOT = pathlib.Path(__file__).resolve().parent.parent
TOKEN = subprocess.check_output([shutil.which("gcloud"), "auth", "print-access-token"], text=True).strip()

def call(method, path, data=None, ctype="application/json", ok=()):
    if isinstance(data, dict): data = json.dumps(data).encode()
    r = urllib.request.Request(API + path, data=data, method=method,
        headers={"Authorization": f"Bearer {TOKEN}", "Content-Type": ctype})
    try:
        with urllib.request.urlopen(r) as res: return json.load(res)
    except urllib.error.HTTPError as e:
        if e.code in ok: return None
        sys.exit(f"{method} {path} -> {e.code}: {e.read().decode()}")

# secrets in an encrypted key value map
kvm = f"/environments/{ENV}/keyvaluemaps"
call("POST", kvm, {"name": "ai-secrets", "encrypted": True}, ok=(409,))
for name, value in (("backend_key", BKEY), ("jwt_secret", JKEY)):
    entry = {"name": name, "value": value}
    if call("POST", f"{kvm}/ai-secrets/entries", entry, ok=(409,)) is None:
        call("PUT", f"{kvm}/ai-secrets/entries/{name}", entry)

for proxy in ("ai-oauth", "ai-gateway"):
    buf, base = io.BytesIO(), ROOT / "apigee" / proxy
    with zipfile.ZipFile(buf, "w") as z:
        for f in (base / "apiproxy").rglob("*"):
            if f.is_file():
                z.writestr(f.relative_to(base).as_posix(), f.read_text().replace("__BACKEND_URL__", URL.rstrip("/")))
    b = uuid.uuid4().hex
    body = (f'--{b}\r\nContent-Disposition: form-data; name="file"; filename="{proxy}.zip"\r\n'
            "Content-Type: application/zip\r\n\r\n").encode() + buf.getvalue() + f"\r\n--{b}--\r\n".encode()
    rev = call("POST", f"/apis?action=import&name={proxy}", body, f"multipart/form-data; boundary={b}")["revision"]
    call("POST", f"/environments/{ENV}/apis/{proxy}/revisions/{rev}/deployments?override=true")
    print(f"Deployment started: {proxy} revision {rev}")

call("POST", "/apiproducts", {"name": "ai-product", "displayName": "AI Product", "approvalType": "auto",
     "environments": [ENV], "proxies": ["ai-oauth", "ai-gateway"], "apiResources": ["/", "/**"]}, ok=(409,))
email = "demo@example.com"
call("POST", "/developers", {"email": email, "firstName": "Demo", "lastName": "Dev", "userName": "demo"}, ok=(409,))
app = call("POST", f"/developers/{email}/apps", {"name": "ai-demo-app", "apiProducts": ["ai-product"]}, ok=(409,)) \
      or call("GET", f"/developers/{email}/apps/ai-demo-app")
cred = app["credentials"][0]
(ROOT / ".secrets.json").write_text(json.dumps({"client_id": cred["consumerKey"], "client_secret": cred["consumerSecret"]}, indent=2))
print("Done. Client credentials saved to .secrets.json (allow a few minutes for deployment).")
