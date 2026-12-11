"""Tùy chọn: Claude đánh giá mức quan trọng của tin."""
import os
import requests

def analyze(item):
    """Chỉ dựa trên tiêu đề; trả về chuỗi rỗng nếu không có ANTHROPIC_API_KEY hoặc lỗi."""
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
