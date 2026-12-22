#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""WSGI 适配：让 dr3privsrv 在 PythonAnywhere / Vercel 等 WSGI 平台上跑"""
import io, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dr3privsrv as srv

def application(environ, start_response):
    import re
    method = environ.get("REQUEST_METHOD", "GET")
    path = environ.get("PATH_INFO") or "/"
    qs = environ.get("QUERY_STRING") or ""
    if "//" in path:
        environ["PATH_INFO"] = re.sub(r"/+", "/", path)
        path = environ["PATH_INFO"]
    if path.startswith("/duels/ghost/"):
        gid = path.rsplit("/", 1)[-1]
        try:
            data = srv.ghost_bytes(gid)
        except Exception:
            data = b""
        start_response("200 OK", [("Content-Type", "application/octet-stream"),
                                  ("Content-Length", str(len(data)))])
        return [data]
    if path == "/dr3priv.zip":
        p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dr3priv.zip")
        try:
            data = open(p, "rb").read()
            start_response("200 OK", [("Content-Type", "application/zip"),
                                      ("Content-Disposition", 'attachment; filename="dr3priv.zip"'),
                                      ("Content-Length", str(len(data)))])
            return [data]
        except Exception:
            b = json.dumps({"e": {"message": "zip not found"}}).encode()
            start_response("404 Not Found", [("Content-Type", "application/json"),
                                             ("Content-Length", str(len(b)))])
            return [b]
    # CarX Street 路由
    if path.startswith("/str/"):
        import streetprivsrv as stpriv
        return stpriv.application(environ, start_response)
    if path.startswith("/api/v1"):
        import datetime as _dt
        b = json.dumps({"d": {}, "t": {"t": _dt.datetime.now().strftime("%Y-%m-%dT%H:%M:%S")}}).encode()
        start_response("200 OK", [("Content-Type", "application/json; charset=UTF-8"),
                                  ("Content-Length", str(len(b)))])
        return [b]
    if qs:
        path = path + "?" + qs
    headers = {}
    for k, v in environ.items():
        if k.startswith("HTTP_"):
            headers[k[5:].replace("_", "-").title()] = v
    if environ.get("CONTENT_TYPE"):
        headers["Content-Type"] = environ["CONTENT_TYPE"]
    if environ.get("CONTENT_LENGTH"):
        headers["Content-Length"] = environ["CONTENT_LENGTH"]
    try:
        n = int(environ.get("CONTENT_LENGTH") or 0)
    except Exception:
        n = 0
    body = environ["wsgi.input"].read(n) if n > 0 else b""
    h = srv.H.__new__(srv.H)
    h.path = path
    h.headers = headers
    h.rfile = io.BytesIO(body)
    cap = {}
    def _send(obj, code=200):
        cap["code"] = code
        cap["body"] = json.dumps(obj, ensure_ascii=False).encode()
    h._send = _send
    h.log_message = lambda *a: None
    try:
        srv.H.handle_req(h, method)
    except Exception as e:
        cap["code"] = 500
        cap["body"] = json.dumps({"e": {"m": "wsgi error: %s" % e}}).encode()
    code = cap.get("code", 200)
    out = cap.get("body", b"{}")
    start_response("%d OK" % code, [("Content-Type", "application/json; charset=UTF-8"),
                                     ("Content-Length", str(len(out)))])
    return [out]
