"""
Script làm sạch dữ liệu từ Mobiles_Dataset__2025_.csv
Đầu vào : dữ liệu thô, các cột số bị lẫn đơn vị/ký tự dưới dạng text
Đầu ra  : phones_clean_output.csv với các cột số đã tách đúng kiểu dữ liệu
"""

import pandas as pd
import re
import numpy as np

# ---------- 1. Đọc dữ liệu thô ----------
INPUT_FILE = "data/Mobiles_Dataset_2025.csv"
OUTPUT_FILE = "data/phones_clean.csv"

df = pd.read_csv(INPUT_FILE, encoding="latin1")

print(f"Số dòng ban đầu: {len(df)}")

# ---------- 2. Loại bỏ các dòng trùng lặp hoàn toàn ----------
before = len(df)
df = df.drop_duplicates().reset_index(drop=True)
print(f"Đã loại bỏ {before - len(df)} dòng trùng lặp")


# ---------- 3. Các hàm helper để tách số từ chuỗi ----------

def extract_number(value):
    """Lấy số thực (float) đầu tiên xuất hiện trong chuỗi, bỏ dấu phẩy ngăn cách nghìn."""
    if pd.isna(value):
        return np.nan
    s = str(value).replace(",", "")
    match = re.search(r"-?\d+\.?\d*", s)
    return float(match.group()) if match else np.nan


def clean_weight(value):
    """'174g' -> 174.0"""
    return extract_number(value)


def clean_screen_size(value):
    """'6.1 inches' -> 6.1"""
    return extract_number(value)


def clean_battery(value):
    """'3,600mAh' -> 3600.0"""
    return extract_number(value)


def clean_ram(value):
    """
    '6GB'        -> ram_gb=6.0,  variants='6GB'
    '8GB / 12GB' -> ram_gb=8.0 (lấy giá trị nhỏ nhất/đầu tiên), variants='8GB / 12GB'
    """
    if pd.isna(value):
        return np.nan, np.nan
    s = str(value)
    numbers = re.findall(r"\d+\.?\d*", s)
    first_val = float(numbers[0]) if numbers else np.nan
    return first_val, s.strip()


def clean_price(value):
    """'PKR 224,999' -> 224999.0 ; 'USD 799' -> 799.0"""
    return extract_number(value)


def clean_camera(value):
    """
    Tách thông tin camera thành:
      - primary_mp: MP của ống kính chính (số đầu tiên)
      - lens_count: số lượng ống kính
    Ví dụ:
      '48MP'               -> (48.0, 1)
      '50MP + 12MP'        -> (50.0, 2)
      '20MP+8MP'           -> (20.0, 2)
      '12MP / 4K'          -> (12.0, 1)   # '4K' không phải ống kính thêm
      'Dual 32MP'          -> (32.0, 2)   # 'Dual' nghĩa là 2 ống kính
    """
    if pd.isna(value):
        return np.nan, np.nan, np.nan

    s = str(value).strip()
    raw = s

    # Đếm số ống kính dựa trên số lượng "...MP" xuất hiện
    mp_matches = re.findall(r"(\d+\.?\d*)\s*MP", s, flags=re.IGNORECASE)
    lens_count = len(mp_matches) if mp_matches else 1

    # Nếu có từ "Dual" mà chỉ tìm được 1 giá trị MP -> có 2 ống kính
    if re.search(r"\bdual\b", s, flags=re.IGNORECASE) and lens_count == 1:
        lens_count = 2

    primary_mp = float(mp_matches[0]) if mp_matches else extract_number(s)

    return primary_mp, lens_count, raw


# ---------- 4. Áp dụng làm sạch cho từng cột ----------

clean_df = pd.DataFrame()

clean_df["Brand"] = df["Company Name"].str.strip()
clean_df["Model"] = df["Model Name"].str.strip()
clean_df["Launched Year"] = pd.to_numeric(df["Launched Year"], errors="coerce")
clean_df["Processor"] = df["Processor"].str.strip()

# RAM
ram_parsed = df["RAM"].apply(clean_ram)
clean_df["RAM_GB"] = ram_parsed.apply(lambda x: x[0])
clean_df["RAM_Variants"] = ram_parsed.apply(lambda x: x[1])

# Kích thước màn hình, cân nặng, pin
clean_df["Screen_Size_Inch"] = df["Screen Size"].apply(clean_screen_size)
clean_df["Weight_g"] = df["Mobile Weight"].apply(clean_weight)
clean_df["Battery_mAh"] = df["Battery Capacity"].apply(clean_battery)

# Camera trước
front_parsed = df["Front Camera"].apply(clean_camera)
clean_df["Front_Camera_MP"] = front_parsed.apply(lambda x: x[0])

# Camera sau
back_parsed = df["Back Camera"].apply(clean_camera)
clean_df["Back_Camera_Primary_MP"] = back_parsed.apply(lambda x: x[0])
clean_df["Back_Camera_Lens_Count"] = back_parsed.apply(lambda x: x[1])
clean_df["Back_Camera_Raw"] = back_parsed.apply(lambda x: x[2])

# Giá theo từng quốc gia
clean_df["Price_Pakistan"] = df["Launched Price (Pakistan)"].apply(clean_price)
clean_df["Price_India"] = df["Launched Price (India)"].apply(clean_price)
clean_df["Price_China"] = df["Launched Price (China)"].apply(clean_price)
clean_df["Price_USA"] = df["Launched Price (USA)"].apply(clean_price)
clean_df["Price_Dubai"] = df["Launched Price (Dubai)"].apply(clean_price)

# ---------- 5. Kiểm tra & báo cáo dữ liệu thiếu ----------
print("\nGiá trị thiếu sau khi làm sạch:")
print(clean_df.isnull().sum()[clean_df.isnull().sum() > 0])

# ---------- 6. Sắp xếp lại thứ tự cột cho gọn gàng ----------
column_order = [
    "Brand", "Model", "Launched Year", "Processor",
    "RAM_GB", "RAM_Variants", "Screen_Size_Inch", "Weight_g", "Battery_mAh",
    "Front_Camera_MP", "Back_Camera_Primary_MP", "Back_Camera_Lens_Count", "Back_Camera_Raw",
    "Price_Pakistan", "Price_India", "Price_China", "Price_USA", "Price_Dubai",
]
clean_df = clean_df[column_order]

# ---------- 7. Lưu file kết quả ----------
clean_df.to_csv(OUTPUT_FILE, index=False)
print(f"\nĐã lưu file sạch: {OUTPUT_FILE}")
print(f"Số dòng cuối cùng: {len(clean_df)}")
print("\n5 dòng đầu tiên:")
print(clean_df.head())
