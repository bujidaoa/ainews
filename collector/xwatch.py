"""X account monitoring adapter (free paths only, no credentials, no paid API).

Three tiers, tried in order until one returns usable tweets:
  1. FxTwitter user timeline: https://api.fxtwitter.com/2/profile/{handle}/statuses?count=20
  2. X public profile page: https://x.com/{handle} (embedded timeline data,
     same approach as FreshRSS X Profiles: ~5 latest original posts + pinned)
  3. X Syndication timeline: https://syndication.twitter.com/srv/timeline-profile/screen-name/{handle}
     (now served as a Next.js page; tweets live in its __NEXT_DATA__ JSON)

Only original posts are emitted: replies and reposts are filtered out.
Pinned posts are identified and never emitted as new posts (a pinned post
sits at the top of every fetch; without this it would look like the latest
post forever). Long posts keep their full text (FxTwitter `text`, the
profile page `note_tweet` text, Syndication `full_text`).

Dedup and first-run window: seen tweet IDs are persisted per account in
`<state-dir>/x-seen/<source-id>.json` (newest first, capped at 1000). The
first run for an account emits only posts from the last 24 hours and records
every fetched ID as seen; later runs emit only previously unseen posts.

A tier that returns HTTP 200 but zero usable tweets is treated as a failure
and the adapter falls through to the next tier; if every tier fails the
collection fails loudly (never silently empty), so a dead parser or a
rate limit shows up in the scheduler log and in the per-source failure
count instead of an empty snapshot.
"""
import json, logging, re
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path

from .adapters import CollectionError, make_items
from .model import timestamp, now as now_iso

log = logging.getLogger("ainews")

BROWSER_UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
              "(KHTML, like Gecko) Chrome/120.0 Safari/537.36")
SEEN_LIMIT = 1000
FIRST_RUN_WINDOW = timedelta(hours=24)
HANDLE_RE = re.compile(r"^[A-Za-z0-9_]{1,15}$")


def _ms_from_string(value):
    """Twitter date string / ISO string / epoch seconds -> epoch ms, or None."""
    if isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        try:
            return int(value * 1000)
        except (ValueError, OverflowError):
            return None
    if not isinstance(value, str) or not value.strip():
        return None
    try:
        d = parsedate_to_datetime(value)
    except (ValueError, TypeError, OverflowError):
        d = None
    if d is None:
        iso = timestamp(value)
        if iso is None:
            return None
        d = datetime.fromisoformat(iso.replace("Z", "+00:00"))
    if d.tzinfo is None:
        return None
    return int(d.timestamp() * 1000)


def _balanced_json(text, start):
    """Return the balanced {...} or [...] substring starting at `start`.

    Braces inside JSON strings do not count. Returns None when the value
    never closes.
    """
    if start < 0 or start >= len(text) or text[start] not in "{[":
        return None
    stack = []
    pairs = {"{": "}", "[": "]"}
    in_str = False
    esc = False
    for i in range(start, len(text)):
        c = text[i]
        if in_str:
            if esc:
                esc = False
            elif c == "\\":
                esc = True
            elif c == '"':
                in_str = False
            continue
        if c == '"':
            in_str = True
        elif c in pairs:
            stack.append(pairs[c])
        elif c in ("}", "]"):
            if not stack or stack[-1] != c:
                return None
            stack.pop()
            if not stack:
                return text[start:i + 1]
    return None


def _tweet(tid, text, created_ms, is_reply=False, is_repost=False,
           pinned=False, media=None):
    return {"id": str(tid), "text": text or "",
            "created_ms": created_ms if isinstance(created_ms, int) else None,
            "is_reply": bool(is_reply), "is_repost": bool(is_repost),
            "pinned": bool(pinned), "media": media or []}


def _clean_text(text, media):
    """Drop t.co short links (media links, not content) and fall back to a
    media placeholder for media-only posts. Returns "" when nothing is left.
    """
    text = re.sub(r"https?://t\.co/\w+", "", text or "").strip()
    if text:
        return text
    if any(m["type"] == "video" for m in media):
        return "[视频]"
    if media:
        return "[图片]"
    return ""


def _media_from_fx(entry):
    media = []
    for item in ((entry.get("media") or {}).get("all") or []):
        if isinstance(item, dict) and item.get("url"):
            media.append({"type": item.get("type") or "photo",
                          "url": item["url"]})
    return media


def parse_fxtwitter(raw, handle):
    try:
        data = json.loads(raw)
    except (ValueError, UnicodeError):
        raise CollectionError("PARSE_ERROR", "fxtwitter: invalid JSON") from None
    if (not isinstance(data, dict) or data.get("code") != 200
            or not isinstance(data.get("results"), list)):
        raise CollectionError("PARSE_ERROR",
                              "fxtwitter: unexpected response shape") from None
    tweets = []
    for e in data["results"]:
        if not isinstance(e, dict) or not e.get("id"):
            continue
        text = e.get("text") or ""
        if not text.strip():
            text = ((e.get("raw_text") or {}).get("text") or "")
        media = _media_from_fx(e)
        text = _clean_text(text, media)
        if not text:
            continue
        author = ((e.get("author") or {}).get("screen_name") or "")
        created_ms = None
        ts = e.get("created_timestamp")
        if isinstance(ts, (int, float)):
            created_ms = int(ts * 1000)
        if created_ms is None:
            created_ms = _ms_from_string(e.get("created_at"))
        tweets.append(_tweet(
            e["id"], text, created_ms,
            is_reply=e.get("replying_to") is not None,
            # A retweet in this timeline carries the original author.
            is_repost=(e.get("reposted_by") is not None
                       or (author and author.lower() != handle.lower())),
            media=media))
    return tweets


def _syndication_entries(data):
    if not isinstance(data, dict):
        return None
    props = data.get("props")
    if not isinstance(props, dict):
        return None
    page = props.get("pageProps")
    if not isinstance(page, dict):
        return None
    timeline = page.get("timeline")
    if not isinstance(timeline, dict):
        return None
    entries = timeline.get("entries")
    return entries if isinstance(entries, list) else None


def parse_syndication(raw, handle):
    text = raw.decode("utf-8", errors="replace") if isinstance(raw, bytes) else raw
    data = None
    try:
        data = json.loads(text)
    except ValueError:
        m = re.search(
            r'<script id="__NEXT_DATA__" type="application/json">(.*?)</script>',
            text, re.S)
        if m:
            try:
                data = json.loads(m.group(1))
            except ValueError:
                data = None
    entries = _syndication_entries(data)
    if entries is None:
        raise CollectionError(
            "PARSE_ERROR", "syndication: no timeline entries found") from None
    tweets = []
    for e in entries:
        if not isinstance(e, dict) or e.get("type") != "tweet":
            continue
        t = ((e.get("content") or {}).get("tweet") or {})
        tid = t.get("id_str")
        if not tid:
            continue
        text = t.get("full_text") or t.get("text") or ""
        media = []
        for item in ((t.get("entities") or {}).get("media") or []):
            if not isinstance(item, dict):
                continue
            url = item.get("media_url_https") or item.get("expanded_url")
            if not url:
                continue
            mtype = item.get("type")
            if not mtype:
                mtype = "video" if item.get("video_info") else "photo"
            media.append({"type": mtype, "url": url})
        text = _clean_text(text, media)
        if not text:
            continue
        author = ((t.get("user") or {}).get("screen_name") or "")
        tweets.append(_tweet(
            tid, text, _ms_from_string(t.get("created_at")),
            is_reply=bool(t.get("in_reply_to_status_id_str")),
            # A retweet carries the original author and/or a
            # retweeted_status payload.
            is_repost=(bool(t.get("retweeted"))
                       or isinstance(t.get("retweeted_status"), dict)
                       or (author and author.lower() != handle.lower())),
            media=media))
    return tweets


def _unescape_page(text):
    # The embedded timeline JSON is escaped once inside a JS string, the
    # same recipe the x_thread helper uses to decode JSON strings.
    return text.replace('\\"', '"').replace('\\\\', '\\')


def parse_profile_page(raw, handle):
    text = raw.decode("utf-8", errors="replace") if isinstance(raw, bytes) else raw
    un = _unescape_page(text)
    entry_ids = re.findall(r'"entry_id":"tweet-(\d+)"', un)
    if not entry_ids:
        raise CollectionError(
            "PARSE_ERROR",
            "profile page: no timeline entries (format drift or unknown "
            "handle)") from None
    pinned_id = None
    pin_at = un.find("TimelinePinEntry")
    if pin_at >= 0:
        m = re.search(r'"rest_id":"(\d+)"', un[pin_at:pin_at + 6000])
        if m:
            pinned_id = m.group(1)
    tweets = []
    for tid in dict.fromkeys(entry_ids):
        pos = un.find(f'"edit_tweet_ids":["{tid}"]')
        if pos < 0:
            continue
        det_at = un.rfind('"details":', 0, pos)
        if det_at < 0:
            continue
        brace = un.find("{", det_at + len('"details":'))
        det = None
        obj = _balanced_json(un, brace) if brace >= 0 else None
        if obj is not None:
            try:
                det = json.loads(obj)
            except ValueError:
                det = None
        if not isinstance(det, dict):
            continue
        created_ms = det.get("created_at_ms")
        full = det.get("full_text") or ""
        nxt = un.find('"details":', det_at + 10)
        window = un[det_at:nxt if nxt > 0 else det_at + 15000]
        note = None
        npos = window.find('"note_tweet":')
        if npos >= 0:
            nb = window.find("{", npos + len('"note_tweet":'))
            nobj = _balanced_json(window, nb) if nb >= 0 else None
            if nobj is not None:
                try:
                    note = (json.loads(nobj).get("note_tweet_results", {})
                            .get("result", {}).get("text"))
                except ValueError:
                    note = None
        text_value = (note if isinstance(note, str) and len(note) > len(full)
                      else full)
        media = []
        mpos = window.find('"media_entities2":')
        if mpos >= 0:
            bb = window.find("[", mpos + len('"media_entities2":'))
            mobj = _balanced_json(window, bb) if bb >= 0 else None
            if mobj is not None:
                try:
                    items = json.loads(mobj)
                except ValueError:
                    items = None
                if isinstance(items, list):
                    for item in items:
                        if (isinstance(item, dict)
                                and item.get("expanded_url")):
                            media.append({
                                "type": item.get("type") or "photo",
                                "url": item["expanded_url"]})
        text_value = _clean_text(text_value, media)
        if not text_value or not isinstance(created_ms, int):
            continue
        # This embedded timeline carries original posts only; reply and
        # repost markers do not occur in it (verified against the live
        # page), so no reply/repost filtering is possible or needed here.
        tweets.append(_tweet(tid, text_value, created_ms,
                             pinned=(tid == pinned_id), media=media))
    if not tweets:
        raise CollectionError(
            "PARSE_ERROR", "profile page: no usable tweets") from None
    return tweets


class XWatch:
    id = "x-watch"
    needs_state = True

    def validate_options(self, source):
        o = source["acquisition"].get("options", {})
        handle = o.get("handle")
        if not isinstance(handle, str) or not HANDLE_RE.fullmatch(handle):
            raise CollectionError("INVALID_CONFIG", "invalid X handle")
        from urllib.parse import urlsplit
        p = urlsplit(source["acquisition"].get("endpoint", ""))
        if (p.scheme != "https" or p.netloc.lower() != "x.com"
                or p.path.strip("/").lower() != handle.lower()):
            raise CollectionError(
                "INVALID_CONFIG", "endpoint must be https://x.com/<handle>")

    def _probe(self, source, url):
        probe = dict(source)
        probe["acquisition"] = {
            **source["acquisition"], "endpoint": url,
            "options": {**source["acquisition"].get("options", {}),
                        "userAgent": BROWSER_UA}}
        return probe

    def _seen_path(self, source):
        state_dir = source.get("_state_dir")
        if state_dir is None:
            return None
        return Path(state_dir) / "x-seen" / (source["id"] + ".json")

    def _load_seen(self, source, path):
        if path is None or not path.exists():
            return [], True
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            seen = data.get("seen") if isinstance(data, dict) else None
            if not isinstance(seen, list):
                raise ValueError("bad seen state")
            return [str(x) for x in seen if isinstance(x, (str, int))], False
        except (OSError, ValueError):
            log.warning("x-watch %s: seen state unreadable, starting fresh",
                        source["id"])
            return [], True

    def _save_seen(self, path, seen):
        if path is None:
            return
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(
            {"seen": seen[:SEEN_LIMIT], "updatedAt": now_iso()},
            ensure_ascii=False), encoding="utf-8")
        tmp.replace(path)

    def _emit(self, source, handle, tweets, tier):
        path = self._seen_path(source)
        seen, first_run = self._load_seen(source, path)
        seen_set = set(seen)
        new_seen = list(seen)
        cutoff = datetime.now(timezone.utc) - FIRST_RUN_WINDOW
        rows = []
        skipped = {"pinned": 0, "seen": 0, "old": 0, "no_time": 0,
                   "reply": 0, "repost": 0}
        for t in tweets:
            tid = t["id"]
            already = tid in seen_set
            if not already:
                seen_set.add(tid)
                new_seen.append(tid)
            if t.get("pinned"):
                skipped["pinned"] += 1
                continue
            if t.get("is_reply"):
                skipped["reply"] += 1
                continue
            if t.get("is_repost"):
                skipped["repost"] += 1
                continue
            if already:
                skipped["seen"] += 1
                continue
            created_ms = t.get("created_ms")
            if created_ms is None:
                skipped["no_time"] += 1
                continue
            created = datetime.fromtimestamp(created_ms / 1000, timezone.utc)
            if first_run and created < cutoff:
                skipped["old"] += 1
                continue
            rows.append((t["text"],
                         f"https://x.com/{handle}/status/{tid}",
                         tid, timestamp(created_ms / 1000)))
        self._save_seen(path, new_seen)
        log.info("x-watch %s tier=%s fetched=%d new=%d pinned=%d reply=%d "
                 "repost=%d seen=%d old=%d no_time=%d first_run=%s",
                 source["id"], tier, len(tweets), len(rows),
                 skipped["pinned"], skipped["reply"], skipped["repost"],
                 skipped["seen"], skipped["old"], skipped["no_time"],
                 first_run)
        return make_items(source, rows)

    def fetch(self, source, fetch):
        handle = source["acquisition"]["options"]["handle"]
        tiers = [
            ("fxtwitter",
             f"https://api.fxtwitter.com/2/profile/{handle}/statuses?count=20",
             parse_fxtwitter),
            ("profile-page",
             f"https://x.com/{handle}",
             parse_profile_page),
            ("syndication",
             "https://syndication.twitter.com/srv/timeline-profile/"
             f"screen-name/{handle}",
             parse_syndication),
        ]
        failures = []
        last = None
        for name, url, parser in tiers:
            try:
                raw = fetch(self._probe(source, url))
                tweets = parser(raw, handle)
                if not tweets:
                    raise CollectionError(
                        "PARSE_ERROR", f"{name}: no usable tweets parsed")
                return self._emit(source, handle, tweets, tier=name)
            except CollectionError as e:
                log.warning("x-watch %s tier %s failed: %s",
                            source["id"], name, e)
                failures.append(f"{name}: {e}")
                last = e
        raise CollectionError(
            last.code if last is not None else "PARSE_ERROR",
            "all X tiers failed for @" + handle + "; " + "; ".join(failures),
            last.retryable if last is not None else False,
            last.retry_after if last is not None else None)
