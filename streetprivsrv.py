# -*- coding: utf-8 -*-
"""CarX Street 私服 mock（纯标准库）
- 认证: /api/auth/*  (carx-id 风格)
- 游戏: /str/v1/client/*  (sessions / profiles / part-update / purchases / settings)
- GCS:  /api/v1*  → 兜底返回空
"""
import json, os, sys, time, threading, datetime, base64, gzip, struct, uuid, urllib.parse
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATE_FILE = os.environ.get("STREETPRIV_STATE", os.path.join(BASE_DIR, "street_state.json"))
LOG_FILE = os.environ.get("STREETPRIV_LOG", "/tmp/streetpriv_requests.log")
PORT = int(os.environ.get("STREETPRIV_PORT") or os.environ.get("PORT") or "8898")
HOST = os.environ.get("STREETPRIV_HOST", "127.0.0.1" if not os.environ.get("PORT") else "0.0.0.0")

LOCK = threading.Lock()
PROFILE = {}
ACCOUNT = {"carxId": "UserSTREET0001", "username": "local@street", "verified": True}
SESSIONS = {}

def now():
    return datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S")

def log(msg):
    line = "%s %s" % (datetime.datetime.now().strftime("%H:%M:%S"), msg)
    try:
        print(line, flush=True)
    except Exception:
        pass
    try:
        with open(LOG_FILE, "a") as f:
            f.write(line + "\n")
    except Exception:
        pass

def load_state():
    global PROFILE
    try:
        PROFILE = json.load(open(STATE_FILE))
    except Exception:
        PROFILE = {}

def save_state():
    try:
        tmp = STATE_FILE + ".tmp"
        json.dump(PROFILE, open(tmp, "w"), ensure_ascii=False)
        os.replace(tmp, STATE_FILE)
    except Exception as e:
        log("save_state err %r" % (e,))

def pack(obj):
    jb = json.dumps(obj, separators=(",", ":"), ensure_ascii=False).encode()
    return base64.b64encode(struct.pack("<I", len(jb)) + gzip.compress(jb)).decode()

def unpack(s):
    try:
        raw = base64.b64decode(s + "=" * (-len(s) % 4))
    except Exception:
        return None
    for cand in (raw, raw[4:] if len(raw) > 4 else b""):
        if cand[:2] == b"\x1f\x8b":
            try:
                o = json.loads(gzip.decompress(cand).decode())
                if isinstance(o, dict):
                    return o
            except Exception:
                pass
    try:
        o = json.loads(raw.decode("utf-8"))
        return o if isinstance(o, dict) else None
    except Exception:
        return None

def env(d, code="200 OK"):
    return {"d": d, "t": {"t": now()}}, code

class H(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    def log_message(self, *a):
        pass

    def _read(self):
        try:
            n = int(self.headers.get("Content-Length") or 0)
        except Exception:
            n = 0
        if n <= 0:
            return b""
        try:
            return self.rfile.read(n)
        except Exception:
            return b""

    def _send(self, obj, status="200 OK"):
        body = json.dumps(obj, ensure_ascii=False).encode()
        self.send_response(int(status.split()[0]))
        self.send_header("Content-Type", "application/json; charset=UTF-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Connection", "close")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self): self.handle_req("GET")
    def do_POST(self): self.handle_req("POST")
    def do_PUT(self): self.handle_req("PUT")
    def do_DELETE(self): self.handle_req("DELETE")

    def handle_req(self, method):
        with LOCK:
            self._handle(method)

    def _handle(self, method):
        global PROFILE
        try:
            raw = self._read()
            path = self.path
            base = path.split("?")[0]
            q = urllib.parse.parse_qs(path.split("?")[1]) if "?" in path else {}
            ctype = self.headers.get("Content-Type") or ""
            enc = (self.headers.get("Content-Encoding") or "").lower()
            log("%s %s enc=%s body=%s" % (method, path[:160], enc, raw[:200].decode("utf-8", "replace").replace("\n", " ")))
            authz = self.headers.get("Authorization") or ""
            # ---- auth (carx-id) ----
            if "/api/auth/" in base or base.startswith("/api/auth"):
                tail = base.rsplit("/", 1)[-1]
                if tail in ("login", "register", "token", "state") or base.endswith("/api/auth") or base.endswith("/api/auth/"):
                    d = dict(ACCOUNT)
                    d.update({"token": "mock-street." + ACCOUNT["carxId"], "refreshToken": "mock-street-refresh." + ACCOUNT["carxId"]})
                    self._send({"d": d, "t": {"t": now()}})
                    return
                self._send({"d": {}, "t": {"t": now()}})
                return
            # ---- GCS /api/v1 ----
            if base.startswith("/api/v1"):
                self._send({"d": {}, "t": {"t": now()}})
                return
            # ---- Street client API ----
            if base.startswith("/str/v1/client"):
                rel = base[len("/str/v1/client"):].strip("/")
                parts = [x for x in rel.split("/") if x]
                if method == "POST" and parts == ["sessions"]:
                    sid = uuid.uuid4().hex
                    SESSIONS[sid] = {"device": (self.headers.get("X-DEVICE-ID") or ""), "time": time.time()}
                    self._send({"d": {"session": {"id": sid}}, "t": {"t": now()}})
                    return
                if method == "GET" and parts == ["profiles"]:
                    self._send({"d": {"data": {"compressed_data": pack(PROFILE)}}, "t": {"t": now()}})
                    return
                if method == "POST" and parts == ["profiles", "part-update"]:
                    body = raw
                    if enc == "gzip":
                        try: body = gzip.decompress(raw)
                        except Exception: body = b""
                    try:
                        j = json.loads(body.decode("utf-8", "replace") or "{}")
                    except Exception:
                        j = {}
                    ups = (((j.get("parts") or {}).get("PROFILE") or {}).get("toUpsert") or [])
                    for u in ups:
                        cd = ((u or {}).get("profile") or {}).get("compressed_data")
                        if cd:
                            p = unpack(cd)
                            if p:
                                PROFILE = p
                                save_state()
                                log("profile updated: %d keys" % len(p))
                    self._send({"d": {}, "t": {"t": now()}})
                    return
                if method == "GET" and parts == ["settings", "time"]:
                    self._send({"d": {"time": now()}, "t": {"t": now()}})
                    return
                if parts and parts[0] == "purchases":
                    self._send({"d": {}, "t": {"t": now()}})
                    return
                # 兜底
                self._send({"d": {}, "t": {"t": now()}})
                return
            # ---- 其它兜底 ----
            self._send({"d": {}, "t": {"t": now()}})
        except Exception as e:
            log("ERR %r" % (e,))
            try:
                self._send({"e": {"status": 500, "message": str(e)}}, "500 Internal Server Error")
            except Exception:
                pass

load_state()

def application(environ, start_response):
    """WSGI adapter"""
    import io
    method = environ.get("REQUEST_METHOD", "GET")
    path = environ.get("PATH_INFO", "") or "/"
    qs = environ.get("QUERY_STRING", "")
    body = b""
    try:
        n = int(environ.get("CONTENT_LENGTH") or 0)
        if n > 0:
            body = environ["wsgi.input"].read(n)
    except Exception:
        body = b""
    headers = {}
    for k, v in environ.items():
        if k.startswith("HTTP_"):
            headers[k[5:].replace("_", "-").title()] = v
    if environ.get("CONTENT_TYPE"):
        headers["Content-Type"] = environ["CONTENT_TYPE"]
    if environ.get("CONTENT_LENGTH"):
        headers["Content-Length"] = environ["CONTENT_LENGTH"]
    h = H.__new__(H)
    h.path = path + ("?" + qs if qs else "")
    h.headers = headers
    h.rfile = io.BytesIO(body)
    out = {}
    def _send(obj, status="200 OK"):
        out["body"] = json.dumps(obj, ensure_ascii=False).encode()
        out["status"] = status
    h._send = _send
    try:
        h._handle(method)
    except Exception as e:
        log("wsgi ERR %r" % (e,))
        out["body"] = json.dumps({"e": {"status": 500, "message": str(e)}}).encode()
        out["status"] = "500 Internal Server Error"
    status = out.get("status", "200 OK")
    b = out.get("body", b'{"d":{},"t":{"t":"%s"}}' % now().encode())
    start_response(status, [("Content-Type", "application/json; charset=UTF-8"), ("Content-Length", str(len(b)))])
    return [b]

def main():
    load_state()
    srv = ThreadingHTTPServer((HOST, PORT), H)
    log("street priv server on %s:%d state=%s" % (HOST, PORT, STATE_FILE))
    srv.serve_forever()

if __name__ == "__main__":
    main()
