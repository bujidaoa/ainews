import json, tempfile, unittest
from pathlib import Path
from collector.sources import Sources
from collector.collector import Collector
from collector.model import now
from collector.storage import Storage
from collector.publisher import export
from collector.scheduler import due
from scripts.build import build

RSS=b"""<rss version="2.0"><channel><title>Test</title><item><guid>one</guid><title>Example &amp; title</title><link>https://example.com/news#fragment</link><pubDate>Sat, 05 Dec 2026 01:00:00 GMT</pubDate></item></channel></rss>"""
EMPTY=b"<rss><channel><title>Test</title></channel></rss>"
ATOM=b"""<feed xmlns="http://www.w3.org/2005/Atom"><entry><id>urn:one</id><title>Atom item</title><link href="https://example.com/atom"/><published>2026-12-05T02:00:00Z</published></entry></feed>"""
def source():
    return {"id":"test-feed","name":"Test","category":"official","homepage":"https://example.com","enabled":True,"intervalSeconds":60,"acquisition":{"adapter":"rss","endpoint":"https://example.com/feed","options":{}},"verification":{"status":"verified","checkedAt":now()},"publication":{"status":"allowed","evidence":"synthetic test fixture"}}
class TestPipeline(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.root=Path(self.tmp.name)
        self.s=source()
        (self.root/"test-feed.json").write_text(json.dumps(self.s))
        self.db=Storage(self.root/"test.sqlite3")
    def tearDown(self):
        self.db.close();self.tmp.cleanup()
    def test_pipeline(self):
        sources=Sources(self.root)
        self.assertEqual(len(sources.list_enabled()),1)
        result=Collector(lambda s:RSS).collect(self.s)
        self.assertEqual(result["status"],"success")
        self.assertEqual(result["items"][0]["url"],"https://example.com/news")
        self.assertEqual(result["items"][0]["title"],"Example & title")
        self.db.apply(result); self.db.apply(result)
        self.assertEqual(len(self.db.read_items(self.s["id"])),1)
        self.assertTrue(export(sources,self.db,self.root/"feed.json"))
        self.assertFalse(export(sources,self.db,self.root/"feed.json"))
        failure=Collector(lambda s:b"<html/>").collect(self.s)
        self.assertEqual(failure["status"],"failure")
        self.db.apply(failure)
        self.db.apply(Collector(lambda s:EMPTY).collect(self.s))
        self.assertEqual(len(self.db.read_items(self.s["id"])),1)
    def test_verify_and_disabled(self):
        self.s["enabled"]=False
        c=Collector(lambda s:RSS)
        self.assertEqual(c.collect(self.s)["error"]["code"],"SOURCE_NOT_ELIGIBLE")
        result=c.collect(self.s,"verify")
        self.assertEqual(result["status"],"success")
        with self.assertRaises(ValueError):self.db.apply(result)
    def test_atom_and_json(self):
        self.assertEqual(Collector(lambda s:ATOM).collect(self.s)["items"][0]["externalId"],"urn:one")
        self.s["acquisition"].update(adapter="json-api",options={"itemsPath":"data","mapping":{"title":"title","url":"link"}})
        r=Collector(lambda s:b'{"data":[{"title":"JSON","link":"https://example.com/json"}]}').collect(self.s)
        self.assertEqual(r["status"],"success")
        self.assertIsNone(r["items"][0]["publishedAt"])
    def test_invalid_and_due(self):
        (self.root/"bad.json").write_text("{")
        sources=Sources(self.root)
        self.assertTrue(sources.errors)
        self.assertEqual(len(sources.list_enabled()),1)
        with self.assertRaises(ValueError):export(sources,self.db,self.root/"feed.json")
        self.assertTrue(due(self.s,{}))
        self.assertFalse(due(self.s,{"lastAttemptAt":now()}))
        self.assertFalse(due(self.s,{"retryAfterAt":"2099-01-01T00:00:00Z"},True))
    def test_unknown_adapter(self):
        self.s["acquisition"]["adapter"]="missing"
        self.assertEqual(Collector().collect(self.s)["error"]["code"],"ADAPTER_NOT_FOUND")
    def test_build(self):
        root=self.root/"project"
        (root/"web").mkdir(parents=True);(root/"data").mkdir()
        (root/"web/index.html").write_text("<html></html>")
        (root/"data/feed.json").write_text('{"schemaVersion":1,"sources":[],"items":[]}')
        build(root)
        self.assertTrue((root/"dist/data/feed.json").exists())

    def test_stale_source_snapshot(self):
        sources=Sources(self.root)
        self.s["publication"]["status"]="restricted"
        (self.root/"test-feed.json").write_text(json.dumps(self.s))
        with self.assertRaises(ValueError):
            export(sources,self.db,self.root/"feed.json")
