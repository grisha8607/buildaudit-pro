import os,json,sqlite3,webbrowser,secrets,hashlib,urllib.request
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from engine import ROOT,scan,report
TOKEN=secrets.token_hex(24)
STORE=Path(os.environ.get('LOCALAPPDATA',Path.home()))/'BuildAuditPro'
STORE.mkdir(exist_ok=True)
DB=STORE/'history.sqlite3'
with sqlite3.connect(DB) as db:
    db.execute('CREATE TABLE IF NOT EXISTS versions(id INTEGER PRIMARY KEY, created TEXT DEFAULT CURRENT_TIMESTAMP, name TEXT, body TEXT)')
class App(BaseHTTPRequestHandler):
    def send(self,data,mime='application/json',status=200):
        if not isinstance(data,bytes):data=json.dumps(data,ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header('Content-Type',mime)
        self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('Cache-Control','no-store')
        self.send_header('Content-Length',str(len(data)))
        self.end_headers();self.wfile.write(data)
    def valid(self):
        return self.headers.get('Host')=='127.0.0.1:'+str(self.server.server_port)
    def do_GET(self):
        if not self.valid():return self.send_error(403)
        if self.path=='/':
            return self.send((ROOT/'BuildAudit.html').read_bytes().replace(b'__TOKEN__',TOKEN.encode()),'text/html; charset=utf-8')
        if self.path.startswith('/vendor/') and self.path.endswith('.js'):
            f=ROOT/'vendor'/Path(self.path).name
            if f.is_file():return self.send(f.read_bytes(),'text/javascript')
        self.send_error(404)
    def do_POST(self):
        if not self.valid() or self.headers.get('X-Local')!=TOKEN:return self.send_error(403)
        try:
            n=int(self.headers['Content-Length'])
            if not 0<=n<=30000000:raise ValueError('30 MB')
            raw=self.rfile.read(n)
            if self.path=='/scan':return self.send(scan(raw))
            obj=json.loads(raw)
            if self.path in ['/xlsx','/pdf']:
                return self.send(report(obj,self.path=='/pdf'),'application/octet-stream')
            if self.path=='/ai':
                body=json.dumps(dict(model='qwen2.5:3b',stream=False,prompt=obj['prompt'][:6000])).encode()
                req=urllib.request.Request('http://127.0.0.1:11434/api/generate',body,{'Content-Type':'application/json'})
                with urllib.request.urlopen(req,timeout=120) as res:return self.send(res.read())
            with sqlite3.connect(DB) as db:
                if self.path=='/save':
                    i=db.execute('INSERT INTO versions(name,body) VALUES(?,?)',(obj['name'],raw.decode())).lastrowid
                    return self.send(i)
                if self.path=='/list':return self.send(db.execute('SELECT id,created,name FROM versions ORDER BY id DESC').fetchall())
                if self.path=='/open':return self.send(db.execute('SELECT body FROM versions WHERE id=?',(int(obj),)).fetchone()[0].encode())
            self.send_error(404)
        except Exception as e:self.send({'error':str(e)},status=400)
if __name__=='__main__':
    if not (ROOT/"BuildAudit.html").exists():
        from setup_samples import prepare
        prepare()
    with ThreadingHTTPServer(('127.0.0.1',0),App) as server:
        url=f'http://127.0.0.1:{server.server_port}/'
        print(url,'   Ctrl+C to stop')
        webbrowser.open(url)
        server.serve_forever()
