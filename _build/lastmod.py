"""Sitemap lastmod that follows real content changes.

Every page's <main> text is hashed. lastmod.json keeps the hash and the date it last changed,
so a template-only rebuild (header, footer, asset versions, the PeakHeron bar) does not mark
all pages as changed. Google ignores lastmod on sites where every date moves on every build.
"""
import hashlib, html, json, os, re
from datetime import date

STORE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "lastmod.json")


def page_path(root, url):
    return os.path.join(root, url.strip("/"), "index.html") if url.strip("/") else os.path.join(root, "index.html")


def main_text(src):
    m = re.search(r"<main[^>]*>(.*)</main>", src, re.S)
    s = m.group(1) if m else src
    s = re.sub(r"<(script|style|svg)[^>]*>.*?</\1>", " ", s, flags=re.S)
    s = re.sub(r"<[^>]+>", " ", s)
    return re.sub(r"\s+", " ", html.unescape(s)).strip()


def page_hash(src):
    return hashlib.sha256(main_text(src).encode("utf-8")).hexdigest()[:16]


def dates(root, urls, today=None):
    today = today or date.today().isoformat()
    store = json.load(open(STORE, encoding="utf-8")) if os.path.exists(STORE) else {}
    out = []
    for u in urls:
        p = page_path(root, u)
        h = page_hash(open(p, encoding="utf-8").read()) if os.path.exists(p) else None
        rec = store.get(u)
        if not rec or rec.get("hash") != h:
            rec = {"hash": h, "date": today}
            store[u] = rec
        out.append((u, rec["date"]))
    json.dump(dict(sorted(store.items())), open(STORE, "w", encoding="utf-8"), indent=1)
    return out
