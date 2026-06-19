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

## Memory Log

Yuki lưu bộ nhớ nhân vật bằng file log ở `data/yuki_memory.log`. Mỗi lần nhớ một thông tin mới, app sẽ append một dòng vào file này.

Kết nối trực tiếp:

```python
from app.ai.memory import CharacterMemory

memory = CharacterMemory("data/yuki_memory.log")
memory.remember_fact("name", "Phat")
print(memory.profile_summary())
```

Nếu muốn ghi tay theo kiểu file log:

```python
from pathlib import Path

log_path = Path("data/yuki_memory.log")
log_path.parent.mkdir(parents=True, exist_ok=True)
with log_path.open("a", encoding="utf-8") as file_handle:
	file_handle.write("2026-06-19T00:00:00Z\tname\tPhat\n")
```

## Chạy thử

```bash
pip install -r requirements.txt
python main.py
```

Yuki đọc cấu hình từ file `.env` ở thư mục gốc project. Bạn chỉ cần tạo file này trước khi chạy app.

Ví dụ:
```env
YUKI_PROVIDER=ollama_local
YUKI_BASE_URL=http://localhost:11434
YUKI_MODEL=qwen3:8b
YUKI_CHARACTER_IMAGE=assets/yuki.png
YUKI_AUTO_WANDER=1
YUKI_MEMORY_LOG_PATH=data/yuki_memory.log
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