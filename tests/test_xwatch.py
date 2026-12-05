"""Tests for the X monitoring adapter (collector/xwatch.py).

Fixtures are minimized copies of real responses captured 2026-12-05:
FxTwitter v2 profile statuses, the X public profile page embedded timeline,
and the Syndication timeline __NEXT_DATA__ payload. No test hits the network.
"""
import json, tempfile, unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

from collector.adapters import CollectionError
from collector.collector import Collector
from collector.model import now
from collector.xwatch import (
    parse_fxtwitter, parse_profile_page, parse_syndication)

HANDLE = "AnthropicAI"


def _ts(dt):
    return int(dt.timestamp())


def _tw_date(dt):
    return dt.strftime("%a %b %d %H:%M:%S +0000 %Y")


def fx_fixture(now):
    def tw(tid, text, dt, **kw):
        d = {"id": tid, "type": "status", "text": text,
             "raw_text": {"text": text},
             "created_at": _tw_date(dt), "created_timestamp": _ts(dt),
             "replying_to": None, "reposted_by": None,
             "is_note_tweet": False,
             "author": {"screen_name": HANDLE}, "media": {"all": []}}
        d.update(kw)
        return d
    long_text = "Long note post. " + "word " * 120
    tweets = [
        tw("1001", "Original post https://example.com/a",
           now - timedelta(hours=1),
           media={"all": [{"type": "photo",
                           "url": "https://pbs.twimg.com/media/x.jpg"}]}),
        tw("1002", long_text, now - timedelta(hours=2),
           is_note_tweet=True),
        tw("1003", "A reply", now - timedelta(hours=1),
           replying_to={"screen_name": HANDLE, "status": "1001",
                        "url": "https://x.com/x/status/1001",
                        "profile_url": "https://x.com/x"}),
        tw("1004", "", now - timedelta(hours=3),
           raw_text={"text": "https://t.co/media1"},
           media={"all": [{"type": "video",
                           "url": "https://video.twimg.com/x.mp4"}]}),
        tw("1005", "Someone else post", now - timedelta(hours=1),
           author={"screen_name": "SomeoneElse"}),
        tw("1006", "Old original", now - timedelta(hours=30)),
    ]
    return json.dumps({"code": 200, "results": tweets,
                       "cursor": {}}).encode()


def _esc(inner):
    # The server embeds the timeline JSON escaped once inside a JS string.
    return inner.replace("\\", "\\\\").replace('"', '\\"')


def profile_fixture(now):
    def ms(dt):
        return int(dt.timestamp() * 1000)
    note = "Full note text. " + "word " * 100
    inner = (
        '"instructions":[{"__typename":"TimelinePinEntry","entry":'
        '{"content":{},"rest_id":"2001"}}],'
        '"entries":['
        '{"entry_id":"tweet-2001","content":{"details":{"created_at_ms":%d,'
        '"full_text":"Old pinned dots post","display_text_range":[0,20]},'
        '"edit_control":{"edit_tweet_ids":["2001"]},'
        '"media_entities2":[{"type":"video","expanded_url":'
        '"https://x.com/x/status/2001/video/1"}]}},'
        '{"entry_id":"tweet-2002","content":{"details":{"created_at_ms":%d,'
        '"full_text":"Short display text","display_text_range":[0,18]},'
        '"note_tweet":{"is_expandable":true,"note_tweet_results":'
        '{"result":{"text":"%s"}}},'
        '"edit_control":{"edit_tweet_ids":["2002"]},'
        '"details":{"created_at_ms":%d,"full_text":"Quoted post text",'
        '"display_text_range":[0,16]},'
        '"edit_control":{"edit_tweet_ids":["2999"]}}},'
        '{"entry_id":"tweet-2003","content":{"details":{"created_at_ms":%d,'
        '"full_text":"Second new post https://t.co/abc123",'
        '"display_text_range":[0,15]},'
        '"edit_control":{"edit_tweet_ids":["2003"]}}}'
        ']' % (ms(now - timedelta(days=3)), ms(now - timedelta(hours=1)),
               note, ms(now - timedelta(hours=1)),
               ms(now - timedelta(hours=2))))
    return ("<html><body><script>" + _esc(inner) +
            "</script></body></html>").encode()


def syn_fixture(now, as_html=True):
    def tw(tid, dt, **kw):
        d = {"id_str": tid, "created_at": _tw_date(dt),
             "full_text": "text " + tid, "text": "text " + tid,
             "in_reply_to_status_id_str": None, "retweeted": False,
             "entities": {}, "user": {"screen_name": HANDLE}}
        d.update(kw)
        return d
    entries = [
        {"type": "tweet", "entry_id": "tweet-3001", "sort_index": "1",
         "content": {"tweet": tw(
             "3001", now - timedelta(hours=1),
             full_text="Syn original https://t.co/s1",
             entities={"media": [{"type": "photo",
                                  "media_url_https":
                                  "https://pbs.twimg.com/media/y.jpg"}]})}},
        {"type": "tweet", "entry_id": "tweet-3002", "sort_index": "2",
         "content": {"tweet": tw(
             "3002", now - timedelta(hours=1),
             full_text="A reply", in_reply_to_status_id_str="3001")}},
        {"type": "tweet", "entry_id": "tweet-3003", "sort_index": "3",
         "content": {"tweet": tw(
             "3003", now - timedelta(hours=1),
             full_text="A repost", retweeted=True)}},
    ]
    data = {"props": {"pageProps": {"timeline": {"entries": entries},
                                    "latest_tweet_id": "3001"}},
            "page": "/timeline-profile/screen-name/[screenName]",
            "query": {"screenName": HANDLE}}
    js = json.dumps(data)
    if as_html:
        return ('<html><script id="__NEXT_DATA__" type="application/json">'
                + js + '</script></html>').encode()
    return js.encode()


def x_source():
    return {"id": "x-anthropicai", "name": "Anthropic on X",
            "category": "social", "homepage": "https://x.com/AnthropicAI",
            "enabled": True, "intervalSeconds": 300,
            "acquisition": {"adapter": "x-watch",
                            "endpoint": "https://x.com/AnthropicAI",
                            "options": {"handle": HANDLE}},
            "verification": {"status": "verified", "checkedAt": now()},
            "publication": {"status": "restricted",
                            "evidence": "test fixture"}}


class TestXWatch(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.now = datetime.now(timezone.utc)
        self.s = x_source()

    def tearDown(self):
        self.tmp.cleanup()

    def _collector(self, fetch):
        return Collector(fetch, state_dir=self.root / "state")

    def test_fxtwitter_parse(self):
        tweets = parse_fxtwitter(fx_fixture(self.now), HANDLE)
        by_id = {t["id"]: t for t in tweets}
        self.assertEqual(len(tweets), 6)
        self.assertEqual(by_id["1001"]["media"][0]["type"], "photo")
        self.assertTrue(by_id["1002"]["text"].startswith("Long note post."))
        self.assertTrue(by_id["1003"]["is_reply"])
        self.assertFalse(by_id["1003"]["is_repost"])
        self.assertEqual(by_id["1004"]["text"], "[视频]")
        self.assertTrue(by_id["1005"]["is_repost"])
        self.assertFalse(by_id["1001"]["is_reply"])
        self.assertFalse(by_id["1001"]["is_repost"])
        self.assertEqual(
            by_id["1001"]["created_ms"],
            _ts(self.now - timedelta(hours=1)) * 1000)

    def test_fxtwitter_first_run_and_dedup(self):
        fx = fx_fixture(self.now)
        c = self._collector(lambda s: fx)
        r = c.collect(self.s, "private")
        self.assertEqual(r["status"], "success")
        got = {i["externalId"] for i in r["items"]}
        # Reply, repost and the 30h-old post are all dropped on first run.
        self.assertEqual(got, {"1001", "1002", "1004"})
        self.assertEqual(
            {i["externalId"]: i["title"] for i in r["items"]}["1004"],
            "[视频]")
        seen_file = self.root / "state" / "x-seen" / "x-anthropicai.json"
        self.assertTrue(seen_file.exists())
        seen = json.loads(seen_file.read_text())["seen"]
        self.assertEqual(len(seen), 6)
        # Second run: everything already seen, nothing new.
        r2 = c.collect(self.s, "private")
        self.assertEqual(r2["status"], "success")
        self.assertEqual(r2["items"], [])

    def test_profile_page_pinned_note_and_quoted(self):
        tweets = parse_profile_page(profile_fixture(self.now), HANDLE)
        by_id = {t["id"]: t for t in tweets}
        self.assertEqual(set(by_id), {"2001", "2002", "2003"})
        self.assertTrue(by_id["2001"]["pinned"])
        self.assertFalse(by_id["2002"]["pinned"])
        # Note text wins over the short display text.
        self.assertTrue(by_id["2002"]["text"].startswith("Full note text."))
        self.assertGreater(len(by_id["2002"]["text"]), 200)
        # The quoted tweet (2999) is not a timeline entry.
        self.assertNotIn("2999", by_id)
        c = self._collector(lambda s: profile_fixture(self.now))
        r = c.collect(self.s, "private")
        self.assertEqual(r["status"], "success")
        got = {i["externalId"] for i in r["items"]}
        # Pinned old post is never emitted; the t.co link is stripped.
        self.assertEqual(got, {"2002", "2003"})
        titles = {i["externalId"]: i["title"] for i in r["items"]}
        self.assertEqual(titles["2003"], "Second new post")
        self.assertTrue(titles["2002"].startswith("Full note text."))

    def test_syndication_parse(self):
        tweets = parse_syndication(syn_fixture(self.now), HANDLE)
        by_id = {t["id"]: t for t in tweets}
        self.assertEqual(set(by_id), {"3001", "3002", "3003"})
        self.assertTrue(by_id["3002"]["is_reply"])
        self.assertTrue(by_id["3003"]["is_repost"])
        self.assertEqual(by_id["3001"]["media"][0]["type"], "photo")
        c = self._collector(lambda s: syn_fixture(self.now))
        r = c.collect(self.s, "private")
        self.assertEqual(r["status"], "success")
        self.assertEqual([i["externalId"] for i in r["items"]], ["3001"])
        self.assertEqual(r["items"][0]["title"], "Syn original")
        # Plain JSON (no __NEXT_DATA__ wrapper) parses the same way.
        plain = parse_syndication(syn_fixture(self.now, as_html=False),
                                  HANDLE)
        self.assertEqual({t["id"] for t in plain},
                         {"3001", "3002", "3003"})
        self.assertFalse(
            [t for t in plain if t["id"] == "3001"][0]["is_reply"])

    def test_fallback_fxtwitter_404_to_profile(self):
        profile = profile_fixture(self.now)

        def fetch(source):
            url = source["acquisition"]["endpoint"]
            if "fxtwitter" in url:
                raise CollectionError("HTTP_ERROR", "HTTP 404")
            return profile
        c = self._collector(fetch)
        r = c.collect(self.s, "private")
        self.assertEqual(r["status"], "success")
        self.assertEqual({i["externalId"] for i in r["items"]},
                         {"2002", "2003"})

    def test_all_tiers_fail_is_loud(self):
        def fetch(source):
            raise CollectionError("HTTP_ERROR", "HTTP 429",
                                  retryable=True, retry_after=60)
        c = self._collector(fetch)
        r = c.collect(self.s, "private")
        self.assertEqual(r["status"], "failure")
        self.assertEqual(r["error"]["code"], "HTTP_ERROR")
        self.assertEqual(r["error"]["retryAfterSeconds"], 60)

    def test_zero_tweets_is_failure_not_silent_empty(self):
        empty = json.dumps({"code": 200, "results": [],
                            "cursor": {}}).encode()
        c = self._collector(lambda s: empty)
        r = c.collect(self.s, "private")
        self.assertEqual(r["status"], "failure")
        self.assertEqual(r["error"]["code"], "PARSE_ERROR")

    def test_corrupt_seen_state_starts_fresh(self):
        seen_dir = self.root / "state" / "x-seen"
        seen_dir.mkdir(parents=True)
        (seen_dir / "x-anthropicai.json").write_text("{broken")
        c = self._collector(lambda s: fx_fixture(self.now))
        r = c.collect(self.s, "private")
        self.assertEqual(r["status"], "success")
        self.assertEqual(len(r["items"]), 3)

    def test_verify_mode_does_not_persist_seen(self):
        c = self._collector(lambda s: fx_fixture(self.now))
        r = c.collect(self.s, "verify")
        self.assertEqual(r["status"], "success")
        self.assertEqual(len(r["items"]), 3)
        self.assertFalse((self.root / "state").exists())

    def test_validate_options(self):
        from collector.xwatch import XWatch
        bad = dict(self.s)
        bad["acquisition"] = {"adapter": "x-watch",
                              "endpoint": "https://x.com/AnthropicAI",
                              "options": {"handle": "bad handle!"}}
        with self.assertRaises(CollectionError):
            XWatch().validate_options(bad)
        bad2 = dict(self.s)
        bad2["acquisition"] = {"adapter": "x-watch",
                               "endpoint": "https://x.com/SomeoneElse",
                               "options": {"handle": HANDLE}}
        with self.assertRaises(CollectionError):
            XWatch().validate_options(bad2)
        XWatch().validate_options(self.s)


if __name__ == "__main__":
    unittest.main()
