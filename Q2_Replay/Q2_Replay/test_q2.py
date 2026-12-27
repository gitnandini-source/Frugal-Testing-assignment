import requests, hmac, hashlib, json, time

BASE = "http://localhost:5000"
SECRET = b"frugal-secret"

# 1. POST - get transaction ID from header
r = requests.post(f"{BASE}/transaction")
tid = r.headers["X-Txn-Id"]
print(f"TXN: {tid}")

# 2. PUT with HMAC-SHA512
body = json.dumps({"amount": 500}).encode()
ts = str(int(time.time() * 1000000))
mac = hmac.new(SECRET, body + ts.encode() + b"SALT123", hashlib.sha512).hexdigest()
headers = {"X-Timestamp": ts, "X-Frugal-Mac": mac, "Content-Type": "application/json"}

r1 = requests.put(f"{BASE}/transaction/{tid}", data=body, headers=headers)
print(f"PUT 1: {r1.status_code} {r1.text}")

# 3. Replay attack - exact same packet within 150ms
time.sleep(0.05)
r2 = requests.put(f"{BASE}/transaction/{tid}", data=body, headers=headers)
print(f"REPLAY: {r2.status_code} {r2.text}")

# 4. Assertion
if r2.status_code in (200, 201):
    print("HIGH-RISK DATA-MUTATION VULNERABILITY: Replay accepted!")
    raise AssertionError("Replay not blocked")

assert r2.status_code in (409, 422)
print("Q2 PASS: Replay correctly rejected with 409")
