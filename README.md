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

## SQLite

Yuki đã có sẵn lớp kết nối SQLite ở `app/database/sqlite.py`. Mặc định app dùng file `data/yuki.db` để lưu bộ nhớ của nhân vật.

Kết nối trực tiếp:

```python
from app.database.sqlite import SQLiteDatabase

db = SQLiteDatabase("data/yuki.db")
db.initialize()

db.execute(
	"INSERT INTO profile_facts(category, value) VALUES (?, ?)",
	("name", "Phat"),
)

rows = db.fetchall("SELECT category, value FROM profile_facts")
for row in rows:
	print(row["category"], row["value"])
```

Nếu bạn muốn dùng ở mức cao hơn, lớp `CharacterMemory` trong `app/ai/memory.py` đã bọc sẵn phần này:

```python
from app.ai.memory import CharacterMemory

memory = CharacterMemory("data/yuki.db")
memory.remember_fact("name", "Phat")
print(memory.profile_summary())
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
YUKI_DB_PATH=data/yuki.db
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