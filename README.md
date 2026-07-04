#  Smart Phone Search — Hệ thống tìm kiếm điện thoại thông minh

> Dự án môn học — Xây dựng hệ thống tìm kiếm ngữ nghĩa cho 915 điện thoại bằng Vector Database

[![Python](https://img.shields.io/badge/Python-3.11-blue)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-green)](https://fastapi.tiangolo.com)
[![ChromaDB](https://img.shields.io/badge/ChromaDB-Vector_DB-purple)](https://trychroma.com)

---

## 🎯 Bài toán giải quyết

Các trang thương mại điện tử hiện tại yêu cầu người dùng phải biết **đúng thông số kỹ thuật** (RAM, mAh, tên chip...) mới lọc được sản phẩm. Điều này gây khó khăn cho đa số người dùng không rành công nghệ.

**Giải pháp của nhóm:** Cho phép tìm kiếm bằng ngôn ngữ tự nhiên:

| Cách tìm truyền thống | Cách tìm của hệ thống |
|---|---|
| Lọc: Pin ≥ 5000mAh, RAM ≥ 8GB | *"điện thoại pin trâu chơi game mượt"* |
| Lọc: Camera ≥ 50MP, Giá < 15tr | *"điện thoại chụp ảnh đẹp giá sinh viên"* |
| Phải biết tên chip Snapdragon | *"flagship mạnh nhất 2024"* |

---

## 🏗️ Kiến trúc hệ thống

```
┌─────────────────────────────────────────────────────────────┐
│                     LUỒNG DỮ LIỆU                           │
└─────────────────────────────────────────────────────────────┘

  [phones_clean.csv]          [Người dùng nhập query]
        │                              │
        ▼                              ▼
  Tạo description          Embed query thành vector
  cho từng máy      ──▶   (cùng model AI)
        │                              │
        ▼                              ▼
  Sentence Transformer    ┌────────────────────┐
  paraphrase-multilingual │   ChromaDB         │◀── Cosine Similarity
  MiniLM-L12-v2           │   915 vectors      │──▶ Top-K kết quả
        │                 │   × 384 chiều      │
        └────────────────▶└────────────────────┘
                                      │
                              ┌───────▼────────┐
                              │  FastAPI        │
                              │  /search API    │
                              └───────┬─────────┘
                                      │
                        ┌─────────────▼──────────────┐
                        │  Giao diện tìm kiếm         │
                        │  (Web HTML / Desktop tkinter)│
                        └────────────────────────────┘
```

---

## 📁 Cấu trúc dự án

```
smart-phone-search/
│
├── data/
│   ├── phones_clean.csv              # 915 điện thoại đã làm sạch
│   └── chroma_db/                    # Vector DB (tự sinh khi chạy notebook)
│
├── notebooks/
│   ├── 02_data_processing.ipynb      # Bước 1: Làm sạch dữ liệu
│   └── 03_vector_embedding.ipynb     # Bước 2: Build Vector DB ⭐ chạy trước
│
├── src/
│   ├── 03_api_server.py              # Bước 3: FastAPI Backend
│   ├── 04_index.html                 # Bước 4: Giao diện Web
│   └── Giaodien.py                   # Giao diện Desktop (tkinter, demo độc lập)
│
├── requirements.txt
└── README.md
```

---

## ⚙️ Hướng dẫn cài đặt & Chạy

### Yêu cầu
- Python 3.11
- pip

### Bước 1: Clone và cài thư viện

```bash
git clone https://github.com/nghiale7645-spec/smart-phone-search.git
cd smart-phone-search

python -m venv venv
source venv/bin/activate        # Mac/Linux
# venv\Scripts\activate         # Windows

pip install -r requirements.txt
```

### Bước 2: Build Vector Database (chạy 1 lần duy nhất)

Mở Jupyter Notebook và chạy toàn bộ file:

```
notebooks/03_vector_embedding.ipynb
```

> **Lưu ý:** Kernel → Restart Kernel → Run All  
> Thời gian: khoảng 2–3 phút  
> Kết quả: thư mục `data/chroma_db/` được tạo tự động

### Bước 3: Khởi động API Server

```bash
uvicorn src.03_api_server:app --reload --port 8000
```

Kiểm tra tại: [http://localhost:8000/docs](http://localhost:8000/docs)

### Bước 4a: Mở giao diện Web

Mở file `src/04_index.html` trong trình duyệt  
*(dùng Live Server trong VS Code để tránh lỗi CORS)*

### Bước 4b: Chạy giao diện Desktop (không cần server)

```bash
python src/Giaodien.py
```

> Giao diện Desktop chạy độc lập với dữ liệu mẫu, không cần khởi động API.

---

## 🔌 API Endpoints

**Base URL:** `http://localhost:8000`

| Method | Endpoint | Mô tả |
|--------|----------|-------|
| GET | `/health` | Kiểm tra server đang chạy |
| GET | `/brands` | Danh sách thương hiệu trong DB |
| GET | `/search` | Tìm kiếm điện thoại |

### Tham số `/search`

| Tham số | Kiểu | Bắt buộc | Mô tả |
|---------|------|----------|-------|
| `q` | string | ✅ | Câu truy vấn ngôn ngữ tự nhiên |
| `limit` | int | ❌ | Số kết quả (mặc định 5, tối đa 20) |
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
      "ram_gb": 8.0
    }
  ]
}
```

---

## 🧪 Kết quả thực nghiệm

### Ví dụ truy vấn thực tế

| Query người dùng nhập | Kết quả #1 | Độ phù hợp |
|---|---|---|
| `điện thoại pin trâu nhất` | Samsung Galaxy M55 (6000 mAh) | 92% |
| `flagship camera tốt nhất 2024` | Samsung Galaxy S24 Ultra | 91% |
| `gaming phone RAM 12GB` | ASUS ROG Phone 8 | 89% |
| `iPhone mới nhất` | Apple iPhone 16 Pro Max | 96% |
| `điện thoại giá rẻ cho sinh viên` | Xiaomi Redmi 13C | 88% |
| `selfie đẹp mỏng nhẹ` | Vivo V29 Pro | 85% |

### So sánh với tìm kiếm truyền thống

| Tiêu chí | Lọc bộ lọc tĩnh | Vector Search (nhóm) |
|---|---|---|
| Cách dùng | Chọn từng thông số | Gõ mô tả tự nhiên |
| Hiểu ngữ nghĩa | ❌ Không | ✅ Có |
| Tiếng Việt | ❌ Không | ✅ Có |
| Kết quả linh hoạt | ❌ Cứng nhắc | ✅ Theo ngữ cảnh |
| Phù hợp người không rành kỹ thuật | ❌ | ✅ |

---

## 🛠️ Tech Stack

| Thành phần | Công nghệ | Mô tả |
|---|---|---|
| Embedding Model | `paraphrase-multilingual-MiniLM-L12-v2` | Hỗ trợ 50+ ngôn ngữ, offline |
| Vector Database | ChromaDB | Persistent local, cosine similarity |
| Backend API | FastAPI + Uvicorn | REST API, Swagger UI tự động |
| Giao diện Web | HTML/CSS/JS thuần | Không cần framework |
| Giao diện Desktop | Python tkinter | Chạy độc lập |
| Xử lý dữ liệu | pandas, numpy | Làm sạch 915 điện thoại |

---

## 📦 requirements.txt

```
torch==2.2.0
sentence-transformers==2.7.0
transformers==4.40.2
chromadb
fastapi
uvicorn
pandas
numpy
tqdm
```

---

## 🚀 Hướng phát triển

- [ ] Kết nối giao diện Desktop với ChromaDB thật (thay dữ liệu mẫu)
- [ ] Thêm hình ảnh điện thoại từ API bên ngoài
- [ ] Deploy lên cloud (Railway / Render) để demo không cần chạy local
- [ ] So sánh song song 2 điện thoại
- [ ] Thêm lịch sử tìm kiếm

---

## 👥 Nhóm thực hiện

| Thành viên | Vai trò |
|---|---|
| Nghĩa Lê | System Integrator — API Backend, Vector DB |
| *(Thành viên 2)* | UI Developer — Giao diện |
| *(Thành viên 3)* | Data Analyst — Phân tích dữ liệu |
| *(Thành viên 4)* | QC & Testing |
| *(Thành viên 5)* | PM & Báo cáo tổng hợp |

**GitHub:** https://github.com/nghiale7645-spec/smart-phone-search  
**API Docs:** http://127.0.0.1:8000/docs

---

*Dự án môn học — Hệ thống tìm kiếm thông minh*