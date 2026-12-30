"""Local job server for the LES page. Binds 127.0.0.1 only. Usage: python server.py PORT"""
import sys, json, os, time, threading
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
ROOT = os.path.dirname(os.path.abspath(__file__)); RUNS = os.path.join(ROOT, 'runs')
Q = os.path.join(ROOT, 'queue.json'); lock = threading.Lock(); CUR = os.path.join(ROOT, 'current.json')
class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def send(self, body, ct='application/json', code=200):
        self.send_response(code); self.send_header('Content-Type', ct); self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', 'no-store'); self.end_headers(); self.wfile.write(body)
    def do_GET(self):
        p = self.path.split('?')[0]
        if p == '/job':
            with lock:
                try: q = json.load(open(Q))
                except Exception: q = []
                cur = json.load(open(CUR)) if os.path.exists(CUR) else None
                if cur and cur.get('tries', 1) < 4: j = dict(cur, tries=cur.get('tries', 1) + 1); q = [None] + q
                elif q: j = q[0]
                else: j = None
                if j: json.dump(j, open(CUR, 'w')); q = q[1:]
                if j is not None: json.dump(q, open(Q, 'w'), indent=0)
            return self.send(json.dumps(j).encode())
        f = {'/': 'index.html', '/index.html': 'index.html', '/lbm.js': 'lbm.js'}.get(p)
        if not f: return self.send(b'no', code=404)
        self.send(open(os.path.join(ROOT, f), 'rb').read(), 'text/html' if f.endswith('html') else 'text/javascript')
    def do_POST(self):
        n = int(self.headers.get('Content-Length', 0)); b = self.rfile.read(n); p = self.path
        if p == '/log':
            open(os.path.join(ROOT, 'log.txt'), 'a').write(time.strftime('%H:%M:%S ') + b.decode() + '\n')
        elif p.startswith('/save/'):
            name = os.path.basename(p[6:]); assert all(c.isalnum() or c in '._-' for c in name)
            open(os.path.join(RUNS, name), 'wb').write(b)
            if name.endswith('.json'):
                if os.path.exists(CUR): os.remove(CUR)
                try:
                    import analyse; analyse.main()
                except Exception as e: open(os.path.join(ROOT, 'log.txt'), 'a').write('analyse failed %r\n' % e)
        self.send(b'{}')
ThreadingHTTPServer(('127.0.0.1', int(sys.argv[1])), H).serve_forever()

