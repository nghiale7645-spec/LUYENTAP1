# 📱 Smart Phone Search — Hệ thống tìm kiếm điện thoại thông minh

> Dự án môn học — Xây dựng hệ thống tìm kiếm ngữ nghĩa cho 915 điện thoại bằng Vector Database & AI Embedding

[![Python](https://img.shields.io/badge/Python-3.11-blue)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-green)](https://fastapi.tiangolo.com)
[![ChromaDB](https://img.shields.io/badge/ChromaDB-Vector_DB-purple)](https://trychroma.com)
[![SentenceTransformers](https://img.shields.io/badge/SentenceTransformers-2.7.0-orange)](https://sbert.net)

---

## 🎯 Bài toán giải quyết

Các trang thương mại điện tử hiện tại yêu cầu người dùng phải biết **đúng thông số kỹ thuật** (RAM, mAh, tên chip...) mới lọc được sản phẩm. Điều này gây khó khăn cho đa số người dùng không rành công nghệ.

**Giải pháp:** Cho phép tìm kiếm bằng ngôn ngữ tự nhiên (tiếng Việt & tiếng Anh):

| Cách tìm truyền thống | Cách tìm của hệ thống |
|---|---|
| Lọc: Pin ≥ 5000mAh, RAM ≥ 8GB | *"điện thoại pin trâu chơi game mượt"* |
| Lọc: Camera ≥ 50MP, Giá < 15tr | *"điện thoại chụp ảnh đẹp giá sinh viên"* |
| Phải biết tên chip Snapdragon | *"flagship mạnh nhất 2024"* |

---

## 🏗️ Kiến trúc hệ thống

```
[Mobiles_Dataset_2025.csv]
        │
        ▼
  cleandata.py — Làm sạch → phones_clean.csv (915 điện thoại, 18 cột)
        │
        ▼
  02_vector_embedding.ipynb
  → Tạo description cho từng máy
  → Model AI: paraphrase-multilingual-MiniLM-L12-v2
  → Vector 384 chiều × 915 máy
  → Lưu vào ChromaDB (data/chroma_db/)
        │
        ├─────────────────────────────────────┐
        ▼                                     ▼
  03_api_server.py                     frontend.py
  FastAPI — /search, /brands, /health  tkinter — demo offline
        │
        ▼
  04_index.html — Giao diện Web
  Tab Tìm kiếm + Tab Kiểm thử 22 TC
```

**Luồng tìm kiếm:**
1. Người dùng nhập câu truy vấn trên Web
2. API embed câu truy vấn → vector 384 chiều (cùng model AI)
3. ChromaDB so sánh cosine similarity với 915 vector
4. Trả về top-K điện thoại phù hợp nhất + điểm %

---

## 📁 Cấu trúc dự án

```
smart-phone-search/
│
├── data/
│   ├── Mobiles_Dataset_2025.csv      # Dữ liệu thô gốc
│   ├── phones_clean.csv              # 915 điện thoại đã làm sạch (18 cột)
│   └── chroma_db/                    # Vector DB — tự sinh, không commit lên Git
│
├── notebooks/
│   └── 02_vector_embedding.ipynb     # ⭐ Build ChromaDB — chạy trước tiên
│
├── src/
│   └── 04_index.html                 # Giao diện Web (Tìm kiếm + 22 Test Case)
│
├── 03_api_server.py                  # FastAPI Backend
├── cleandata.py                      # Script làm sạch dữ liệu
├── frontend.py                       # Giao diện Desktop tkinter (demo offline)
├── requirements.txt
└── README.md
```

---

## ⚙️ Cài đặt & Chạy

### Yêu cầu hệ thống
- Python 3.11+
- RAM: 8GB+ (khuyến nghị 16GB để load model AI)
- Dung lượng: ~2GB (model + ChromaDB)
- Internet: cần cho lần đầu tải model (~420MB)

### Bước 1 — Clone và cài thư viện

```bash
git clone https://github.com/nghiale7645-spec/smart-phone-search.git
cd smart-phone-search

python -m venv venv
source venv/bin/activate        # Mac/Linux
# venv\Scripts\activate         # Windows

pip install -r requirements.txt
```

> **Fix lỗi PyTorch + NumPy** (nếu gặp lỗi khi chạy):
> ```bash
> pip install torch==2.2.0 sentence-transformers==2.7.0 transformers==4.40.2 'numpy<2'
> ```
> Sau đó **Restart Kernel** và chạy lại.

### Bước 2 — Làm sạch dữ liệu *(nếu chưa có phones_clean.csv)*

```bash
python cleandata.py
```

> Đọc `data/Mobiles_Dataset_2025.csv` → xuất `data/phones_clean.csv` (915 dòng, 18 cột).

### Bước 3 — Build Vector Database *(chạy 1 lần duy nhất)*

```bash
jupyter notebook notebooks/02_vector_embedding.ipynb
```

> **Kernel → Restart Kernel → Run All**
> Khoảng 2–3 phút. Kết quả: `data/chroma_db/` được tạo tự động.

Kiểm tra:
```bash
python -c "import pandas as pd; df = pd.read_csv('data/phones_clean.csv'); print(len(df), 'dòng')"
# → 915 dòng
```

### Bước 4 — Khởi động API Server

```bash
uvicorn 03_api_server:app --reload --port 8000
```

Kiểm tra tại: [http://localhost:8000/docs](http://localhost:8000/docs) — Swagger UI tự động

Server sẵn sàng khi thấy:
```
✅ Sẵn sàng! 915 điện thoại trong DB
INFO: Uvicorn running on http://127.0.0.1:8000
```

### Bước 5 — Mở giao diện Web

Mở `src/04_index.html` bằng **Live Server** trong VS Code:
- Click phải → **Open with Live Server**
- Trình duyệt mở tại `http://127.0.0.1:5500/src/04_index.html`
- Dot xanh ● ở góc trên = đã kết nối API

### Bước 5b — Giao diện Desktop *(không cần server)*

```bash
python frontend.py
```

> Chạy offline với dữ liệu mẫu, tìm kiếm bằng đếm từ khóa. Không kết nối ChromaDB.

---

## 🔌 API Endpoints

**Base URL:** `http://localhost:8000`

| Method | Endpoint | Mô tả |
|--------|----------|-------|
| GET | `/health` | Kiểm tra server + số điện thoại trong DB |
| GET | `/brands` | Danh sách thương hiệu |
| GET | `/search` | Tìm kiếm ngôn ngữ tự nhiên |

### Tham số `/search`

| Tham số | Kiểu | Bắt buộc | Mô tả |
|---------|------|----------|-------|
| `q` | string | ✅ | Câu truy vấn (tiếng Việt hoặc Anh) |
| `limit` | int | ❌ | Số kết quả, mặc định 5, tối đa 20 |
| `brand` | string | ❌ | Lọc theo thương hiệu |
| `max_price` | float | ❌ | Giá tối đa (USD) |
| `min_price` | float | ❌ | Giá tối thiểu (USD) |
| `min_ram` | float | ❌ | RAM tối thiểu (GB) |

**Ví dụ:**
```
GET /search?q=điện thoại pin trâu&brand=Samsung&max_price=600&limit=5
```

**Response mẫu:**
```json
{
  "query": "điện thoại pin trâu",
  "total": 5,
  "results": [
    {
      "rank": 1,
      "score": 0.923,
      "brand": "Samsung",
      "model": "Galaxy M55",
      "battery": 6000.0,
      "price_usd": 349.0,
      "ram_gb": 8.0,
      "processor": "Snapdragon 7 Gen 1"
    }
  ]
}
```

---

## 🧪 Kiểm thử hệ thống (22 Test Cases)

Hệ thống được kiểm thử trực tiếp trên giao diện Web — tab **🧪 Kiểm thử**.

Nhấn **▶ Chạy 22 Test Case** để chạy tất cả test tự động, kết quả hiển thị realtime.

### Phân nhóm test case

| Nhóm | Số TC | Mô tả |
|------|-------|-------|
| Môi trường | 2 | API chạy, DB có đúng 915 máy |
| Dữ liệu | 2 | /brands hoạt động, có đủ hãng lớn |
| Embedding | 3 | /search phản hồi, score đúng khoảng, limit đúng |
| ChromaDB | 2 | Truy vấn trả kết quả, metadata đầy đủ |
| Tìm kiếm | 6 | Tiếng Việt, tiếng Anh, các loại query |
| Filter | 4 | Lọc brand, price, RAM, kết hợp |
| Response | 3 | Cấu trúc JSON, rank, thứ tự score |
| **Tổng** | **22** | |

### Kết quả thực nghiệm

| Query | Kết quả #1 | Điểm phù hợp |
|-------|-----------|--------------|
| `điện thoại pin trâu nhất` | Samsung Galaxy M55 (6000 mAh) | 92% |
| `best camera flagship 2024` | Samsung Galaxy S24 Ultra | 91% |
| `gaming phone RAM cao` | ASUS ROG Phone 8 | 89% |
| `iPhone mới nhất 2024` | Apple iPhone 16 Pro Max | 96% |
| `điện thoại giá rẻ cho sinh viên` | Xiaomi Redmi 13C | 88% |
| `budget phone good battery life` | Realme C67 | 86% |

### Bug đã phát hiện

| ID | Mức độ | Mô tả | Cách xử lý |
|----|--------|-------|-----------|
| BUG-01 | Major | Query "pin trâu" đôi khi trả thiết bị giá $39,622 (outlier) | Dùng `max_price` filter |
| BUG-02 | Major | "flagship camera 2024" đôi khi ra Oppo tầm trung | Cải thiện description text |
| BUG-03 | Major | Dataset chứa tablet (Huawei MatePad) lẫn điện thoại | Cần lọc loại thiết bị |
| BUG-04 | Minor | "iPhone mới nhất" đôi khi xếp iPhone 13 trước 16 | Chấp nhận, iPhone 16 vẫn top 3 |
| BUG-05 | Minor | TqdmWarning thiếu ipywidgets | Không ảnh hưởng kết quả |

---

## 🧹 Quy trình làm sạch dữ liệu

**File:** `cleandata.py` | **Input:** `Mobiles_Dataset_2025.csv` | **Output:** `phones_clean.csv`

| Thông tin | Giá trị |
|-----------|---------|
| Dòng ban đầu | 930 |
| Dòng trùng lặp loại bỏ | 15 |
| **Dòng sau làm sạch** | **915** |
| Cột thô | 15 |
| Cột sau xử lý | 18 |

**Các bước xử lý:**

| Cột thô | Giá trị thô | Sau làm sạch |
|---------|------------|-------------|
| `Mobile Weight` | `"174g"` | `174.0` (float) |
| `Battery Capacity` | `"3,600mAh"` | `3600.0` |
| `Screen Size` | `"6.1 inches"` | `6.1` |
| `RAM` | `"8GB / 12GB"` | `RAM_GB=8.0`, `RAM_Variants="8GB/12GB"` |
| `Back Camera` | `"50MP + 12MP + 5MP"` | `primary=50.0`, `lens_count=3` |
| `Launched Price (USA)` | `"USD 799"` | `799.0` |

**Thống kê tập dữ liệu sạch:**

| Chỉ số | Giá trị |
|--------|---------|
| Tổng điện thoại | 915 |
| Số thương hiệu | 19 hãng |
| Năm ra mắt | 2014 – 2025 |
| Giá USD | $79 – $39,622 |
| Dung lượng pin | 2,000 – 11,200 mAh |
| Camera sau | 2 – 200 MP |

---

## 🛠️ Tech Stack

| Thành phần | Công nghệ | Vai trò |
|---|---|---|
| Embedding Model | `paraphrase-multilingual-MiniLM-L12-v2` | Chuyển văn bản → vector 384 chiều, hỗ trợ 50+ ngôn ngữ |
| Vector Database | ChromaDB (persistent) | Lưu trữ và tìm kiếm cosine similarity |
| Deep Learning | PyTorch 2.2 + Sentence Transformers 2.7 | Chạy model AI |
| API Backend | FastAPI + Uvicorn | REST API, Swagger UI tự động |
| Giao diện Web | HTML / CSS / JS thuần | Tab tìm kiếm + tab 22 test case |
| Giao diện Desktop | Python tkinter | Demo offline không cần server |
| Xử lý dữ liệu | pandas, numpy | Làm sạch 915 điện thoại |

---

## 📦 requirements.txt

```
pandas
sentence-transformers
chromadb
langchain
fastapi
uvicorn
torch==2.2.0
transformers==4.40.2
numpy<2
```

---

## ⚠️ Lưu ý quan trọng

- **Phải build ChromaDB trước** khi khởi động API — nếu không lỗi `Collection 'phones' does not exist`
- **Giao diện Web** cần Live Server — mở file HTML trực tiếp sẽ lỗi CORS
- **`frontend.py`** dùng 10 máy mẫu, tìm kiếm đếm từ khóa — **không kết nối ChromaDB**
- **`data/chroma_db/`** đã thêm vào `.gitignore` — không commit vì dung lượng lớn
- Nếu xoá và build lại ChromaDB: `rm -rf data/chroma_db/` rồi Run All notebook

---

## 🚀 Hướng phát triển

- [ ] Kết nối `frontend.py` với ChromaDB thật (thay dữ liệu mẫu)
- [ ] Lọc loại thiết bị — chỉ giữ điện thoại, bỏ tablet
- [ ] Thêm hình ảnh điện thoại từ API bên ngoài
- [ ] Deploy lên cloud (Railway / Render)
- [ ] So sánh 2 điện thoại cạnh nhau
- [ ] Cập nhật dữ liệu real-time từ thị trường

---

## 👥 Nhóm thực hiện

| Thành viên | Vai trò | Đóng góp chính |
|---|---|---|
| Nghĩa Lê | System Integrator | API Backend, Vector DB, ChromaDB, kiến trúc hệ thống |
| Nguyễn Minh Quân | UI Developer | Giao diện Web (04_index.html + 22 TC), giao diện Desktop |
| Trần Huỳnh Khang | Data Analyst | Làm sạch dữ liệu (cleandata.py), phân tích 915 điện thoại |
| Nguyễn Hồ An Khang | QC & Testing | Thiết kế và chạy 22 test case, phát hiện 5 bug |
| Nguyễn Phúc Khang | PM & Báo cáo | Tổng hợp báo cáo, quản lý tiến độ, README |

**GitHub:** https://github.com/nghiale7645-spec/smart-phone-search
**API Docs:** http://127.0.0.1:8000/docs

---

*Dự án môn học — Hệ thống tìm kiếm thông minh | TP. Hồ Chí Minh, 2026*