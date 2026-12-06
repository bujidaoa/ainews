import json, unittest
from collector.collector import Collector
from collector.model import now
from collector.htmladapters import HtmlList

def source(adapter, endpoint, options=None):
    return {"id": "test-feed", "name": "Test", "category": "official",
            "homepage": "https://example.com", "enabled": True, "intervalSeconds": 60,
            "acquisition": {"adapter": adapter, "endpoint": endpoint, "options": options or {}},
            "verification": {"status": "verified", "checkedAt": now()},
            "publication": {"status": "allowed", "evidence": "synthetic test fixture"}}

def fetch_fixture(raw):
    def fetch(source):
        return raw
    return fetch

LMSYS = b"""<html><body><script>{\"posts\":[
{\"slug\":\"2026-12-04-sglang-v1\",\"title\":\"Announcing SGLang v1.0\",\"author\":\"SGLang Team\",\"authorHtml\":\"SGLang Team\",\"date\":\"December 4, 2026\",\"previewImg\":\"/images/blog/sglang-v1/cover.png\"},
{\"slug\":\"2026-12-02-arena-report\",\"title\":\"Chatbot Arena 2026 Report\",\"author\":\"LMSYS\",\"authorHtml\":\"LMSYS\",\"date\":\"December 2, 2026\",\"previewImg\":\"/images/x.png\"},
{\"slug\":\"2026-12-04-sglang-v1\",\"title\":\"Announcing SGLang v1.0\",\"author\":\"SGLang Team\",\"authorHtml\":\"SGLang Team\",\"date\":\"December 4, 2026\",\"previewImg\":\"/images/blog/sglang-v1/cover.png\"}
]}</script></body></html>"""

# Live lmsys.org double-escapes the payload: \\"slug\\":\\"2026-...\\"
LMSYS_ESCAPED = b"""<html><body><script>{\\"posts\\":[{\\"slug\\":\\"2026-12-04-sglang-v1\\",\\"title\\":\\"Announcing SGLang v1.0\\",\\"author\\":\\"SGLang Team\\",\\"date\\":\\"December 4, 2026\\"}]}</script></body></html>"""

ANDONLABS = b"""<html><body>
<nav><ul><li><a href=\"/evals/mmm-bench\" class=\"group inline-flex items-center gap-2\"><span class=\"transition-opacity\">MMM-Bench</span></a></li>
<li><a href=\"/evals/drone-bench\" class=\"group inline-flex items-center gap-2\"><span class=\"transition-opacity\">Drone-Bench</span></a></li></ul></nav>
<section><h4 class=\"type-title\">Andon Market</h4><p>Not an eval; a title leak trap for the parser.</p></section>
<section><h3>Evals</h3><div class=\"grid\">
<a href=\"/evals/mmm-bench\" class=\"flex items-center gap-5\"><img src=\"/images/evals/mmm-bench/card.webp\" alt=\"MMM-Bench\"/><div><h4 class=\"type-title\">MMM-Bench</h4><p>Can AI agents build profitable businesses?</p></div></a>
<a href=\"/evals/vending-bench-2\" class=\"flex items-center gap-5\"><img src=\"/images/evals/vending-bench-2/bg.webp\" alt=\"Vending-Bench\"/><div><h4 class=\"type-title\">Vending-Bench</h4><p>Can AI agents run vending machine businesses?</p></div></a>
</div></section></body></html>"""

class TestBatch4Profiles(unittest.TestCase):
    def test_lmsys_embedded_posts_json(self):
        items, _ = HtmlList().fetch(
            source("html-list", "https://www.lmsys.org/blog/", {"profile": "lmsys"}),
            fetch_fixture(LMSYS))
        self.assertEqual(len(items), 2)  # duplicate slug deduped
        self.assertEqual(items[0]["title"], "Announcing SGLang v1.0")
        self.assertEqual(items[0]["url"], "https://www.lmsys.org/blog/2026-12-04-sglang-v1")
        self.assertEqual(items[0]["publishedAt"], "2026-12-04T00:00:00Z")
        self.assertEqual(items[1]["title"], "Chatbot Arena 2026 Report")
        self.assertEqual(items[1]["publishedAt"], "2026-12-02T00:00:00Z")

    def test_lmsys_double_escaped_live_payload(self):
        items, _ = HtmlList().fetch(
            source("html-list", "https://www.lmsys.org/blog/", {"profile": "lmsys"}),
            fetch_fixture(LMSYS_ESCAPED))
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]["title"], "Announcing SGLang v1.0")
        self.assertEqual(items[0]["url"], "https://www.lmsys.org/blog/2026-12-04-sglang-v1")
        self.assertEqual(items[0]["publishedAt"], "2026-12-04T00:00:00Z")

    def test_andonlabs_eval_cards_and_menu(self):
        items, _ = HtmlList().fetch(
            source("html-list", "https://andonlabs.com/", {"profile": "andonlabs"}),
            fetch_fixture(ANDONLABS))
        self.assertEqual(len(items), 3)  # mmm-bench (card+menu deduped), vending-bench-2, drone-bench (menu only)
        titles = {i["title"] for i in items}
        self.assertEqual(titles, {"MMM-Bench", "Vending-Bench", "Drone-Bench"})
        urls = {i["url"] for i in items}
        self.assertIn("https://andonlabs.com/evals/mmm-bench", urls)
        self.assertTrue(all(i["publishedAt"] is None for i in items))

    def test_unknown_profile_rejected(self):
        with self.assertRaises(Exception):
            HtmlList().validate_options(
                source("html-list", "https://example.com", {"profile": "nope"}))

if __name__ == "__main__":
    unittest.main()
