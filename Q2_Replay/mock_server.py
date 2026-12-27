from flask import Flask, request, jsonify
import hmac, hashlib, time

app = Flask(__name__)
seen = set()
SECRET = b"frugal-secret"

@app.route("/transaction", methods=["POST"])
def create():
    tid = f"TXN-{int(time.time()*1000)}"
    return jsonify({"txn_id": tid, "challenge": "CH-" + tid, "timestamp": str(int(time.time()*1000000))}), 201, {"X-Txn-Id": tid}

@app.route("/transaction/<tid>", methods=["PUT"])
def update(tid):
    body = request.get_data()
    ts = request.headers.get("X-Timestamp")
    mac = request.headers.get("X-Frugal-Mac")
    key = (ts, mac)
    if key in seen:
        return jsonify({"error": "REPLAY_DETECTED"}), 409
    expected = hmac.new(SECRET, body + ts.encode() + b"SALT123", hashlib.sha512).hexdigest()
    if not hmac.compare_digest(expected, mac):
        return jsonify({"error": "INVALID_MAC"}), 401
    seen.add(key)
    return jsonify({"status": "updated", "txn_id": tid}), 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
