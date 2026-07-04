"""
ỨNG DỤNG TÌM KIẾM ĐIỆN THOẠI
----------------------------
Cho phép người dùng:
- Tìm kiếm điện thoại bằng mô tả tự nhiên (ví dụ: "điện thoại chụp ảnh đẹp pin trâu")
- Lọc theo thương hiệu, khoảng giá, dung lượng RAM

Cách chạy:
    python tim_kiem_dien_thoai.py

Không cần cài thêm thư viện ngoài (chỉ dùng tkinter có sẵn trong Python).
"""

import tkinter as tk
from tkinter import ttk, messagebox
import re


# ==============================================================
# 1. DỮ LIỆU MẪU - danh sách điện thoại
#    Bạn có thể thay bằng dữ liệu thật (đọc từ file CSV/JSON/DB)
# ==============================================================
PHONES = [
    {
        "ten": "iPhone 15 Pro Max",
        "thuong_hieu": "Apple",
        "gia": 32000000,
        "ram": 8,
        "mo_ta": "Chụp ảnh đẹp, camera chuyên nghiệp, hiệu năng mạnh mẽ, cao cấp, chơi game mượt"
    },
    {
        "ten": "iPhone 13",
        "thuong_hieu": "Apple",
        "gia": 15000000,
        "ram": 4,
        "mo_ta": "Pin trâu, camera tốt, thiết kế nhỏ gọn, giá tầm trung"
    },
    {
        "ten": "Samsung Galaxy S24 Ultra",
        "thuong_hieu": "Samsung",
        "gia": 29000000,
        "ram": 12,
        "mo_ta": "Camera zoom xa cực tốt, bút S-Pen, màn hình đẹp, hiệu năng cao cấp chơi game mượt"
    },
    {
        "ten": "Samsung Galaxy A54",
        "thuong_hieu": "Samsung",
        "gia": 8500000,
        "ram": 8,
        "mo_ta": "Giá rẻ, pin trâu, camera ổn cho chụp ảnh hàng ngày, học sinh sinh viên"
    },
    {
        "ten": "Xiaomi Redmi Note 13",
        "thuong_hieu": "Xiaomi",
        "gia": 5500000,
        "ram": 6,
        "mo_ta": "Giá rẻ, pin trâu, phù hợp học sinh sinh viên, cấu hình cơ bản"
    },
    {
        "ten": "Xiaomi 14",
        "thuong_hieu": "Xiaomi",
        "gia": 18000000,
        "ram": 12,
        "mo_ta": "Camera Leica chụp ảnh đẹp, hiệu năng mạnh chơi game mượt, sạc nhanh"
    },
    {
        "ten": "Oppo Reno 11",
        "thuong_hieu": "Oppo",
        "gia": 10500000,
        "ram": 8,
        "mo_ta": "Camera selfie đẹp, thiết kế thời trang, pin trâu"
    },
    {
        "ten": "Oppo A78",
        "thuong_hieu": "Oppo",
        "gia": 6000000,
        "ram": 8,
        "mo_ta": "Giá rẻ, pin trâu, dùng cơ bản, học sinh sinh viên"
    },
    {
        "ten": "Vivo V29",
        "thuong_hieu": "Vivo",
        "gia": 9500000,
        "ram": 8,
        "mo_ta": "Camera chân dung đẹp, chụp ảnh selfie ấn tượng, thiết kế mỏng nhẹ"
    },
    {
        "ten": "Vivo Y36",
        "thuong_hieu": "Vivo",
        "gia": 5000000,
        "ram": 8,
        "mo_ta": "Giá rẻ, pin trâu, phù hợp học sinh sinh viên"
    },
]

# Từ khóa đồng nghĩa để hiểu mô tả tự nhiên tốt hơn
TU_KHOA_MO_RONG = {
    "chụp ảnh đẹp": ["camera", "chụp ảnh", "ảnh đẹp"],
    "pin trâu": ["pin trâu", "pin khỏe", "pin lâu"],
    "chơi game": ["chơi game", "hiệu năng", "mượt"],
    "giá rẻ": ["giá rẻ", "rẻ", "sinh viên", "học sinh"],
    "cao cấp": ["cao cấp", "flagship", "chuyên nghiệp"],
    "selfie": ["selfie", "chân dung"],
}


def chuan_hoa(text: str) -> str:
    """Chuẩn hóa chuỗi: chữ thường, bỏ khoảng trắng thừa."""
    return re.sub(r"\s+", " ", text.strip().lower())


def tinh_diem_phu_hop(mo_ta_tim: str, dien_thoai: dict) -> int:
    """
    Tính điểm phù hợp giữa mô tả tự nhiên người dùng nhập
    và mô tả của từng điện thoại (đếm số từ khóa trùng khớp).
    """
    if not mo_ta_tim:
        return 0

    mo_ta_tim = chuan_hoa(mo_ta_tim)
    noi_dung_dt = chuan_hoa(dien_thoai["ten"] + " " + dien_thoai["mo_ta"])

    diem = 0
    tu_tim = mo_ta_tim.split()

    # Cộng điểm nếu từng từ trong câu tìm xuất hiện trong mô tả điện thoại
    for tu in tu_tim:
        if tu in noi_dung_dt:
            diem += 1

    # Cộng điểm thêm nếu khớp cụm từ khóa mở rộng (đồng nghĩa)
    for cum_goc, dong_nghia in TU_KHOA_MO_RONG.items():
        if any(dn in mo_ta_tim for dn in dong_nghia):
            if any(dn in noi_dung_dt for dn in dong_nghia):
                diem += 2

    return diem


# ==============================================================
# 2. GIAO DIỆN CHÍNH
# ==============================================================
class UngDungTimKiemDienThoai(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Tìm kiếm điện thoại")
        self.geometry("900x600")
        self.minsize(760, 520)
        self.configure(bg="#f4f6f9")

        self._tao_style()
        self._tao_giao_dien()
        self._tim_kiem()  # hiển thị toàn bộ danh sách lúc mới mở

    # ---------------------- STYLE ----------------------
    def _tao_style(self):
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        style.configure("TFrame", background="#f4f6f9")
        style.configure("TLabel", background="#f4f6f9", font=("Segoe UI", 10))
        style.configure("Header.TLabel", font=("Segoe UI", 18, "bold"), foreground="#1a1a2e")
        style.configure("TButton", font=("Segoe UI", 10, "bold"), padding=6)
        style.configure(
            "Treeview",
            font=("Segoe UI", 10),
            rowheight=28,
            background="white",
            fieldbackground="white",
        )
        style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"))

    # ---------------------- GIAO DIỆN ----------------------
    def _tao_giao_dien(self):
        # ----- Tiêu đề -----
        khung_tieu_de = ttk.Frame(self)
        khung_tieu_de.pack(fill="x", padx=20, pady=(15, 5))
        ttk.Label(khung_tieu_de, text="📱 Tìm kiếm điện thoại", style="Header.TLabel").pack(anchor="w")
        ttk.Label(
            khung_tieu_de,
            text="Nhập mô tả tự nhiên (VD: 'điện thoại chụp ảnh đẹp pin trâu') và chọn thêm bộ lọc bên dưới.",
        ).pack(anchor="w", pady=(2, 0))

        # ----- Ô tìm kiếm -----
        khung_tim_kiem = ttk.Frame(self)
        khung_tim_kiem.pack(fill="x", padx=20, pady=10)

        self.o_tim_kiem = ttk.Entry(khung_tim_kiem, font=("Segoe UI", 11))
        self.o_tim_kiem.pack(side="left", fill="x", expand=True, ipady=5)
        self.o_tim_kiem.bind("<Return>", lambda e: self._tim_kiem())

        ttk.Button(khung_tim_kiem, text="🔍 Tìm kiếm", command=self._tim_kiem).pack(side="left", padx=(10, 0))
        ttk.Button(khung_tim_kiem, text="Xóa lọc", command=self._xoa_loc).pack(side="left", padx=(6, 0))

        # ----- Bộ lọc -----
        khung_loc = ttk.Frame(self)
        khung_loc.pack(fill="x", padx=20, pady=(0, 10))

        # Lọc thương hiệu
        ttk.Label(khung_loc, text="Thương hiệu:").grid(row=0, column=0, sticky="w", padx=(0, 5))
        danh_sach_thuong_hieu = ["Tất cả"] + sorted({p["thuong_hieu"] for p in PHONES})
        self.bien_thuong_hieu = tk.StringVar(value="Tất cả")
        cbo_thuong_hieu = ttk.Combobox(
            khung_loc, textvariable=self.bien_thuong_hieu, values=danh_sach_thuong_hieu,
            state="readonly", width=14
        )
        cbo_thuong_hieu.grid(row=0, column=1, padx=(0, 20))
        cbo_thuong_hieu.bind("<<ComboboxSelected>>", lambda e: self._tim_kiem())

        # Lọc khoảng giá
        ttk.Label(khung_loc, text="Khoảng giá:").grid(row=0, column=2, sticky="w", padx=(0, 5))
        self.bien_gia = tk.StringVar(value="Tất cả")
        muc_gia = [
            "Tất cả",
            "Dưới 7 triệu",
            "7 - 15 triệu",
            "15 - 25 triệu",
            "Trên 25 triệu",
        ]
        cbo_gia = ttk.Combobox(khung_loc, textvariable=self.bien_gia, values=muc_gia, state="readonly", width=16)
        cbo_gia.grid(row=0, column=3, padx=(0, 20))
        cbo_gia.bind("<<ComboboxSelected>>", lambda e: self._tim_kiem())

        # Lọc RAM
        ttk.Label(khung_loc, text="RAM tối thiểu:").grid(row=0, column=4, sticky="w", padx=(0, 5))
        self.bien_ram = tk.StringVar(value="Tất cả")
        muc_ram = ["Tất cả", "4 GB", "6 GB", "8 GB", "12 GB"]
        cbo_ram = ttk.Combobox(khung_loc, textvariable=self.bien_ram, values=muc_ram, state="readonly", width=10)
        cbo_ram.grid(row=0, column=5)
        cbo_ram.bind("<<ComboboxSelected>>", lambda e: self._tim_kiem())

        # ----- Bảng kết quả -----
        khung_bang = ttk.Frame(self)
        khung_bang.pack(fill="both", expand=True, padx=20, pady=(0, 15))

        cot = ("ten", "thuong_hieu", "gia", "ram", "mo_ta")
        self.bang = ttk.Treeview(khung_bang, columns=cot, show="headings")
        self.bang.heading("ten", text="Tên điện thoại")
        self.bang.heading("thuong_hieu", text="Thương hiệu")
        self.bang.heading("gia", text="Giá (VNĐ)")
        self.bang.heading("ram", text="RAM")
        self.bang.heading("mo_ta", text="Mô tả")

        self.bang.column("ten", width=170)
        self.bang.column("thuong_hieu", width=100, anchor="center")
        self.bang.column("gia", width=110, anchor="e")
        self.bang.column("ram", width=60, anchor="center")
        self.bang.column("mo_ta", width=320)

        thanh_cuon = ttk.Scrollbar(khung_bang, orient="vertical", command=self.bang.yview)
        self.bang.configure(yscrollcommand=thanh_cuon.set)

        self.bang.pack(side="left", fill="both", expand=True)
        thanh_cuon.pack(side="right", fill="y")

        # ----- Thanh trạng thái -----
        self.bien_trang_thai = tk.StringVar(value="")
        ttk.Label(self, textvariable=self.bien_trang_thai, foreground="#555").pack(
            fill="x", padx=20, pady=(0, 10)
        )

    # ---------------------- XỬ LÝ LOGIC ----------------------
    def _loc_theo_gia(self, gia: int, muc: str) -> bool:
        if muc == "Tất cả":
            return True
        if muc == "Dưới 7 triệu":
            return gia < 7_000_000
        if muc == "7 - 15 triệu":
            return 7_000_000 <= gia <= 15_000_000
        if muc == "15 - 25 triệu":
            return 15_000_000 <= gia <= 25_000_000
        if muc == "Trên 25 triệu":
            return gia > 25_000_000
        return True

    def _loc_theo_ram(self, ram: int, muc: str) -> bool:
        if muc == "Tất cả":
            return True
        ram_toi_thieu = int(muc.replace(" GB", ""))
        return ram >= ram_toi_thieu

    def _tim_kiem(self):
        mo_ta_nguoi_dung = self.o_tim_kiem.get()
        thuong_hieu_chon = self.bien_thuong_hieu.get()
        gia_chon = self.bien_gia.get()
        ram_chon = self.bien_ram.get()

        ket_qua = []
        for dt in PHONES:
            if thuong_hieu_chon != "Tất cả" and dt["thuong_hieu"] != thuong_hieu_chon:
                continue
            if not self._loc_theo_gia(dt["gia"], gia_chon):
                continue
            if not self._loc_theo_ram(dt["ram"], ram_chon):
                continue

            diem = tinh_diem_phu_hop(mo_ta_nguoi_dung, dt)
            # Nếu người dùng có nhập mô tả nhưng điểm = 0 -> loại
            if mo_ta_nguoi_dung.strip() and diem == 0:
                continue

            ket_qua.append((diem, dt))

        # Sắp xếp theo điểm phù hợp giảm dần (liên quan nhất lên đầu)
        ket_qua.sort(key=lambda x: x[0], reverse=True)

        # Cập nhật bảng
        for hang in self.bang.get_children():
            self.bang.delete(hang)

        for diem, dt in ket_qua:
            self.bang.insert(
                "", "end",
                values=(
                    dt["ten"],
                    dt["thuong_hieu"],
                    f"{dt['gia']:,}".replace(",", "."),
                    f"{dt['ram']} GB",
                    dt["mo_ta"],
                )
            )

        self.bien_trang_thai.set(f"Tìm thấy {len(ket_qua)} điện thoại phù hợp.")

        if not ket_qua:
            messagebox.showinfo("Không có kết quả", "Không tìm thấy điện thoại phù hợp với yêu cầu của bạn.")

    def _xoa_loc(self):
        self.o_tim_kiem.delete(0, tk.END)
        self.bien_thuong_hieu.set("Tất cả")
        self.bien_gia.set("Tất cả")
        self.bien_ram.set("Tất cả")
        self._tim_kiem()


if __name__ == "__main__":
    app = UngDungTimKiemDienThoai()
    app.mainloop()
