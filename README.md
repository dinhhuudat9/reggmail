# Deploy to Render

## Files
- `app.py`: bot code, token lấy từ biến môi trường `BOT_TOKEN`
- `requirements.txt`: thư viện cần cài
- `render.yaml`: cấu hình worker cho Render
- `Procfile`: phương án dự phòng nếu bạn deploy thủ công

## Làm trên Render
1. Đưa thư mục này lên GitHub.
2. Tạo **New > Worker** trên Render.
3. Chọn repo.
4. Set Environment Variable:
   - `BOT_TOKEN` = token bot Telegram của bạn
5. Build Command:
   - `pip install -r requirements.txt`
6. Start Command:
   - `python app.py`

## Lưu ý
Bot này đang dùng SQLite local. Render worker chạy được, nhưng dữ liệu có thể mất nếu bạn redeploy hoặc restart.
