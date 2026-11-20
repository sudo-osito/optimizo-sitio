#!/usr/bin/env python3
"""Sirve sitio/www sin caché (Firefox no muestra copias viejas).  python3 sitio/servir.py → http://127.0.0.1:4430/"""
import functools, http.server, pathlib
WWW = pathlib.Path(__file__).resolve().parent / "www"
class H(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()
    def send_error(self, code, message=None, explain=None):
        if code == 404 and (WWW / "404.html").exists():
            b = (WWW / "404.html").read_bytes()
            self.send_response(404); self.send_header("Content-Type", "text/html; charset=utf-8"); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
        else: super().send_error(code, message, explain)
    def log_message(self, *a): pass
http.server.ThreadingHTTPServer(("127.0.0.1", 4430), functools.partial(H, directory=str(WWW))).serve_forever()
