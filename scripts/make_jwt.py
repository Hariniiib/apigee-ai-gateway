import base64, hashlib, hmac, json, os, time

def b64(b): return base64.urlsafe_b64encode(b).rstrip(b"=").decode()

now = int(time.time())
msg = b64(json.dumps({"alg": "HS256", "typ": "JWT"}).encode()) + "." + b64(json.dumps(
    {"iss": "ai-demo-issuer", "aud": "ai-gateway", "sub": "demo-user", "iat": now, "exp": now + 900}).encode())
print(msg + "." + b64(hmac.new(os.environ["JWT_SECRET"].encode(), msg.encode(), hashlib.sha256).digest()))
