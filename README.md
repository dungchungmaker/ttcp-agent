# Agent theo dõi ICG, DBC, FPT

1. Telegram: nhắn @BotFather, gõ /newbot, lấy token. Nhắn 1 tin cho bot mới, rồi mở
   https://api.telegram.org/bot<TOKEN>/getUpdates để lấy chat.id.
2. GitHub: tạo repo **Private**, tải toàn bộ thư mục này lên (gồm cả `.github`).
3. Settings → Secrets and variables → Actions: thêm TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID,
   và ANTHROPIC_API_KEY (tùy chọn, có tính phí).
4. Actions → stock-agent → Run workflow để chạy thử.

Chạy thử trên máy: `pip install -r requirements.txt && python agent.py` (Python 3.12).
Đổi mã hoặc nguồn tin: sửa STOCKS, TRUSTED trong `ttcp/config.py`.
