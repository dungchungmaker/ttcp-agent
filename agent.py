"""Theo dõi tin ICG, DBC, FPT qua Google News RSS (lọc nguồn uy tín) và báo qua Telegram."""
import calendar, hashlib, html, json, os, re, sys, time
from pathlib import Path
from urllib.parse import quote, urlparse
import feedparser, requests

STOCKS = {
    "ICG": '"Xây dựng Sông Hồng" OR "cổ phiếu ICG" OR "HNX: ICG" OR Incomex',
    "DBC": 'Dabaco OR "cổ phiếu DBC"',
    "FPT": '"cổ phiếu FPT" OR "Tập đoàn FPT" OR "HoSE: FPT"',
}
TRUSTED = ["hnx.vn", "hsx.vn", "ssc.gov.vn", "vsd.vn", "incomex.com.vn", "dabaco.com.vn", "fpt.com",
           "cafef.vn", "vietstock.vn", "vneconomy.vn", "vnexpress.net", "tinnhanhchungkhoan.vn",
           "baodautu.vn", "vietnambiz.vn", "tuoitre.vn", "thanhnien.vn", "nhandan.vn",
           "baochinhphu.vn", "baophapluat.vn"]
MAX_AGE_DAYS, MAX_PER_RUN = 3, 20
STATE = Path(__file__).with_name("seen.json")

def trusted(url):
    host = urlparse(url).hostname or ""
    return any(host == d or host.endswith("." + d) for d in TRUSTED)

def fetch(code, query):
    url = ("https://news.google.com/rss/search?q=" + quote(f"{query} when:{MAX_AGE_DAYS}d")
           + "&hl=vi&gl=VN&ceid=VN:vi")
    r = requests.get(url, timeout=30, headers={"User-Agent": "Mozilla/5.0"})
    r.raise_for_status()
    for e in feedparser.parse(r.content).entries:
        src = e.get("source", {})
        ts = calendar.timegm(e.published_parsed) if e.get("published_parsed") else 0
        if not trusted(src.get("href", "")) or time.time() - ts > MAX_AGE_DAYS * 86400:
            continue
        title = e.title.rsplit(" - ", 1)[0].strip()
        key = hashlib.sha1(f"{code}|{re.sub(r'\W+', '', title.lower())}".encode()).hexdigest()
        yield {"id": key, "code": code, "title": title, "link": e.link, "source": src.get("title", ""), "ts": ts}

def analyze(item):
    """Tùy chọn: Claude đánh giá mức quan trọng, chỉ dựa trên tiêu đề."""
    key = os.getenv("ANTHROPIC_API_KEY")
    if not key:
        return ""
    prompt = (f"Mã cổ phiếu {item['code']}. Tiêu đề tin: <title>{item['title']}</title>\n"
              "Trả lời 1 dòng tiếng Việt: mức quan trọng (Cao/Vừa/Thấp/Không liên quan) và lý do ngắn. "
              "Chỉ dựa trên tiêu đề, không khuyến nghị mua bán.")
    try:
        r = requests.post("https://api.anthropic.com/v1/messages", timeout=60,
            headers={"x-api-key": key, "anthropic-version": "2023-06-01"},
            json={"model": "claude-haiku-5-5", "max_tokens": 200,
                  "messages": [{"role": "user", "content": prompt}]})
        r.raise_for_status()
        return "".join(b.get("text", "") for b in r.json()["content"]).strip()
    except Exception as ex:
        print("AI lỗi:", type(ex).__name__)
        return ""

def notify(item):
    when = time.strftime("%d/%m %H:%M", time.gmtime(item["ts"] + 7 * 3600))
    note = analyze(item)
    text = (f"<b>[{item['code']}]</b> {html.escape(item['title'])}\n{html.escape(item['source'])} · {when}"
            + (f"\n🤖 {html.escape(note)}" if note else "")
            + f"\n<a href=\"{html.escape(item['link'])}\">Đọc bài</a>")
    token, chat = os.getenv("TELEGRAM_BOT_TOKEN"), os.getenv("TELEGRAM_CHAT_ID")
    if not (token and chat):
        print(text, "\n")
        return False  # chạy thử: không đánh dấu đã gửi
    try:
        r = requests.post(f"https://api.telegram.org/bot{token}/sendMessage", timeout=30,
                          json={"chat_id": chat, "text": text, "parse_mode": "HTML"})
        return r.ok
    except requests.RequestException:
        return False

def main():
    seen = json.loads(STATE.read_text()) if STATE.exists() else {}
    items, errors = [], 0
    for code, query in STOCKS.items():
        try:
            found = list(fetch(code, query))
            print(code, len(found), "tin")
            items += found
        except Exception as ex:
            errors += 1
            print(code, "lỗi:", ex)
    new = {i["id"]: i for i in items if i["id"] not in seen}
    for item in sorted(new.values(), key=lambda i: i["ts"])[:MAX_PER_RUN]:
        if notify(item):
            seen[item["id"]] = int(time.time())
        time.sleep(1)
    seen = {k: v for k, v in seen.items() if time.time() - v < 30 * 86400}
    STATE.write_text(json.dumps(seen))
    if errors:
        sys.exit(1)  # GitHub sẽ báo lỗi qua email

if __name__ == "__main__":
    main()
