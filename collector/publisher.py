import json, os, subprocess, tempfile
from pathlib import Path
from .model import now

def atomic_json(path,data):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.NamedTemporaryFile(mode="w",encoding="utf-8",dir=path.parent,delete=False) as f:
        tmp=Path(f.name)
        try:
            json.dump(data,f,ensure_ascii=False,indent=2);f.write("\n");f.flush();os.fsync(f.fileno())
        except BaseException:
            tmp.unlink(missing_ok=True);raise
    try: os.replace(tmp,path)
    finally: tmp.unlink(missing_ok=True)

def export(sources,storage,path,private=False):
    sources.assert_unchanged()
    # Private mode exports the same snapshot format, but only as a local
    # file for the owner to copy home (scp); it is never git-published.
    enabled=sources.list_collectable() if private else sources.list_enabled()
    if not enabled: return False
    public=[];items=[]
    for s in sorted(enabled,key=lambda x:x["id"]):
        public.append({k:s[k] for k in ("id","name","category","homepage")})
        items.extend(storage.read_items(s["id"]))
    items.sort(key=lambda i:(i["publishedAt"] or i["observedAt"],i["id"]),reverse=True)
    payload={"schemaVersion":1,"sources":public,"items":items}
    path=Path(path)
    if path.exists():
        old=json.loads(path.read_text(encoding="utf-8"))
        if all(old.get(k)==v for k,v in payload.items()): return False
    atomic_json(path,{**payload,"generatedAt":now()})
    return True

def git(repo,*args):
    p=subprocess.run(["git","-C",str(repo),*args],capture_output=True,text=True,timeout=90,env={**os.environ,"GIT_TERMINAL_PROMPT":"0"})
    if p.returncode: raise RuntimeError("git "+args[0]+" failed")
    return p.stdout.strip()

def sync(repo,sources,snapshot):
    repo=Path(repo); snapshot=Path(snapshot)
    if git(repo,"branch","--show-current")!="main": raise RuntimeError("publication requires main")
    if git(repo,"status","--porcelain"): raise RuntimeError("publication worktree must be clean")
    git(repo,"fetch","origin","main")
    git(repo,"merge","--ff-only","origin/main")
    from .sources import Sources
    sources.assert_unchanged()
    remote=Sources(repo/"sources")
    if remote.errors or remote.list()!=sources.list(): raise RuntimeError("source configuration changed; reload collector")
    if not sources.list_enabled(): return
    data=json.loads(snapshot.read_text(encoding="utf-8"))
    expected=[{k:s[k] for k in ("id","name","category","homepage")} for s in sorted(sources.list_enabled(),key=lambda x:x["id"])]
    if data["sources"]!=expected: raise RuntimeError("stale source snapshot")
    dest=repo/"data/feed.json"
    if dest.exists():
        previous=json.loads(dest.read_text(encoding="utf-8"))
        if all(previous.get(k)==data.get(k) for k in ("schemaVersion","sources","items")):
            sources.assert_unchanged()
            git(repo,"push","origin","main"); return
        if previous.get("items") and not data["items"]: raise RuntimeError("refusing empty replacement; review manually")
    atomic_json(dest,data)
    git(repo,"add","--","data/feed.json")
    git(repo,"commit","-m","data: refresh technology feeds","--","data/feed.json")
    sources.assert_unchanged()
    git(repo,"push","origin","main")
