"""Theo dõi tin các mã trong ttcp/config.py qua Google News RSS (lọc nguồn uy tín) và báo qua Telegram."""
import json, sys, time
from pathlib import Path
from ttcp.config import MAX_PER_RUN, STOCKS
from ttcp.news import fetch
from ttcp.telegram import notify

STATE = Path(__file__).with_name("seen.json")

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
