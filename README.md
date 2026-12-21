# BÀI TẬP LỚN LẬP TRÌNH KHOA HỌC DỮ LIỆU - ĐỀ TÀI 1
**Phân tích dữ liệu bán hàng và đánh giá hiệu quả kinh doanh của chuỗi cửa hàng Superstore (2014–2017)**

- **Sinh viên thực hiện:** Nguyễn Văn Phong
- **MSSV:** A53558

---

## 1. Cấu trúc thư mục dự án
```text
BTL_LTKHDL_Superstore/
├── data/
│   ├── Sample - Superstore.csv          # Dữ liệu gốc (encoding='latin1', 9.994 dòng x 21 cột)
│   ├── orders_2014_2015.csv             # Bảng đơn hàng giai đoạn 2014–2015
│   ├── orders_2016_2017.csv             # Bảng đơn hàng giai đoạn 2016–2017
│   ├── customers.csv                    # Bảng khách hàng (793 khách hàng duy nhất)
│   ├── products.xlsx                    # Bảng sản phẩm Excel (1.862 Product ID duy nhất)
│   ├── superstore_cleaned.csv           # Dữ liệu tổng hợp sau làm sạch & tính toán
│   └── nguon_du_lieu.txt                # Mô tả nguồn dữ liệu Kaggle & schema chi tiết
├── code/
│   ├── 00_prepare_tables.py             # Script chuẩn hóa tách 4 bảng quan hệ
│   ├── 01_Phan_tich_Superstore.ipynb    # Notebook phân tích chính (đã chạy sẵn output)
│   ├── 02_generate_report_pdf.py        # Script tự động xuất Báo cáo PDF
│   ├── 03_generate_slides.py            # Script tự động xuất Slide PowerPoint (.pptx)
│   └── app.py                           # Web Dashboard tương tác (Streamlit + Plotly)
├── outputs/
│   └── charts/                          # 6 biểu đồ PNG độ phân giải 300 DPI
├── Bao_cao_BTL_Superstore.pdf           # Báo cáo PDF hoàn chỉnh
├── Slide_Thuyet_trinh.pptx              # Bộ Slide thuyết trình 11 trang (16:9)
├── Kich_ban_Video_Demo.md               # Kịch bản quay video demo 3-5 phút
├── requirements.txt                     # Danh sách thư viện Python cần thiết
└── README.md                            # Tài liệu hướng dẫn sử dụng
```

## 2. Hướng dẫn cài đặt môi trường
Khuyến nghị sử dụng Python >= 3.10. Chạy lệnh sau tại thư mục `BTL_LTKHDL_Superstore`:

```bash
pip install -r requirements.txt
```

## 3. Hướng dẫn chạy từng thành phần

1. **Chuẩn hóa & tách 4 bảng dữ liệu:**
   ```bash
   python code/00_prepare_tables.py
   ```
2. **Chạy toàn bộ Jupyter Notebook phân tích & xuất biểu đồ:**
   ```bash
   jupyter nbconvert --to notebook --execute --inplace code/01_Phan_tich_Superstore.ipynb
   ```
3. **Tạo Báo cáo PDF (`Bao_cao_BTL_Superstore.pdf`):**
   ```bash
   python code/02_generate_report_pdf.py
   ```
4. **Tạo Slide thuyết trình (`Slide_Thuyet_trinh.pptx`):**
   ```bash
   python code/03_generate_slides.py
   ```
5. **Khởi chạy Web Dashboard tương tác:**
   ```bash
   streamlit run code/app.py
   ```
