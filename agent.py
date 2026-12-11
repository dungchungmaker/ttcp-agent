"""Theo dõi tin các mã trong ttcp/config.py qua Google News RSS (lọc nguồn uy tín) và báo qua Telegram."""
import json, sys, time
from pathlib import Path
from ttcp.config import MAX_PER_RUN, PAUSE_BETWEEN_STOCKS, STOCKS
from ttcp.news import fetch
from ttcp.telegram import notify

STATE = Path(__file__).with_name("seen.json")

def main():
    seen = json.loads(STATE.read_text()) if STATE.exists() else {}
    items, errors = [], 0
    for n, (code, query) in enumerate(STOCKS.items()):
        if n:
            time.sleep(PAUSE_BETWEEN_STOCKS)   # nghỉ giữa các mã để Google không chặn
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
    # Chỉ báo thất bại (GitHub gửi email) khi TẤT CẢ các mã đều lỗi;
    # một vài mã lỗi tạm thời thì chỉ ghi log, lần chạy sau sẽ lấy lại.
    if errors == len(STOCKS):
        sys.exit(1)

if __name__ == "__main__":
    main()
