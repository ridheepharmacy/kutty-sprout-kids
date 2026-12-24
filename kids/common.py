import json, os, subprocess, hashlib, datetime, tempfile
from pathlib import Path
from zoneinfo import ZoneInfo
ROOT=Path(__file__).resolve().parents[1]
HISTORY=ROOT/'history.json'
def today(): return datetime.datetime.now(ZoneInfo('Asia/Kolkata')).date().isoformat()
def run(args, **kw):
    return subprocess.run([str(x) for x in args],check=True,**kw)
def capture(args):
    return run(args,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True).stdout
def atomic(p,data):
    p=Path(p); p.parent.mkdir(parents=True,exist_ok=True)
    tmp=p.with_suffix(p.suffix+'.tmp')
    tmp.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    tmp.replace(p)
def load(p): return json.loads(Path(p).read_text(encoding='utf-8'))
def digest(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''): h.update(b)
    return h.hexdigest()
def probe(p):
    return json.loads(capture(['ffprobe','-v','error','-show_streams','-show_format','-of','json',p]))
def duration(p): return float(probe(p)['format']['duration'])
def require(*keys):
    missing=[k for k in keys if not os.getenv(k)]
    if missing: raise RuntimeError('Missing configuration: '+', '.join(missing))
def checkpoint(h):
    atomic(HISTORY,h)
    if os.getenv('GITHUB_ACTIONS')=='true':
        run(['git','add','history.json'],cwd=ROOT)
        status=capture(['git','status','--porcelain','history.json'])
        if status.strip():
            run(['git','commit','-m','Automated channel journal update'],cwd=ROOT)
            run(['git','push','origin','HEAD'],cwd=ROOT)
def safe_error(e):
    # Never print token-bearing URLs or API response bodies.
    return type(e).__name__+': '+str(e)[:300] if isinstance(e,(ValueError,AssertionError)) else type(e).__name__
