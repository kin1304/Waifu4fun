# Yuki Desktop MVP

MVP khung cho trợ lý desktop Yuki.

## Stack

- PyQt6
- Ollama + Qwen3:8B
- SQLite
- psutil

## Authentication

- `ollama_local`: dùng `http://localhost:11434`, không cần API key.
- `ollama_cloud`: dùng `https://ollama.com/api`, cần API key/Bearer token.
- `openai`: dùng endpoint OpenAI, cần API key.

## Chạy thử

```bash
pip install -r requirements.txt
python main.py
```

Yuki đọc cấu hình từ file `.env` ở thư mục gốc project. Bạn chỉ cần tạo file này trước khi chạy app.

Ví dụ:
YUKI_AUTO_WANDER=1

```env
YUKI_PROVIDER=ollama_local
YUKI_BASE_URL=http://localhost:11434
YUKI_MODEL=qwen3:8b
YUKI_CHARACTER_IMAGE=assets/yuki.png
```

Nếu dùng Ollama Cloud hoặc OpenAI, set thêm `YUKI_API_KEY`.

Để giữ API key riêng, không nên commit file `.env` lên GitHub.

## Cấu trúc

- `app/ui/waifu_window.py`: Yuki trên desktop
- `app/ui/chat_window.py`: khung chat
- `app/ai/`: kết nối AI và bộ nhớ
- `app/character/`: trạng thái và hoạt động
- `app/events/`: phát hiện ngữ cảnh hệ thống
- `app/database/`: lớp SQLite