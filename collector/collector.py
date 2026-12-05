from .sources import eligible, collectable
from .model import now
from .adapters import RSS, JSONAPI, CollectionError, request
from .htmladapters import HtmlList, HtmlEmbeddedJson, NpmPackage, ClsTelegraph, LiveBench
from .xwatch import XWatch

class Collector:
    def __init__(self,fetch=request,state_dir=None):
        self.adapters={a.id:a for a in (RSS(),JSONAPI(),XWatch(),HtmlList(),HtmlEmbeddedJson(),NpmPackage(),ClsTelegraph(),LiveBench())}
        self.fetch=fetch
        self.state_dir=state_dir
    def supports(self,adapter_id): return adapter_id in self.adapters
    def register(self,adapter):
        if adapter.id in self.adapters: raise ValueError("duplicate adapter")
        self.adapters[adapter.id]=adapter
    def collect(self,source,mode="normal"):
        base={"sourceId":source["id"],"mode":mode,"startedAt":now()}
        try:
            if mode not in ("normal","verify","private"): raise CollectionError("INVALID_CONFIG","invalid mode")
            if mode=="normal" and not eligible(source): raise CollectionError("SOURCE_NOT_ELIGIBLE","source disabled or not cleared")
            if mode=="private" and not collectable(source): raise CollectionError("SOURCE_NOT_ELIGIBLE","source disabled or not verified")
            a=self.adapters.get(source["acquisition"]["adapter"])
            if a is None: raise CollectionError("ADAPTER_NOT_FOUND","adapter not registered")
            a.validate_options(source)
            if mode!="verify" and getattr(a,"needs_state",False):
                source=dict(source)
                source["_state_dir"]=self.state_dir
            items,warnings=a.fetch(source,self.fetch)
            from .model import news
            for i in items:
                if i.get("sourceId")!=source["id"] or news(i["sourceId"],i["title"],i["url"],i["externalId"],i["publishedAt"],i["observedAt"])!=i:
                    raise CollectionError("INVALID_DATA","invalid normalized item")
            return {**base,"finishedAt":now(),"status":"success","items":items,"warnings":warnings}
        except CollectionError as e:
            error={"code":e.code,"message":str(e),"retryable":e.retryable}
            if e.retry_after is not None: error["retryAfterSeconds"]=e.retry_after
        except Exception:
            error={"code":"INTERNAL_ERROR","message":"unexpected adapter error","retryable":False}
        return {**base,"finishedAt":now(),"status":"failure","error":error}
