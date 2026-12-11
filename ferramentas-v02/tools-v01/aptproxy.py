#!/usr/bin/env python3
# Proxy HTTP local -> HTTPS upstream (contorna falha de TLS do apt no box)
import http.server, socketserver, urllib.request, urllib.error, shutil, sys, time
class H(http.server.BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    def log_message(self, *a): pass
    def _go(self, head=False):
        url = self.path
        if not url.startswith("http"):
            url = "http://" + self.headers.get("Host","") + url
        if url.startswith("http://"):
            url = "https://" + url[7:]
        last = None
        for i in range(6):
            try:
                req = urllib.request.Request(url, method="HEAD" if head else "GET",
                        headers={"User-Agent": "curl/8"})
                r = urllib.request.urlopen(req, timeout=60)
                self.send_response(r.status)
                for k in ("Content-Type","Content-Length","Last-Modified","ETag"):
                    if r.headers.get(k): self.send_header(k, r.headers[k])
                self.end_headers()
                if not head: shutil.copyfileobj(r, self.wfile, 1<<20)
                return
            except urllib.error.HTTPError as e:
                self.send_response(e.code); self.send_header("Content-Length","0"); self.end_headers(); return
            except Exception as e:
                last = e; time.sleep(1+i)
        self.send_response(502); self.send_header("Content-Length","0"); self.end_headers()
    def do_GET(self): self._go()
    def do_HEAD(self): self._go(True)
class S(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True; allow_reuse_address = True
S(("127.0.0.1", int(sys.argv[1]) if len(sys.argv)>1 else 3142), H).serve_forever()
