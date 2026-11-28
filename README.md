> **Bản được chấm của hackathon là `codebase/` + `run.py` (chỉ thư viện chuẩn Python), cách chạy ở mục "Chạy trong 3 phút" cuối file.** Phần còn lại của README mô tả pipeline lớn trong `app/` (Docker, Elasticsearch, NebulaGraph), `run.py eval` không dùng pipeline này.

# DMT Legal GraphRAG

He thong Hoi dap va Tra cuu Van ban Quy pham Phap luat (VBQPPL) Viet Nam ung dung kien truc ket hop Hybrid RAG, Knowledge Graph va Mo hinh ngon ngu lon.

---

## 1. Tong quan He thong

He thong duoc thiet ke de xu ly dac thu phuc tap cua he thong phap luat Viet Nam, bao gom tinh phan cap thu bac hieu luc (12 cap VBQPPL theo Luat Ban hanh VBQPPL) va tinh trang sua doi, bo sung, thay the, bai bo giua cac van ban qua thoi gian.

### Cac thanh phan cong nghe chinh:
- FastAPI: Cung cap giao dien RESTful API bat dong bo tiep nhan tai lieu va cau hoi.
- Celery & Redis: Hang doi xu ly tac vu nen (Task Queue) tach biet cho Ingestion va Chat Query.
- PhoBERT (Fine-tuned): Phan loai tieu de va phan mo dau de xac dinh cap do hieu luc (LegalRank 1 den 12).
- Vietnamese Adaptive Legal Chunker: Phan manh tai lieu thong minh theo tung cap van ban (Hien phap, Luat, Nghi dinh, Thong tu, Quyet dinh).
- Elasticsearch 8: Luu tru chunk va thuc thi tim kiem Vector ngu nghia (Dense Vector BGE-M3 1024-dim qua Native HNSW KNN) ket hop BM25.
- BGE-Reranker-v2-m3: Mo hinh Cross-Encoder cham diem lai tap ung vien de chon loc cac dieu khoan phu hop nhat.
- NebulaGraph: Co so du lieu do thi luu tru cay quan he phap ly (AMENDS, REPLACES, REPEALS, GUIDES, BASED_ON) giup phat hien cac dieu luat da het hieu luc hoac bi sua doi.
- Jev (TypeSafe AI - System One Model): Phan loai y dinh (Intent) va danh gia do phuc tap (Complexity) tuc thi voi do tre thap.
- OpenRouter / Qwen Local: Mo hinh tao sinh viet lai cau hoi (Query Rewriting bang DeepSeek / Gemini Flash) va tong hop cau tra loi cuoi cung.

---

## 2. Kien truc Luong hoat dong

### Luong 1: Nap va Xu ly Van ban (Document Ingestion Pipeline)
1. Nguoi dung / He thong ben ngoai tai len file van ban (PDF, DOCX, TXT, JSON).
2. Celery Worker (document_worker) tiep nhan:
   - Kiem tra ma bam noi dung (SHA-256) de loai bo tai lieu trung lap.
   - Trich xuat text thuan (ho tro scan PDF bang VietOCR va PaddleOCR theo co che lazy-load).
   - Dung PhoBERT du doan LegalRank tu Header van ban.
   - Phan manh thong minh bang VietnameseAdaptiveLegalChunker giu nguyen ngu canh dieu khoan.
   - Tao embedding bang BGE-M3 va luu vao Elasticsearch.
   - Trich xuat thuc the va quan he phap ly, nap theo batch vao NebulaGraph.
3. Ban ket qua hoan tat ve webhook duoc dang ky.

### Luong 2: Truy van va Hoi dap (Chat Retrieval Pipeline)
1. Nguoi dung gui cau hoi qua API `/api/v1/chat/query`.
2. Celery Worker (query_worker) tiep nhan:
   - Phan tich y dinh va do phuc tap qua Jev (System One Model):
     - Neu la cau chao hoi hoac ngoai pham vi: Tra loi nhanh qua DeepSeek / Qwen va ket thuc som.
     - Neu la cau hoi phap luat: Chuyen tiep vao pipeline.
   - Viet lai cau hoi: Chuan hoa tieng long, khau ngu va bo sung chu ngu tu lich su hoi thoai qua OpenRouter.
   - Tim kiem ung vien tren Elasticsearch bang Native KNN vector search.
   - Cham diem va xep hang lai qua BGE-Reranker-v2-m3.
   - Tra cuu tieu do thi tren NebulaGraph de kiem tra tinh con hieu luc va trich xuat dieu khoan sua doi.
   - LLM Generator tong hop cau tra loi day du kem canh bao hieu luc va can cu phap ly.
3. Tra ket qua qua Webhook hoac Polling Task ID.

---

## 3. Yeu cau He thong

- He dieu hanh: Windows 10/11 hoac Linux (Ubuntu 20.04 tro len).
- Python: Phien ban 3.11 hoac 3.12.
- Docker & Docker Compose: De khoi chay Elasticsearch, NebulaGraph, Redis va cac Worker container.
- GPU (Khuyen nghi): NVIDIA GPU voi VRAM tu 8GB tro len, CUDA 12.1 tro len neu chay model Local (Qwen 14B, BGE-M3). Neu khong co GPU hoac GPU yeu, he thong tu dong dinh tuyen qua API (Jev + OpenRouter).

---

## 4. Chuan bi Du lieu va Trong so Mo hinh

Truoc khi khoi dong, can chuan bi cac file trong so sau:

### 4.1. Du lieu van ban mau
- Tai du lieu mau va giai nen vao thu muc `data/`:
  Link: https://drive.google.com/drive/u/0/folders/1DgN-90ZCadEs1wSBjKsFEsf1O9j8x_p5

### 4.2. Trong so mo hinh PhoBERT da fine-tune
- Tai thu muc model tu Google Drive:
  Link: https://drive.google.com/drive/u/0/folders/1eGbIWNDt5pW8aUG4Y4pN03I8WutzwSst
- Dat cac thu muc sau vao dung vi tri:
  - `best_model/` va `last_model/` vao `finetune/saved_model/`
  - `checkpoint-82/` (hoac checkpoint moi nhat) vao `finetune/checkpoints/`

### 4.3. Mo hinh Qwen 14B Local, BGE-Reranker va Embedding BGE-M3
- Chay cac lenh sau de tai trong so ve `app/models/`:
  ```bash
  python scripts/download_model_query.py
  python scripts/download_reranker.py
  python scripts/download_bge_m3.py
  ```

---

## 5. Cau hinh Bien moi truong (.env)

Sao chep file `.env.example` thanh `.env`:
```bash
cp .env.example .env
```

Cau hinh cac tham so trong `.env`:
```ini
# Elasticsearch Config
ELASTICSEARCH_URL=http://localhost:9200

# NebulaGraph Config
NEBULA_HOST=nebula-graphd
NEBULA_PORT=9669
NEBULA_USER=root
NEBULA_PASSWORD=nebula
NEBULA_SPACE=legal_graph

# Redis Config
REDIS_URL=redis://localhost:6379/0

# TypeSafe AI Config (Jev System One Model)
TYPESAFE_API_KEY=your_typesafe_api_key_here

# OpenRouter API Config
OPENROUTER_API_KEY=your_openrouter_api_key_here
OPENROUTER_BASE_URL=https://openrouter.ai/api/v1
OPENROUTER_MODEL=google/gemini-2.5-flash
QUERY_REWRITER_MODEL=deepseek/deepseek-chat
```

Luu y:
- Neu co `TYPESAFE_API_KEY`, he thong se dung Jev de phan loai cau hoi voi do tre thap.
- Neu co `OPENROUTER_API_KEY`, he thong se dung DeepSeek / Gemini de viet lai cau hoi va sinh phan hoi phap ly, giup tiet kiem toan bo VRAM cua GPU local.
- Neu khong co API Key, he thong tu dong fallback sang mo hinh Qwen Local.

---

## 6. Huong dan Trien khai bang Docker (Khuyen nghi)

Day la phuong phap chuan de chay toan bo cum dich vu (API, Workers, Elasticsearch, NebulaGraph, Redis) trong moi truong co lap.

### 6.1. Khoi chay tu dong

- Tren Windows:
  Chay file batch:
  ```cmd
  run_on_windows.bat
  ```

- Tren Linux:
  Cap quyen va thuc thi script:
  ```bash
  chmod +x run_on_linux.sh
  ./run_on_linux.sh
  ```

### 6.2. Khoi chay thu cong tung buoc bang Docker Compose

Buoc 1: Build Docker images cho API va Worker:
```bash
docker compose build
```

Buoc 2: Khoi dong toan bo cac container dich vu:
```bash
docker compose up -d
```

Buoc 3: Doi cum NebulaGraph dong bo (khoang 20-30 giay), sau do nap Schema DDL:
```bash
docker compose exec -T api python scripts/init_nebula_schema.py
```

Buoc 4: Kiem tra trang thai cac container:
```bash
docker compose ps
```

---

## 7. Huong dan Chay tren Moi truong Local Development

Dung khi can lap trinh, sua code hoac debug truc tiep tren may host.

### Buoc 1: Tao va kich hoat moi truong ao Python
```cmd
py -m venv venv
venv\Scripts\activate
set PYTHONPATH=%CD%
```
*(Tren Linux/macOS: `source venv/bin/activate` va `export PYTHONPATH=$(pwd)`)*

### Buoc 2: Cai dat thu vien phu thuoc
```bash
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu121
pip install llama-cpp-python --extra-index-url https://abetlen.github.io/llama-cpp-python/whl/cu121
pip install -r requirements.txt
pip install --no-cache-dir numpy==1.26.4
```

### Buoc 3: Khoi dong cac dich vu co so du lieu bang Docker
Chi can chay cac dich vu ha tang (Elasticsearch, Redis, NebulaGraph), khong can chay container API/Worker:
```bash
docker compose up -d elasticsearch redis nebula-metad nebula-storaged nebula-graphd
```

Nap Schema vao NebulaGraph:
```bash
python scripts/init_nebula_schema.py
```

### Buoc 4: Khoi chay FastAPI Server
Mo mot cua so Terminal moi, vao venv va chay:
```bash
python -m app.main
```
Server se lang nghe tai: `http://localhost:8000` (Giao dien Demo Web Client truc quan tai `http://localhost:8000`, Swagger UI tai `http://localhost:8000/docs`).

### Buoc 5: Khoi chay Document Ingestion Worker
Mo cua so Terminal thu hai de chay worker nap tai lieu:
```bash
celery -A app.workers.document_worker.celery_app worker --loglevel=info -c 2 -P solo
```

### Buoc 6: Khoi chay Query Chat Worker
Mo cua so Terminal thu ba de chay worker xu ly cau hoi chat:
```bash
celery -A app.workers.query_worker.celery_query_app worker --loglevel=info -c 2 -Q chat_queries -P solo
```

---

## 8. Danh sach RESTful API Chinh

Tat ca endpoints duoc tai lieu hoa tai: `http://localhost:8000/docs`.

### 8.1. Upload tai lieu phap ly
- Endpoint: `POST /api/v1/documents/upload`
- Content-Type: `multipart/form-data`
- Body params:
  - `file`: File tai lieu (ho tro `.pdf`, `.docx`, `.txt`, `.json`).
  - `webhook_url` (tuy chon): URL de he thong ban ket qua khi xu ly xong.
- Phan hoi (Status 202 Accepted): Tranh timeout, tra ve `task_id` de theo doi.

### 8.2. Gui cau hoi tra cuu / tu van
- Endpoint: `POST /api/v1/chat/query`
- Content-Type: `application/json`
- Query param: `webhook_url` (tuy chon)
- Body:
  ```json
  {
    "query": "Muc xu phat vi pham nong do con doi voi xe may la bao nhieu?",
    "history": [
      {"role": "user", "content": "Xin chao"},
      {"role": "assistant", "content": "Chao ban, toi co the ho tro gi ve phap luat?"}
    ],
    "session_id": "session_123"
  }
  ```
- Phan hoi (Status 202 Accepted): Tra ve `task_id` trong hang doi `chat_queries`.

### 8.3. Kiem tra tien trinh cau hoi (Polling)
- Endpoint: `GET /api/v1/chat/tasks/{task_id}`
- Tra ve trang thai: `PENDING`, `PROCESSING`, `SUCCESS` (kem du lieu cau tra loi), hoac `FAILURE`.

### 8.4. Kiem tra tien trinh nap tai lieu (Polling)
- Endpoint: `GET /api/v1/documents/tasks/{task_id}`
- Tra ve trang thai: `PENDING`, `PROCESSING`, `SUCCESS` (kem thong so PhoBERT rank, so chunk, so node do thi), hoac `FAILURE`.

---

## 9. Huong dan Huan luyen lai Mo hinh PhoBERT (Fine-tuning)

Su dung khi co tap du lieu van ban phap luat moi can cap nhat mo hinh phan loai LegalRank.

Buoc 1: Bo cac file van ban vao cac thu muc tuong ung trong `data/raw_documents/` theo 13 nhom (`rank_1` den `rank_12` va `rank_khac`).

Buoc 2: Trich xuat phan Header va tao tap train/val:
```bash
python -m finetune.convert_to_jsonl
```

Buoc 3: Tang cuong du lieu (Metadata jittering, nhieu OCR):
```bash
python -m finetune.augment_data
```

Buoc 4: Chay qua trinh huan luyen:
```bash
python -m finetune.train
```

Buoc 5: Danh gia do chinh xac tren tap validation:
```bash
python -m finetune.evaluate
```

---

## 10. Kiem thu Nhanh cac Thanh phan

- Kiem tra ket noi va tim kiem tren Elasticsearch:
  ```bash
  curl -X GET "http://localhost:9200/legal_chunks_v1/_search?size=3&pretty"
  ```
- Kiem thu bo dinh tuyen va viet lai truy van:
  ```bash
  python scripts/test_retrieval_pipeline.py
  ```
- Kiem thu truy xuat do thi tri thuc tren NebulaGraph:
  ```bash
  python scripts/test_graph_flow.py
  ```


---

## Chạy trong 3 phút (bản thử của hackathon, `codebase/`)

Đây là bản được chấm (`run.py eval`, `run.py simulate`); không cần Docker hay `app/`.

```
cp .env.example .env        # điền API_KEY (hoặc OPENROUTER_API_KEY); MODEL_PROVIDER/MODEL_NAME đã có sẵn trong .env.example
python3 run.py check        # kiểm bộ câu thử + metric
python3 run.py              # hỏi thử 1 câu
python3 run.py eval --try   # 3 câu đầu, phải thấy token > 0
python3 run.py eval         # chạy cả bộ 28 câu → eval/run-N.csv, traces/run-N.jsonl
python3 run.py score eval/run-N.csv   # sau khi điền cột pass
python3 run.py simulate     # mô phỏng chi phí ≥50 phiên
```

Luồng: `codebase/agent.py` → `tools.search_legal` (từ khoá, `data/legal_chunks.jsonl`) → `codebase/ai.py` (1 lần gọi model). Nếu bị `HTTP 429` thêm `--wait 5`. Không commit `.env`.

## Phần nào thật, phần nào giả

| Thành phần | Thật / Giả | Ghi chú |
|---|---|---|
| Lời gọi AI ở quyết định trung tâm | **Thật** | `codebase/ai.py` gọi OpenRouter, model `google/gemini-2.5-flash`; token lấy từ `usage` của API. Lượt 1 chạy thật: `eval/run-4.csv` |
| Dữ liệu & công cụ tra cứu văn bản luật | **Thật nhưng nhỏ** | `codebase/tools.py` → `search_legal` tra từ khoá trong `data/legal_chunks.jsonl`: 26 đoạn từ 4 văn bản (7 điều Bộ luật Lao động 2019 — diễn đạt lại từ luatvietnam.vn; NĐ 89/2024/NĐ-CP, NĐ 239/2026/NĐ-CP và Luật 76/2025/QH15 — đọc từ bản PDF scan do nhóm cung cấp). **Chưa đối chiếu vbpl.vn/Công báo**; chưa có NĐ 81/2018 gốc. Pipeline lớn trong `app/` (Elasticsearch, NebulaGraph, PhoBERT) **chưa nối** vào `codebase/` nên `run.py eval` không dùng |
| Số người dùng và tần suất trong mô phỏng chi phí | **Giả (tự ước tính)** | `cost/personas.yaml`: chưa có khảo sát quy mô; giá model là giá tham khảo chưa đối chiếu lại |
| Bằng chứng người dùng (`evidence/`) | **Thật** | 3 phỏng vấn trực tiếp/online (`P1.md`, `P2.md`, `P3.md`) tổng hợp tại `evidence/summary.md` |

## Dùng AI vào việc gì

Nhóm sử dụng trợ lý coding AI (Antigravity/LLM) để hỗ trợ chuẩn hoá cấu trúc tài liệu (`TEAMS.md`, `canvas.md`, `spec.md`, mẫu `P1`–`P3`), rà câu hỏi phỏng vấn tránh dẫn dắt và hỗ trợ phát triển/kiểm thử mã nguồn (`app/`, `codebase/`). Thành viên nhóm tự thực hiện phỏng vấn thật và kiểm chứng số liệu/trích dẫn. Cột `pass` do Claude Code chấm lần đầu, sau đó San và Danh chấm lại (tờ chấm trong repo mới ghi 5/28 câu, `eval/README.md` mục 3). Chi tiết xem [docs/ai-usage.md](docs/ai-usage.md).
