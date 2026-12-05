import time,logging,subprocess
from datetime import datetime,timezone,timedelta
from .model import now
from .publisher import export,sync

log=logging.getLogger("ainews")
def dt(value): return datetime.fromisoformat(value.replace("Z","+00:00"))
def due(source,state,force=False):
    current=datetime.now(timezone.utc)
    if state.get("retryAfterAt") and dt(state["retryAfterAt"])>current: return False
    return force or not state.get("lastAttemptAt") or dt(state["lastAttemptAt"])+timedelta(seconds=source["intervalSeconds"])<=current

class Scheduler:
    def __init__(self,sources,collector,storage,snapshot,publish_repo=None,private=False):
        self.sources=sources;self.collector=collector;self.storage=storage;self.snapshot=snapshot;self.publish_repo=publish_repo
        self.private=private
        self.last_publish=None
    def run_once(self,force=False):
        # Private mode collects verified sources regardless of publication
        # status, writes the local snapshot for the owner to copy home,
        # and never performs a git publication (sync).
        if self.private:
            sources=self.sources.list_collectable()
        else:
            sources=self.sources.list_enabled()
        for s in sources:
            if not due(s,self.storage.get_state(s["id"]),force): continue
            r=self.collector.collect(s,"private" if self.private else "normal")
            self.storage.apply(r)
            log.info("%s %s %s",s["id"],r["status"],len(r["items"]) if r["status"]=="success" else r["error"]["code"])
        self.storage.prune((datetime.now(timezone.utc)-timedelta(days=30)).isoformat(timespec="seconds").replace("+00:00","Z"))
        if self.private:
            try:
                export(self.sources,self.storage,self.snapshot,private=True)
            except (OSError,ValueError,RuntimeError) as e:
                log.error("local snapshot failed: %s",type(e).__name__)
            return
        if self.last_publish is None or time.monotonic()-self.last_publish>=1800 or force:
            try:
                if not self.sources.list_enabled(): log.warning("no eligible sources; publication skipped"); return
                export(self.sources,self.storage,self.snapshot)
                if self.publish_repo: sync(self.publish_repo,self.sources,self.snapshot)
                self.last_publish=time.monotonic()
            except (OSError,ValueError,RuntimeError,TimeoutError,subprocess.TimeoutExpired) as e:
                log.error("publication failed: %s",type(e).__name__)
    def run_loop(self):
        while True:
            self.run_once()
            time.sleep(60)
