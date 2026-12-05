import sqlite3
from datetime import datetime,timedelta,timezone

class Storage:
    def __init__(self,path):
        self.db=sqlite3.connect(path)
        self.db.row_factory=sqlite3.Row
        self.db.executescript("""
        CREATE TABLE IF NOT EXISTS items(
            id TEXT PRIMARY KEY, sourceId TEXT NOT NULL, externalId TEXT NOT NULL,
            title TEXT NOT NULL, url TEXT NOT NULL, publishedAt TEXT, observedAt TEXT NOT NULL,
            firstSeenAt TEXT NOT NULL);
        CREATE INDEX IF NOT EXISTS idx_source ON items(sourceId);
        CREATE TABLE IF NOT EXISTS states(
            sourceId TEXT PRIMARY KEY, lastAttemptAt TEXT, lastSuccessAt TEXT,
            failureCount INTEGER NOT NULL, retryAfterAt TEXT);
        """)
    def get_state(self,source_id):
        row=self.db.execute("SELECT * FROM states WHERE sourceId=?",(source_id,)).fetchone()
        return dict(row) if row else {}
    def apply(self,r):
        if r["mode"] not in ("normal","private"): raise ValueError("verify result cannot be stored")
        s=self.get_state(r["sourceId"]); success=r["status"]=="success"; when=r["finishedAt"]
        after=None
        if not success and r["error"].get("retryAfterSeconds") is not None:
            after=(datetime.fromisoformat(when.replace("Z","+00:00"))+timedelta(seconds=r["error"]["retryAfterSeconds"])).isoformat().replace("+00:00","Z")
        with self.db:
            if success:
                for i in r["items"]:
                    self.db.execute("""INSERT INTO items VALUES(:id,:sourceId,:externalId,:title,:url,:publishedAt,:observedAt,:observedAt)
                    ON CONFLICT(id) DO UPDATE SET title=excluded.title,url=excluded.url,
                    publishedAt=COALESCE(excluded.publishedAt,items.publishedAt),observedAt=excluded.observedAt""",i)
            self.db.execute("INSERT OR REPLACE INTO states VALUES(?,?,?,?,?)",(r["sourceId"],when,when if success else s.get("lastSuccessAt"),0 if success else s.get("failureCount",0)+1,after))
    def read_items(self,source_id,limit=50):
        rows=self.db.execute("""SELECT id,sourceId,title,url,publishedAt,firstSeenAt AS observedAt FROM items
        WHERE sourceId=? ORDER BY COALESCE(publishedAt,firstSeenAt) DESC,id LIMIT ?""",(source_id,limit))
        return [dict(r) for r in rows]
    def prune(self,cutoff):
        with self.db: self.db.execute("DELETE FROM items WHERE COALESCE(publishedAt,firstSeenAt) < ?",(cutoff,))
    def close(self): self.db.close()
