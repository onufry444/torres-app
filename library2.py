from pathlib import Path
import chess.engine, hashlib, json, subprocess, sys, threading, re, base64
ROOT=Path(__file__).resolve().parent
FILE=ROOT/'library.json'
lock=threading.Lock()
library=json.loads(FILE.read_text(encoding='utf8')) if FILE.exists() else {}
def digest(p):
    with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save():
    temp=FILE.with_suffix('.tmp')
    temp.write_text(json.dumps(library),encoding='utf8')
    temp.replace(FILE)
def probe(p):
    key=digest(p)
    with chess.engine.SimpleEngine.popen_uci([str(p)],cwd=str(p.parent),timeout=10,creationflags=subprocess.CREATE_NO_WINDOW) as e:
        options=[dict(name=o.name,type=o.type,default=o.default,min=o.min,max=o.max,var=o.var)
                 for o in e.options.values() if o.type in ('spin','check','combo','string','file','path') and o.name.lower() not in ('uci_variant','uci_chess960','ponder')]
        return key,dict(path=str(p),name=e.id.get('name',p.stem)[:72],options=options)
def manage(d):
    if d['op']=='pick':
        result=subprocess.run([sys.executable,'-B',str(Path(__file__).resolve())],capture_output=True,timeout=180,check=True)
        if result.stdout:
            key,entry=json.loads(result.stdout)
            with lock:
                library[key]=entry
                save()
    with lock:
        if d['op']=='forget':
            library.pop(d['key'],None)
            save()
        return dict(items=[dict(key=k,name=v['name'],options=v['options']) for k,v in library.items()])
def resolve(d):
    with lock:entry=library.get(d['external'])
    if not entry:raise ValueError('Select the engine again')
    p=Path(entry['path'])
    if not p.is_file() or digest(p)!=d['external']:raise ValueError('File changed or moved. Import it again.')
    settings=[]
    for o in entry['options']:
        n=o['name']
        if n not in d['settings']:continue
        v=d['settings'][n]
        if re.search(r'[\r\n\x00]',str(v)+n):raise ValueError('Invalid UCI option')
        option=chess.engine.Option(n,o['type'],o['default'],o['min'],o['max'],o['var'])
        value=option.parse(v)
        if value!=o['default']:settings.append((n,str(value).lower() if isinstance(value,bool) else str(value)))
    return p,settings
def versions():
    records=[]
    for p in (ROOT/'versions').glob('*.html'):
        try:
            if p.stat().st_size>50000000:continue
            s=p.read_text(encoding='utf8')
            v=int(re.search(r'<meta id="active-version" content="(\d+)">',s)[1])
            net=json.loads(s.split('const NET=')[1].split(',PIECES=')[0])
            wasm=re.search(r'<script id="gw" type="text/plain">([^<]+)',s)[1].strip()
            if v>3 and base64.b64decode(wasm,validate=True).startswith(b'\x00asm'):records.append(dict(v=v,net=net,wasm=wasm))
        except Exception:continue
    return dict(records=records)
if __name__=='__main__':
    import tkinter as tk
    from tkinter import filedialog,messagebox
    root=tk.Tk()
    root.withdraw()
    root.attributes('-topmost',True)
    path=filedialog.askopenfilename(parent=root,title='Choose a trusted UCI engine',filetypes=[('Windows engine','*.exe')])
    if path and path.lower().endswith('.exe') and messagebox.askyesno('Trust this program?',path+'\n\nThis executable will run now and whenever you select it for play, with your Windows permissions. Only approve engines you trust.',parent=root,default='no'):
        try:print(json.dumps(probe(Path(path).resolve())))
        except Exception as e:messagebox.showerror('Could not load UCI engine',str(e),parent=root)
    root.destroy()
