import json, re
from pathlib import Path
from urllib.parse import urlsplit
from datetime import datetime

def is_url(value):
    if not isinstance(value,str): return False
    try:
        p=urlsplit(value)
        return p.scheme in ("http","https") and bool(p.hostname) and not p.username and not p.password and not any(c.isspace() for c in value)
    except ValueError: return False

def eligible(s):
    return s["enabled"] and s["verification"]["status"]=="verified" and s["publication"]["status"]=="allowed"

def collectable(s):
    # Private collection only: fetch must be verified; publication status is
    # irrelevant because private results are never published. A restricted or
    # unknown publication status is NOT an approval to publish.
    return s["enabled"] and s["verification"]["status"]=="verified"

def validate(s):
    if not isinstance(s,dict): raise ValueError("expected object")
    for k in ("id","name","category","homepage"):
        if not isinstance(s.get(k),str) or not s[k].strip(): raise ValueError("invalid "+k)
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*",s["id"]): raise ValueError("invalid id")
    if not is_url(s["homepage"]): raise ValueError("invalid homepage")
    if type(s.get("enabled")) is not bool: raise ValueError("invalid enabled")
    if type(s.get("intervalSeconds")) is not int or s["intervalSeconds"]<=0: raise ValueError("invalid interval")
    a=s.get("acquisition")
    if not isinstance(a,dict) or not isinstance(a.get("adapter"),str) or not a["adapter"].strip() or not is_url(a.get("endpoint")) or not isinstance(a.get("options",{}),dict): raise ValueError("invalid acquisition")
    v=s.get("verification")
    if not isinstance(v,dict) or v.get("status") not in ("unverified","verified","failed") or "checkedAt" not in v: raise ValueError("invalid verification")
    if v["checkedAt"] is not None:
        if not isinstance(v["checkedAt"],str) or datetime.fromisoformat(v["checkedAt"].replace("Z","+00:00")).tzinfo is None: raise ValueError("invalid checkedAt")
    elif v["status"]=="verified": raise ValueError("missing checkedAt")
    p=s.get("publication")
    if not isinstance(p,dict) or p.get("status") not in ("unknown","allowed","restricted") or "evidence" not in p: raise ValueError("invalid publication")
    if p["evidence"] is not None and not isinstance(p["evidence"],str): raise ValueError("invalid evidence")
    if p["status"]=="allowed" and not (p["evidence"] or "").strip(): raise ValueError("missing evidence")
    return s

class Sources:
    def __init__(self,path):
        self.path=Path(path)
        self.errors=[]
        if not self.path.is_dir(): raise OSError("source directory missing")
        self._entries={}
        groups={}
        for f in sorted(self.path.glob("*.json")):
            try:
                s=validate(json.loads(f.read_text(encoding="utf-8")))
                groups.setdefault(s["id"],[]).append((f,s))
            except (ValueError,OSError,TypeError) as exc:
                self.errors.append(f"{f.name}: {type(exc).__name__}")
        for key,entries in groups.items():
            if len(entries)!=1:
                self.errors.append("duplicate source: "+key); continue
            f,s=entries[0]
            if f.stem!=key:
                self.errors.append("filename mismatch: "+f.name); continue
            self._entries[key]=s
    def assert_unchanged(self):
        current=Sources(self.path)
        if current.errors or self.errors or current.list()!=self.list():
            raise ValueError("source configuration changed; restart collector")
    def list(self):
        import copy
        return copy.deepcopy(list(self._entries.values()))
    def get(self,key):
        import copy
        return copy.deepcopy(self._entries.get(key))
    def list_enabled(self):
        return [s for s in self.list() if eligible(s)]
    def list_collectable(self):
        return [s for s in self.list() if collectable(s)]
