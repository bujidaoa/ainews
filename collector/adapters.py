import gzip, http.client, json, os, re, socket, time
from urllib.request import Request,urlopen
from urllib.error import HTTPError,URLError
from urllib.parse import urljoin
from xml.etree import ElementTree as ET
from .model import news,now
from .sources import is_url

MAX_RESPONSE_BYTES=8*1024*1024

class CollectionError(Exception):
    def __init__(self,code,message,retryable=False,retry_after=None):
        super().__init__(message)
        self.code=code;self.retryable=retryable;self.retry_after=retry_after

def request(source):
    last=None
    for attempt in range(3):
        try: return _request_once(source)
        except CollectionError as e:
            if e.code in ("NETWORK_ERROR","TIMEOUT") and attempt<2:
                last=e; time.sleep(1+attempt); continue
            raise
    raise last

def _request_once(source):
    a=source["acquisition"]; opts=a.get("options",{})
    headers={"User-Agent":"AINews/0.1 (public technology feed aggregator)","Accept":"application/rss+xml, application/atom+xml, application/json, text/xml, */*","Accept-Encoding":"gzip"}
    acc=opts.get("accept")
    if isinstance(acc,str) and acc.strip() and "\n" not in acc and "\r" not in acc:
        headers["Accept"]=acc.strip()
    ua=opts.get("userAgent")
    if isinstance(ua,str) and ua.strip() and "\n" not in ua and "\r" not in ua:
        headers["User-Agent"]=ua.strip()
    ref=opts.get("credentialRef")
    if ref is not None:
        if not isinstance(ref,str) or not re.fullmatch(r"[A-Z][A-Z0-9_]*",ref) or not os.environ.get(ref): raise CollectionError("INVALID_CONFIG","credential unavailable")
        if not a["endpoint"].startswith("https://"): raise CollectionError("INVALID_CONFIG","credentials require HTTPS")
        headers["Authorization"]="Bearer "+os.environ[ref]
    # Do not forward authentication to a redirected host.
    from urllib.request import build_opener,HTTPRedirectHandler
    from urllib.parse import urlsplit
    class Redirect(HTTPRedirectHandler):
        def redirect_request(self,req,fp,code,msg,headers,newurl):
            if not is_url(newurl): raise CollectionError("HTTP_ERROR","invalid redirect")
            if ref and (urlsplit(req.full_url).netloc!=urlsplit(newurl).netloc or urlsplit(newurl).scheme!="https"): raise CollectionError("HTTP_ERROR","authenticated cross-host redirect blocked")
            return super().redirect_request(req,fp,code,msg,headers,newurl)
    # Some public list APIs are POST-only (e.g. Tencent Hunyuan blog,
    # Huawei news center): options.method="POST" with options.body as a
    # dict (sent as JSON) or a raw string.
    method=opts.get("method")
    body=opts.get("body")
    data=None
    if method is not None and method!="GET":
        if method!="POST": raise CollectionError("INVALID_CONFIG","unsupported method")
        if isinstance(body,dict):
            data=json.dumps(body).encode()
            headers["Content-Type"]="application/json"
        elif isinstance(body,str):
            data=body.encode()
        elif body is None:
            data=b""
        else: raise CollectionError("INVALID_CONFIG","invalid body")
    deadline=time.monotonic()+25
    try:
        with build_opener(Redirect()).open(Request(a["endpoint"],data=data,headers=headers,method=method or "GET"),timeout=15) as r:
            encoding=(r.headers.get("Content-Encoding") or "").lower()
            chunks=[];size=0
            while True:
                if time.monotonic()>deadline: raise CollectionError("TIMEOUT","request deadline exceeded",True)
                part=r.read(65536)
                if not part: break
                size+=len(part)
                if size>MAX_RESPONSE_BYTES: raise CollectionError("INVALID_DATA","response exceeds limit")
                chunks.append(part)
            raw=b"".join(chunks)
            if "gzip" in encoding:
                try: raw=gzip.decompress(raw)
                except (OSError,EOFError,ValueError): raise CollectionError("PARSE_ERROR","invalid gzip response") from None
                if len(raw)>MAX_RESPONSE_BYTES: raise CollectionError("INVALID_DATA","response exceeds limit")
            return raw
    except HTTPError as e:
        if e.code==429:
            raw=e.headers.get("Retry-After","")
            from .model import timestamp
            from datetime import datetime,timezone
            date=timestamp(raw)
            seconds=int(raw) if raw.isdigit() else (max(0,int((datetime.fromisoformat(date.replace("Z","+00:00"))-datetime.now(timezone.utc)).total_seconds())) if date else None)
            raise CollectionError("RATE_LIMITED","HTTP 429",True,seconds) from None
        raise CollectionError("HTTP_ERROR",f"HTTP {e.code}",500<=e.code<600) from None
    except (TimeoutError,socket.timeout):
        raise CollectionError("TIMEOUT","network timeout",True) from None
    except URLError:
        raise CollectionError("NETWORK_ERROR","network request failed",True) from None
    except http.client.HTTPException:
        raise CollectionError("NETWORK_ERROR","network request failed",True) from None

def tag(e): return e.tag.rsplit("}",1)[-1]
def children(e,name): return [x for x in e if tag(x)==name]
def value(e,*names):
    for n in names:
        found=children(e,n)
        if found:
            return "".join(found[0].itertext()).strip()
    return None

def make_items(source, rows):
    result=[]; warnings=[]; observed=now()
    for index,(title,url,ext,date) in enumerate(rows):
        try:
            result.append(news(source["id"],title,urljoin(source["acquisition"]["endpoint"],url) if url else None,ext,date,observed))
        except (TypeError,ValueError):
            warnings.append(f"invalid item {index}")
    if rows and not result: raise CollectionError("INVALID_DATA","no valid items in nonempty response")
    return result,warnings[:20]

class RSS:
    id="rss"
    def validate_options(self,source):
        pat=source["acquisition"].get("options",{}).get("excludeTitlePattern")
        if pat is not None:
            try: re.compile(pat)
            except re.error: raise CollectionError("INVALID_CONFIG","invalid excludeTitlePattern") from None
    def fetch(self,source,fetch):
        raw=fetch(source)
        if re.search(br"<!\s*(DOCTYPE|ENTITY)",raw,re.I): raise CollectionError("PARSE_ERROR","XML declarations disallowed")
        try: root=ET.fromstring(raw)
        except ET.ParseError:
            try: root=ET.fromstring(raw.decode("utf-8",errors="replace"))
            except ET.ParseError: raise CollectionError("PARSE_ERROR","invalid XML") from None
        if tag(root)=="rss":
            channels=children(root,"channel")
            if len(channels)!=1: raise CollectionError("PARSE_ERROR","missing RSS channel")
            entries=children(channels[0],"item")
        elif tag(root)=="feed": entries=children(root,"entry")
        elif tag(root)=="RDF": entries=children(root,"item")
        else: raise CollectionError("PARSE_ERROR","not a feed")
        rows=[]
        pat=source["acquisition"].get("options",{}).get("excludeTitlePattern")
        rx=re.compile(pat) if pat else None
        for e in entries:
            links=children(e,"link")
            link=next((x.get("href") or (x.text or "").strip() for x in links if x.get("rel","alternate")=="alternate" and (x.get("href") or (x.text or "").strip())),None)
            title=value(e,"title")
            if rx and title and rx.search(title): continue
            rows.append((title,link,value(e,"guid","id"),value(e,"pubDate","published","updated","date")))
        return make_items(source,rows)

def field(obj,path):
    if path=="": return obj
    for part in path.split("."):
        if not isinstance(obj,dict): return None
        obj=obj.get(part)
    return obj

def render_url(template,entry):
    missing=False
    def repl(match):
        nonlocal missing
        v=field(entry,match.group(1))
        if v is None or (isinstance(v,str) and not v.strip()): missing=True; return ""
        return str(v).strip()
    url=re.sub(r"\{([A-Za-z0-9_.]+)\}",repl,template)
    return url if not missing else None

class JSONAPI:
    id="json-api"
    def validate_options(self,source):
        o=source["acquisition"].get("options",{})
        m=o.get("mapping",{})
        t=o.get("urlTemplate")
        if t is not None and (not isinstance(t,str) or not t.startswith("https://") or "{" not in t): raise CollectionError("INVALID_CONFIG","invalid urlTemplate")
        if not isinstance(m,dict) or not isinstance(m.get("title"),str) or not m["title"] or (t is None and (not isinstance(m.get("url"),str) or not m["url"])) or not isinstance(o.get("itemsPath",""),str) or any(k in m and not isinstance(m[k],str) for k in ("url","externalId","publishedAt")): raise CollectionError("INVALID_CONFIG","invalid JSON mapping")
        fmt=o.get("dateFormat")
        if fmt is not None and not isinstance(fmt,str): raise CollectionError("INVALID_CONFIG","invalid dateFormat")
        tz=o.get("dateTimezone")
        if tz is not None and (not isinstance(tz,str) or not re.fullmatch(r"[+-]\d{2}:\d{2}",tz)): raise CollectionError("INVALID_CONFIG","invalid dateTimezone")
        if o.get("method") not in (None,"GET","POST"): raise CollectionError("INVALID_CONFIG","unsupported method")
        if o.get("body") is not None and not isinstance(o["body"],(dict,str)): raise CollectionError("INVALID_CONFIG","invalid body")
    @staticmethod
    def format_date(value,options):
        # String publishedAt values in a non-ISO layout, e.g. "2026/12/04 23:47":
        # parse with strptime, attach the configured fixed offset, emit UTC ISO.
        # Without a format, or when parsing fails, the value passes through
        # unchanged and model.timestamp decides.
        fmt=options.get("dateFormat")
        if not fmt or not isinstance(value,str): return value
        from datetime import datetime,timezone,timedelta
        try: d=datetime.strptime(value.strip(),fmt)
        except (ValueError,TypeError): return None
        tz=options.get("dateTimezone")
        if tz:
            try:
                sign=1 if tz[0]=="+" else -1
                hh,mm=tz[1:].split(":")
                d=d.replace(tzinfo=timezone(sign*timedelta(hours=int(hh),minutes=int(mm))))
            except (ValueError,IndexError): return None
        if d.tzinfo is None: return None
        return d.astimezone(timezone.utc).isoformat(timespec="seconds").replace("+00:00","Z")
    def fetch(self,source,fetch):
        o=source["acquisition"].get("options",{}); m=o["mapping"]
        template=o.get("urlTemplate")
        try: data=json.loads(fetch(source))
        except (ValueError,UnicodeError): raise CollectionError("PARSE_ERROR","invalid JSON") from None
        entries=field(data,o.get("itemsPath",""))
        if not isinstance(entries,list): raise CollectionError("PARSE_ERROR","JSON items not a list")
        rows=[]
        for e in entries:
            url=render_url(template,e) if template else (field(e,m["url"]) if "url" in m else None)
            rows.append((field(e,m["title"]) if "title" in m else None,url,field(e,m["externalId"]) if "externalId" in m else None,self.format_date(field(e,m["publishedAt"]),o) if "publishedAt" in m else None))
        return make_items(source,rows)
