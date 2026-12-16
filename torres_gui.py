"""Local Torres App 2.0 and approved UCI engines."""
import json, os, re, secrets, subprocess, sys, threading, time, webbrowser
from pathlib import Path
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
import chess, library2

ROOT=Path(__file__).resolve().parent
APP=ROOT/'torres-app.html'
EXE=ROOT/'Torres-4.2-AVX2.exe'
KEY=secrets.token_hex(24)
sessions={}
guard=threading.Lock()

def number(data,key,lo,hi):
    val=data[key]
    if type(val)!=int or not lo<=val<=hi: raise ValueError(key)
    return val

class Player:
    def __init__(self,data):
        self.threads=number(data,'threads',1,8)
        self.depth=number(data,'depth',4,99)
        self.external='external' in data
        self.classic=bool(data['classic'])
        self.lock=threading.Lock()
        self.touched=time.monotonic()
        path,opts=library2.resolve(data) if 'external' in data else (EXE,[('Threads',self.threads),('Classic',str(self.classic).lower())])
        self.proc=subprocess.Popen([str(path)],cwd=str(path.parent),stdin=subprocess.PIPE,stdout=subprocess.PIPE,
            text=True,encoding='utf8',errors='replace',creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        try:
            timer=threading.Timer(15,self.close)
            timer.start()
            self.send('uci')
            self.wait('uciok')
            for name,value in opts:self.send(f'setoption name {name} value {value}')
            self.send('ucinewgame')
            self.send('isready')
            self.wait('readyok')
            timer.cancel()
        except Exception:
            self.close()
            raise

    def send(self,s):
        self.proc.stdin.write(s+'\n')
        self.proc.stdin.flush()

    def wait(self,word):
        for line in self.proc.stdout:
            if line.strip()==word:return
        raise RuntimeError('Engine failed to start')

    def close(self):
        if self.proc.poll() is None:
            self.proc.kill()
            self.proc.wait()

    def search(self,data,emit):
        moves=data['moves']
        if not isinstance(moves,list) or len(moves)>500:raise ValueError('moves')
        board=chess.Board(data['fen'])
        if not board.is_valid():raise ValueError('Invalid starting position')
        fen=board.fen(en_passant='fen')
        for m in moves:
            if not isinstance(m,str) or not re.fullmatch('[a-h][1-8][a-h][1-8][qrbn]?',m):raise ValueError('move')
            board.push_uci(m)
        w,b,inc=[number(data,k,0,7200000) for k in ('white','black','inc')]
        self.send('position fen '+fen+(' moves '+' '.join(moves) if moves else ''))
        self.send(f'go wtime {max(1,w)} btime {max(1,b)} winc {inc} binc {inc}'+('' if self.external else f' depth {self.depth}'))
        for line in self.proc.stdout:
            t=line.split()
            if t[:1]==['info'] and 'depth' in t and 'score' in t and 'pv' in t and 'string' not in t and ('multipv' not in t or t[t.index('multipv')+1]=='1'):
                val=lambda key:int(t[t.index(key)+1]) if key in t else None
                emit(dict(depth=val('depth'),score=val('cp'),mate=val('mate'),nodes=val('nodes'),
                          nps=val('nps'),pv=t[t.index('pv')+1:]))
            elif t[:1]==['bestmove']:
                board.parse_uci(t[1])
                emit({'best':t[1]})
                return
        raise RuntimeError('Search interrupted')

def remove(sid):
    with guard: player=sessions.pop(sid,None)
    if player:player.close()

def cleanup():
    while True:
        time.sleep(20)
        with guard:
            expired=[k for k,p in sessions.items() if not p.lock.locked() and time.monotonic()-p.touched>1800]
        for k in expired:remove(k)

class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args):pass
    def headers_for(self,mime):
        self.send_response(200)
        self.send_header('Content-Type',mime+'; charset=utf-8')
        self.send_header('Cache-Control','no-store')
        self.send_header('X-Frame-Options','DENY')
        self.end_headers()
    def emit(self,obj):
        self.wfile.write((json.dumps(obj)+'\n').encode())
        self.wfile.flush()
    def do_GET(self):
        if self.path=='/favicon.ico':
            self.send_response(204)
            self.end_headers()
            return
        if self.path!='/' or self.headers.get('Host')!=host:return self.send_error(404)
        self.headers_for('text/html')
        self.wfile.write(APP.read_bytes().replace(b'__TORRES_LOCAL_SESSION__',KEY.encode(),1))
    def do_POST(self):
        if (self.path!='/uci' or self.headers.get('Host')!=host or self.headers.get('Origin')!='http://'+host
            or self.headers.get('X-Torres')!=KEY or self.headers.get_content_type()!='application/json'):
            return self.send_error(403)
        self.headers_for('application/x-ndjson')
        sid=None
        try:
            size=int(self.headers.get('Content-Length',0))
            if not 0<size<=64000:raise ValueError('request')
            d=json.loads(self.rfile.read(size))
            op=d['op']
            if op in ('pick','list','forget'):return self.emit(library2.manage(d))
            if op=='versions':return self.emit(library2.versions())
            if op=='create':
                sid=secrets.token_hex(16)
                with guard:
                    if len(sessions)>=8:raise ValueError('Too many active engines')
                p=Player(d)
                with guard:sessions[sid]=p
                return self.emit(dict(id=sid,threads=p.threads,depth=p.depth))
            sid=d['id']
            if op=='close':
                remove(sid)
                return self.emit({'ok':True})
            with guard:p=sessions.get(sid)
            if not p or op!='go':raise ValueError('Session ended')
            with p.lock:
                p.search(d,self.emit)
                p.touched=time.monotonic()
        except ConnectionError:
            if sid:remove(sid)
        except Exception as e:
            if isinstance(sid,str):remove(sid)
            try:self.emit({'error':str(e)[:160]})
            except ConnectionError:pass

if __name__=='__main__':
    if not APP.exists() or not EXE.exists():raise SystemExit('Missing Torres application or engine')
    ThreadingHTTPServer.allow_reuse_address=False
    try:
        server=ThreadingHTTPServer(('127.0.0.1',8795),Handler)
    except OSError:
        server=ThreadingHTTPServer(('127.0.0.1',0),Handler)
    host='127.0.0.1:'+str(server.server_port)
    url='http://'+host+'/'
    print(url,flush=True)
    threading.Thread(target=cleanup,daemon=True).start()
    if '--test' not in sys.argv:webbrowser.open(url)
    try:server.serve_forever()
    except KeyboardInterrupt:pass
    finally:
        for sid in list(sessions):remove(sid)
        server.server_close()
