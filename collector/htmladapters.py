import hashlib, html as _html, json, re
from datetime import datetime, timezone
from urllib.parse import urljoin
from .adapters import CollectionError, field, make_items, render_url
from .model import now, timestamp

def _clean(text):
    return re.sub(r"\s+", " ", _html.unescape(text or "")).strip()

def _date_only(value):
    # "2026-11-11" or "2026/11/11" -> midnight UTC ISO; anything else passes through.
    m = re.fullmatch(r"(\d{4})[-/](\d{2})[-/](\d{2})", (value or "").strip())
    if m:
        return f"{m.group(1)}-{m.group(2)}-{m.group(3)}T00:00:00Z"
    return value

def _english_date(value):
    # "December 2, 2026" -> midnight UTC ISO; unparsable values pass through.
    try:
        d = datetime.strptime((value or "").strip(), "%B %d, %Y")
    except (ValueError, TypeError):
        return value
    return d.strftime("%Y-%m-%dT00:00:00Z")

def _profile_trending(text, base):
    rows = []
    for block in re.findall(r'<article class="Box-row">(.*?)</article>', text, re.S):
        m = re.search(r'<h2 class="h3 lh-condensed">\s*<a[^>]*href="(/[^"]+)"[^>]*>(.*?)</a>', block, re.S)
        if not m:
            continue
        repo = m.group(1).strip().strip("/")
        stars = re.search(r"([\d,]+)\s+stars today", block)
        today = stars.group(1).replace(",", "") if stars else None
        title = f"{repo} (+{today} stars today)" if today else repo
        day = now()[:10]
        rows.append((title, "https://github.com/" + repo, f"{repo}@{day}", None))
    return rows

def _profile_uber(text, base):
    rows = []
    for m in re.finditer(r'<a class="blog-card"([^>]*)>(.*?)</a>', text, re.S):
        attrs, body = m.group(1), m.group(2)
        href = re.search(r'href="([^"]+)"', attrs)
        date = re.search(r'data-date="([^"]+)"', attrs)
        title = re.search(r'<h3 class="blog-card-title">([^<]+)</h3>', body)
        if not href or not title:
            continue
        rows.append((_clean(title.group(1)), href.group(1), href.group(1),
                     _date_only(date.group(1)) if date else None))
    return rows

def _profile_tbench(text, base):
    rows = []
    for slug, title, date in re.findall(
            r'<a[^>]*href="(/news/[^"]+)"[^>]*>\s*<h2[^>]*>([^<]+)</h2>\s*<time dateTime="([^"]+)"', text):
        rows.append((_clean(title), urljoin(base, slug), slug, date))
    return rows

def _profile_aa(text, base):
    months = r"(?:January|February|March|April|May|June|July|August|September|October|November|December)"
    rows = []
    for slug, title, date in re.findall(
            r'<a[^>]*href="(/articles/[^"]+)"[^>]*>.*?<h3[^>]*>([^<]+)</h3>.*?<p[^>]*>(' + months + r' \d{1,2}, \d{4})</p>',
            text, re.S):
        rows.append((_clean(title), urljoin(base, slug), slug, _english_date(date)))
    return rows

def _profile_semafor(text, base):
    # The page embeds serialized article objects with a "headline" field
    # and, up to ~1KB later in the same object, a "slug" field. The page
    # also carries non-article headlines (the vertical header, a
    # newsletter card), so pairing is by nearest preceding headline,
    # not by position: count equality does not hold on the live page.
    un = text.replace("&quot;", '"')
    slugs = re.findall(r'"slug":\[0,"(/article/\d{2}/\d{2}/\d{4}/[^"]+)"\]', un)
    heads = list(re.finditer(r'"headline":\[0,"((?:[^"\\]|\\.)*)"\]', un))
    rows = []
    seen = set()
    for slug in slugs:
        if slug in seen:
            continue
        seen.add(slug)
        pos = un.find('"slug":[0,"' + slug + '"')
        prev = [h for h in heads if h.end() <= pos and pos - h.end() <= 5000]
        if not prev:
            continue
        m = re.match(r"/article/(\d{2})/(\d{2})/(\d{4})/", slug)
        date = f"{m.group(3)}-{m.group(1)}-{m.group(2)}T00:00:00Z" if m else None
        rows.append((_clean(prev[-1].group(1)), "https://www.semafor.com" + slug, slug, date))
    return rows

def _profile_lmsys(text, base):
    # SvelteKit blog index embeds the posts list as JSON:
    # {"slug":"2026-12-04-sglang-v1","title":"Announcing SGLang v1.0",
    #  "author":"SGLang Team","date":"December 4, 2026",...}.
    # No RSS exists (all /feed.xml, /blog/rss.xml etc. 404 as of 2026-12-06).
    # The live page double-escapes the payload (\\"slug\\":...), so unescape
    # backslashes then quotes before matching.
    un = text.replace("\\\\", "\\").replace('\\"', '"')
    rows = []
    seen = set()
    for slug, title, date in re.findall(
            r'"slug":"([^"]+)","title":"((?:[^"\\]|\\.)*)".{0,600}?"date":"([^"]+)"', un):
        if slug in seen:
            continue
        seen.add(slug)
        try:
            title = json.loads('"' + title + '"')
        except (ValueError, UnicodeError):
            pass
        rows.append((_clean(title), urljoin(base, "/blog/" + slug), slug, _english_date(date)))
    return rows

def _profile_andonlabs(text, base):
    # Homepage evals section: grid cards (<a href="/evals/..."><h4>Title</h4>)
    # and nav menu (<a href="/evals/..."><span>Title</span>).
    # /evals itself 404s (2026-12-06); the homepage is the effective list.
    # No dates anywhere on the page, so publishedAt is None (as with
    # github-trending): a new eval shows up as a new link.
    # Title is searched only inside the same <a>...</a> element: an
    # unanchored .*? once paired the nav link with an unrelated <h4>
    # ("Andon Market") further down the page.
    rows = []
    seen = set()
    for m in re.finditer(r'<a[^>]*href="(/evals/[^"]+)"[^>]*>(.*?)</a>', text, re.S):
        slug, body = m.group(1), m.group(2)
        if slug in seen:
            continue
        t = re.search(r'<h4[^>]*>([^<]+)</h4>', body)
        if not t:
            t = re.search(r'<span[^>]*>([^<]+)</span>', body)
        if not t:
            continue
        seen.add(slug)
        rows.append((_clean(t.group(1)), urljoin(base, slug), slug, None))
    return rows

def _profile_pingwest(raw, base):
    try:
        data = json.loads(raw)
    except (ValueError, UnicodeError):
        return None
    frag = (data.get("data") or {}).get("list") or ""
    if not isinstance(frag, str):
        return None
    rows = []
    for item_id, ts, body in re.findall(
            r'<section data-id="(\d+)" class="item[^"]*" data-t="(\d+)">(.*?)</section>\s*</section>', frag, re.S):
        m = re.search(r'<p class="title">\s*<a href="([^"]+)"[^>]*>([^<]+)</a>', body)
        if not m:
            continue
        try:
            published = timestamp(int(ts))
        except (ValueError, TypeError, OverflowError):
            published = None
        rows.append((_clean(m.group(2)), m.group(1), item_id, published))
    return rows

def _profile_kimi(text, base):
    # kimi.com/blog is Next.js SSR with no public JSON API; cards are in
    # the HTML: <a href="/en/blog/<slug>" aria-label="Title"
    # class="absolute inset-0">, date in a following p.card-date.
    # The hero card repeats, so dedupe by href. Older cards link out to
    # Hugging Face/GitHub/project pages; those links are kept as-is.
    rows = []
    seen = set()
    for m in re.finditer(r'<a href="([^"]+)" aria-label="([^"]+)" class="absolute inset-0', text):
        href, title = m.group(1), m.group(2)
        if href in seen:
            continue
        seen.add(href)
        d = re.search(r'card-date[^>]*>(\d{4}-\d{2}-\d{2})<', text[m.end():m.end() + 6000])
        rows.append((_clean(title), urljoin(base, href), href,
                     _date_only(d.group(1)) if d else None))
    return rows

def _profile_sensetime(text, base):
    # sensetime.com/cn/news is Next.js SSR. List cards:
    # <a class="NewsCenter_card__<hash>" href="/cn/news/<slug>-YYYYMMDD-HHMM">
    # with the title in strong.NewsCenter_cardTitle__<hash>; hero items use
    # NewsCenter_heroTitle/heroLink classes. Class names carry a build
    # hash, so match by prefix. The slug tail carries the publish minute
    # (Beijing time).
    rows = []
    seen = set()
    def add(href, title):
        if href in seen or not title:
            return
        seen.add(href)
        d = re.search(r'-(\d{4})(\d{2})(\d{2})-(\d{2})(\d{2})$', href)
        date = (f"{d.group(1)}-{d.group(2)}-{d.group(3)}T{d.group(4)}:{d.group(5)}:00+08:00"
                if d else None)
        rows.append((_clean(title), urljoin(base, href), href, date))
    for m in re.finditer(r'NewsCenter_card__\w+" href="([^"]+)"(.*?)</a>', text, re.S):
        t = re.search(r'NewsCenter_cardTitle__\w+">([^<]+)<', m.group(2))
        add(m.group(1), t.group(1) if t else None)
    for m in re.finditer(r'NewsCenter_heroTitle__\w+">([^<]+)</h1>.*?NewsCenter_heroLink__\w+" href="([^"]+)"', text, re.S):
        add(m.group(2), m.group(1))
    return rows

def _profile_siliconflow_news(text, base):
    # siliconflow.cn/news is Next.js SSR: each <article> card carries an
    # overlay <a href="/news/<id>" aria-label="Title">, an <h3> title and
    # <time dateTime="ISO">. The first card is a pinned older post, so
    # order is not trusted; dates come from the time element.
    rows = []
    seen = set()
    for block in re.findall(r'<article[^>]*>(.*?)</article>', text, re.S):
        href = re.search(r'href="(/news/[^"]+)"', block)
        title = re.search(r'<h3[^>]*>(?:<a[^>]*>)?([^<]+)', block)
        when = re.search(r'<time dateTime="([^"]+)"', block)
        if not href or not title or href.group(1) in seen:
            continue
        seen.add(href.group(1))
        rows.append((_clean(title.group(1)), urljoin(base, href.group(1)),
                     href.group(1), when.group(1) if when else None))
    return rows

def _profile_siliconflow_notes(text, base):
    # docs.siliconflow.cn release notes: one page of dated entries,
    # <div ...>2026.12.11</div> ... <h3 id="anchor"><a>Title</a>.
    # Entries have no own URL; the page URL plus the anchor id as
    # externalId is the identity (normalize_url drops fragments).
    rows = []
    seen = set()
    for date, anchor, title in re.findall(
            r'>(20\d\d\.\d{2}\.\d{2})</div>.{0,400}?<h3[^>]*id="([^"]+)"[^>]*><a[^>]*>([^<]+)</a>',
            text, re.S):
        if anchor in seen:
            continue
        seen.add(anchor)
        rows.append((_clean(title), base, anchor, _date_only(date.replace(".", "-"))))
    return rows

def _profile_huaweicloud(text, base):
    # huaweicloud.com/news is SSR; list and card views repeat the same
    # items, so dedupe by href. Date is in the URL file name
    # (/news/2026/20261117153331749.html = YYYYMMDDHHmmss + sequence).
    rows = []
    seen = set()
    for m in re.finditer(r'<a class="por-col-24 card-wrapper" href="([^"]+)"[^>]*>(.*?)</a>', text, re.S):
        href, body = m.group(1), m.group(2)
        if href in seen:
            continue
        title = re.search(r'<h3 class="por-text-title-t8">([^<]+)</h3>', body)
        if not title:
            continue
        seen.add(href)
        d = re.search(r'/(\d{4})(\d{2})(\d{2})(\d{2})(\d{2})(\d{2})\d*\.html', href)
        date = (f"{d.group(1)}-{d.group(2)}-{d.group(3)}T{d.group(4)}:{d.group(5)}:{d.group(6)}+08:00"
                if d else None)
        rows.append((_clean(title.group(1)), href, href, date))
    return rows

def _profile_stepfun(text, base):
    # stepfun.com news items are hard-coded in the SPA JS bundle:
    # {slug:"step-5",date:"2026-12-01",dateLabel:"...",title:"..."}.
    # The bundle URL carries a build hash, so HtmlList.fetch first reads
    # the homepage (the endpoint), extracts the bundle URL, fetches it,
    # and passes the bundle text here.
    rows = []
    seen = set()
    for slug, date, title in re.findall(
            r'\{slug:"([^"]+)",date:"(20\d\d-\d\d-\d\d)",dateLabel:"[^"]*",title:"((?:[^"\\]|\\.)*)"',
            text):
        if slug in seen:
            continue
        seen.add(slug)
        try:
            title = json.loads('"' + title + '"')
        except (ValueError, UnicodeError):
            pass
        rows.append((_clean(title), urljoin(base, "/news/" + slug), slug, _date_only(date)))
    return rows

_PROFILES = {
    "github-trending": _profile_trending,
    "uber-engineering": _profile_uber,
    "terminal-bench": _profile_tbench,
    "artificial-analysis": _profile_aa,
    "semafor": _profile_semafor,
    "pingwest": _profile_pingwest,
    "lmsys": _profile_lmsys,
    "andonlabs": _profile_andonlabs,
    "kimi": _profile_kimi,
    "sensetime": _profile_sensetime,
    "siliconflow-news": _profile_siliconflow_news,
    "siliconflow-notes": _profile_siliconflow_notes,
    "huaweicloud": _profile_huaweicloud,
    "stepfun": _profile_stepfun,
}

class HtmlList:
    """Parse an article list out of an HTML page (or JSON-wrapped HTML).

    options.profile selects the site parser; each profile returns
    (title, url, externalId, publishedAt) rows. A profile that finds
    nothing is a parse failure, never a silent empty result.
    """
    id = "html-list"

    def validate_options(self, source):
        profile = source["acquisition"].get("options", {}).get("profile")
        if profile not in _PROFILES:
            raise CollectionError("INVALID_CONFIG", "unknown html-list profile")

    def fetch(self, source, fetch):
        profile = source["acquisition"]["options"]["profile"]
        raw = fetch(source)
        text = raw.decode("utf-8", errors="replace")
        if profile == "stepfun":
            # News data lives in the SPA bundle; the endpoint is the
            # homepage shell that names the hashed bundle file.
            m = re.search(r'src="(https://www\.stepfun\.com/assets/index-[^"]+\.js)"', text)
            if not m:
                raise CollectionError("PARSE_ERROR", "stepfun bundle not found")
            sub = dict(source)
            sub["acquisition"] = {**source["acquisition"], "endpoint": m.group(1)}
            text = fetch(sub).decode("utf-8", errors="replace")
            rows = _profile_stepfun(text, source["acquisition"]["endpoint"])
        elif profile == "pingwest":
            rows = _profile_pingwest(raw, source["acquisition"]["endpoint"])
        else:
            rows = _PROFILES[profile](text, source["acquisition"]["endpoint"])
        if rows is None or not rows:
            raise CollectionError("PARSE_ERROR", f"no items parsed by html-list profile {profile}")
        return make_items(source, rows)

class HtmlEmbeddedJson:
    """Parse JSON embedded in a <script id=...> tag of an HTML page.

    options: scriptId, flattenField (concatenate that list field of each
    top-level element), mapping {title|titleTemplate, url|urlTemplate,
    externalId, publishedAt}. Date-only publishedAt values become
    midnight UTC.
    """
    id = "html-embedded-json"

    def validate_options(self, source):
        o = source["acquisition"].get("options", {})
        if not isinstance(o.get("scriptId"), str) or not o["scriptId"]:
            raise CollectionError("INVALID_CONFIG", "invalid scriptId")
        m = o.get("mapping")
        if not isinstance(m, dict):
            raise CollectionError("INVALID_CONFIG", "invalid JSON mapping")
        if "title" not in m and "titleTemplate" not in o:
            raise CollectionError("INVALID_CONFIG", "mapping needs title or titleTemplate")
        if "url" not in m and "urlTemplate" not in o:
            raise CollectionError("INVALID_CONFIG", "mapping needs url or urlTemplate")

    def fetch(self, source, fetch):
        o = source["acquisition"]["options"]
        m = o["mapping"]
        raw = fetch(source)
        text = raw.decode("utf-8", errors="replace")
        found = re.search(r'<script[^>]*id="' + re.escape(o["scriptId"]) + r'"[^>]*>(.*?)</script>', text, re.S)
        if not found:
            raise CollectionError("PARSE_ERROR", "embedded JSON script not found")
        try:
            data = json.loads(found.group(1))
        except (ValueError, UnicodeError):
            raise CollectionError("PARSE_ERROR", "invalid embedded JSON")
        entries = data
        if isinstance(entries, list) and o.get("flattenField"):
            flat = []
            for board in entries:
                if isinstance(board, dict) and isinstance(board.get(o["flattenField"]), list):
                    flat.extend(board[o["flattenField"]])
            entries = flat
        elif isinstance(entries, dict) and o.get("itemsPath"):
            entries = field(entries, o["itemsPath"])
        if not isinstance(entries, list):
            raise CollectionError("PARSE_ERROR", "embedded JSON items not a list")
        rows = []
        for e in entries:
            if not isinstance(e, dict):
                continue
            title = render_url(o["titleTemplate"], e) if o.get("titleTemplate") else field(e, m.get("title", ""))
            url = render_url(o["urlTemplate"], e) if o.get("urlTemplate") else field(e, m.get("url", ""))
            rows.append((title, url,
                         field(e, m["externalId"]) if "externalId" in m else None,
                         _date_only(field(e, m["publishedAt"])) if "publishedAt" in m else None))
        if not rows:
            raise CollectionError("PARSE_ERROR", "no items in embedded JSON")
        return make_items(source, rows)

class NpmPackage:
    """Track one npm package's latest stable release.

    The registry document's time dict maps every version to its publish
    time; the item is the dist-tags.latest version only, so a new item
    appears exactly when the latest version changes. Prerelease latest
    versions are skipped silently (nothing new to report). Abbreviated
    (corgi) docs have no time dict; the item is still emitted, with an
    empty publishedAt, so the version itself is the signal.
    """
    id = "npm-package"

    def validate_options(self, source):
        pkg = source["acquisition"].get("options", {}).get("package")
        if not isinstance(pkg, str) or not pkg or any(c.isspace() for c in pkg):
            raise CollectionError("INVALID_CONFIG", "invalid npm package")

    def fetch(self, source, fetch):
        pkg = source["acquisition"]["options"]["package"]
        try:
            data = json.loads(fetch(source))
        except (ValueError, UnicodeError):
            raise CollectionError("PARSE_ERROR", "invalid JSON")
        latest = (data.get("dist-tags") or {}).get("latest")
        times = data.get("time") or {}
        if not isinstance(latest, str) or "-" in latest:
            return [], []
        published = times.get(latest)
        return make_items(source, [(f"{pkg} {latest}",
                                    f"https://www.npmjs.com/package/{pkg}",
                                    f"{pkg}@{latest}", published)])

class ClsTelegraph:
    """Cailianpress telegraph via the signed api/cache endpoint.

    Signature (public fixed algorithm, no secret): sort the fixed params
    by key, join as k=v with &, SHA1 hex, then MD5 hex of that, appended
    as sign. Items use brief (title is often empty) and
    https://www.cls.cn/detail/{id} links.
    """
    id = "cls-telegraph"
    PARAMS = {"appName": "CailianpressWeb", "os": "web", "sv": "8.7.9"}

    @staticmethod
    def sign(name):
        params = dict(ClsTelegraph.PARAMS)
        params["name"] = name
        query = "&".join(f"{k}={params[k]}" for k in sorted(params))
        return hashlib.md5(hashlib.sha1(query.encode()).hexdigest().encode()).hexdigest(), query

    def validate_options(self, source):
        name = source["acquisition"].get("options", {}).get("name", "telegraph")
        if not isinstance(name, str) or not name:
            raise CollectionError("INVALID_CONFIG", "invalid cls cache name")

    def fetch(self, source, fetch):
        name = source["acquisition"].get("options", {}).get("name", "telegraph")
        sign, query = self.sign(name)
        sub = dict(source)
        sub["acquisition"] = {**source["acquisition"],
                              "endpoint": f"https://www.cls.cn/api/cache?{query}&sign={sign}"}
        try:
            data = json.loads(fetch(sub))
        except (ValueError, UnicodeError):
            raise CollectionError("PARSE_ERROR", "invalid JSON")
        if data.get("errno") != 0:
            raise CollectionError("INVALID_DATA", "cls api error")
        items = (data.get("data") or {}).get("roll_data")
        if not isinstance(items, list):
            raise CollectionError("PARSE_ERROR", "invalid cls response")
        rows = []
        for e in items:
            if not isinstance(e, dict):
                continue
            title = (e.get("brief") or e.get("content") or e.get("title") or "").strip()
            rows.append((title, f"https://www.cls.cn/detail/{e.get('id')}",
                         e.get("id"), e.get("ctime")))
        if not rows:
            raise CollectionError("PARSE_ERROR", "empty cls telegraph")
        return make_items(source, rows)

class LiveBench:
    """LiveBench release monitor (snapshot style).

    The homepage only names the JS bundle; the bundle lists v1
    (YYYY-MM-DD) and v2 (YYYYMMDD) releases. One item per release, dated
    by the release name, linking at that release's table.csv.
    """
    id = "livebench"

    def validate_options(self, source):
        pass

    def fetch(self, source, fetch):
        home = fetch(source).decode("utf-8", errors="replace")
        m = re.search(r'static/js/main\.[^"]+\.js', home)
        if not m:
            raise CollectionError("PARSE_ERROR", "livebench bundle not found")
        sub = dict(source)
        sub["acquisition"] = {**source["acquisition"],
                              "endpoint": urljoin(source["acquisition"]["endpoint"], m.group(0))}
        js = fetch(sub).decode("utf-8", errors="replace")
        rows = []
        for array in re.findall(r'\[(?:"20\d{2}-\d{2}-\d{2}"(?:,"20\d{2}-\d{2}-\d{2}")*)\]', js):
            for date in re.findall(r'"(20\d{2}-\d{2}-\d{2})"', array):
                rows.append((f"LiveBench v1 {date}",
                             f"https://livebench.ai/v1/table_{date.replace('-', '_')}.csv",
                             f"v1-{date}", f"{date}T00:00:00Z"))
        for array in re.findall(r'\[(?:"20\d{6}"(?:,"20\d{6}")*)\]', js):
            for stamp in re.findall(r'"(20\d{6})"', array):
                date = f"{stamp[:4]}-{stamp[4:6]}-{stamp[6:]}"
                rows.append((f"LiveBench v2 {date}",
                             f"https://livebench.ai/data/{stamp}/table.csv",
                             f"v2-{stamp}", f"{date}T00:00:00Z"))
        if not rows:
            raise CollectionError("PARSE_ERROR", "no livebench releases found")
        return make_items(source, rows)
