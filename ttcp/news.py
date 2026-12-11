"""Lấy tin từ Google News RSS, chỉ giữ tin từ nguồn uy tín."""
import calendar, hashlib, re, time
from urllib.parse import quote, urlparse
import feedparser, requests
from .config import MAX_AGE_DAYS, RETRIES, TRUSTED

def trusted(url):
    host = urlparse(url).hostname or ""
    return any(host == d or host.endswith("." + d) for d in TRUSTED)

def get_rss(url):
    """Tải RSS; gặp 429/503 (Google chặn tạm thời) thì chờ rồi thử lại."""
    for i in range(RETRIES):
        r = requests.get(url, timeout=30, headers={"User-Agent": "Mozilla/5.0"})
        if r.status_code in (429, 503) and i < RETRIES - 1:
            wait = int(r.headers.get("Retry-After", "0") or 0) if r.headers.get("Retry-After", "").isdigit() else 0
            wait = max(wait, 15 * (i + 1))   # 15s, 30s, 45s
            print(f"  Google trả {r.status_code}, chờ {wait}s rồi thử lại ({i + 1}/{RETRIES - 1})")
            time.sleep(wait)
            continue
        r.raise_for_status()
        return r.content

def fetch(code, query, max_age_days=MAX_AGE_DAYS):
    url = ("https://news.google.com/rss/search?q=" + quote(f"{query} when:{max_age_days}d")
           + "&hl=vi&gl=VN&ceid=VN:vi")
    content = get_rss(url)
    for e in feedparser.parse(content).entries:
        src = e.get("source", {})
        ts = calendar.timegm(e.published_parsed) if e.get("published_parsed") else 0
        if not trusted(src.get("href", "")) or time.time() - ts > max_age_days * 86400:
            continue
        title = e.title.rsplit(" - ", 1)[0].strip()
        key = hashlib.sha1(f"{code}|{re.sub(r'\W+', '', title.lower())}".encode()).hexdigest()
        yield {"id": key, "code": code, "title": title, "link": e.link, "source": src.get("title", ""), "ts": ts}
