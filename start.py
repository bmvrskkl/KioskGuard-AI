# /// script
# requires-python = ">=3.10"
# dependencies = ["duckdb==1.4.4"]
# ///
"""Launch a loopback-only investigation desk with the bundled dataset."""
import os, webbrowser, threading, re, gzip, hashlib, shutil, sys, json
from pathlib import Path
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlsplit,parse_qs
from agent import investigate,database,FIELDS
ROOT=Path(__file__).resolve().parent
DB=ROOT/'data/evidence/network.duckdb'

def restore():
    if DB.exists():return
    if not list((ROOT/'inputs').glob('block-*.gz')):
        import tempfile
        from generate import simulate
        print('First launch: building 1M synthetic attempts, please allow several minutes.',flush=True)
        with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
            scratch=Path(tmp)/'generated'
            simulate(scratch,1000000,36,20261224,'mixed')
            DB.parent.mkdir(exist_ok=True,parents=True)
            (scratch/'evidence/network.duckdb').rename(DB)
        return
    DB.parent.mkdir(exist_ok=True,parents=True)
    temp=DB.with_suffix('.partial')
    try:
        with temp.open('xb') as out:
            for part in sorted((ROOT/'inputs').glob('block-*.gz')):
                with gzip.open(part,'rb') as stream:shutil.copyfileobj(stream,out)
        h=hashlib.sha256()
        with temp.open('rb') as inp:
            for chunk in iter(lambda:inp.read(1048576),b''):h.update(chunk)
        if h.hexdigest()!=(ROOT/'inputs/network.sha256').read_text().strip():raise ValueError('Database archive incomplete')
        temp.rename(DB)
    finally:
        if temp.exists():temp.unlink()
class Desk(BaseHTTPRequestHandler):
    def reply(self,kind,b):
        self.send_response(200)
        self.send_header('Content-Type',kind+'; charset=utf-8')
        self.send_header('Cache-Control','no-store')
        self.send_header('Content-Length',str(len(b)))
        self.send_header('X-Frame-Options','DENY')
        self.end_headers();self.wfile.write(b)
    def do_GET(self):
        if self.headers.get('Host')!='127.0.0.1:'+str(self.server.server_port):return self.send_error(403)
        u=urlsplit(self.path)
        if u.path=='/':return self.reply('text/html',(ROOT/'KioskGuard.html').read_bytes())
        m=re.fullmatch('/case/([0-9]{1,3})',u.path)
        if not m:return self.send_error(404)
        omit=parse_qs(u.query).get('omit',[None])[0]
        if omit and omit not in FIELDS:return self.send_error(400)
        try:
            with database(DB) as db:result=investigate(db,int(m[1]),omit=omit)
        except Exception:return self.send_error(422,'Review database or day')
        self.reply('application/json',json.dumps(result).encode())
if __name__=='__main__':
    restore()
    if '--restore' in sys.argv:print('Evidence database ready');sys.exit()
    with HTTPServer(('127.0.0.1',8765),Desk) as server:
        url='http://127.0.0.1:8765/'
        print('KioskGuard ready at',url,flush=True)
        if '--no-browser' not in sys.argv:threading.Timer(.5,webbrowser.open,args=[url]).start()
        try:server.serve_forever()
        except KeyboardInterrupt:pass
