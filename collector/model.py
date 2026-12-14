import hashlib, re
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from urllib.parse import urlsplit,urlunsplit
from .sources import is_url

def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00","Z")
def timestamp(value):
    if isinstance(value,bool): return None
    if isinstance(value,(int,float)):
        # Numeric epoch: seconds normally, but some JSON APIs send int
        # milliseconds (13 digits, e.g. ByteDance Seed PublishDate).
        # Anything past year 2100 in seconds is read as milliseconds.
        if value>4102444800: value=value/1000
        try: d=datetime.fromtimestamp(value,tz=timezone.utc)
        except (ValueError,OverflowError,OSError): return None
        return d.astimezone(timezone.utc).isoformat(timespec="seconds").replace("+00:00","Z")
    if not isinstance(value,str) or not value.strip(): return None
    # JSON APIs often send unix time as a digit string ("1796468098").
    # 10 digits = seconds, 13 digits = milliseconds; anything shorter
    # could be a plain date (e.g. 20261205) and must not be misread.
    s=value.strip()
    if re.fullmatch(r"\d{10}(\.\d+)?",s) or re.fullmatch(r"\d{13}",s):
        try:
            n=float(s)
            if len(s.split(".")[0])==13: n/=1000
            d=datetime.fromtimestamp(n,tz=timezone.utc)
        except (ValueError,OverflowError,OSError): return None
        return d.astimezone(timezone.utc).isoformat(timespec="seconds").replace("+00:00","Z")
    try:
        try: d=datetime.fromisoformat(value.replace("Z","+00:00"))
        except ValueError: d=parsedate_to_datetime(value)
        if d.tzinfo is None: return None
        return d.astimezone(timezone.utc).isoformat(timespec="seconds").replace("+00:00","Z")
    except (ValueError,TypeError,OverflowError): return None

def normalize_url(url):
    if not is_url(url): raise ValueError("invalid url")
    p=urlsplit(url)
    host=p.hostname.lower()
    if ":" in host: host="["+host+"]"
    port=p.port
    if port and not ((p.scheme=="https" and port==443) or (p.scheme=="http" and port==80)): host+=":"+str(port)
    return urlunsplit((p.scheme.lower(),host,p.path or "/",p.query,""))

def news(source_id,title,url,external_id=None,published=None,observed=None):
    if not isinstance(title,str) or not title.strip(): raise ValueError("missing title")
    url=normalize_url(url)
    ext=str(external_id).strip() if external_id is not None else ""
    ext=ext or url
    if observed is not None and timestamp(observed)!=observed: raise ValueError("invalid observedAt")
    return {"id":hashlib.sha256((source_id+"\n"+ext).encode()).hexdigest(),"sourceId":source_id,"externalId":ext,"title":re.sub(r"\s+"," ",title).strip(),"url":url,"publishedAt":timestamp(published),"observedAt":observed or now()}
