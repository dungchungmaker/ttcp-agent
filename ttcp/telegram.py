"""Gửi tin qua Telegram; khi thiếu token thì in ra màn hình (chạy thử)."""
import html, os, time
import requests
from .ai import analyze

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
