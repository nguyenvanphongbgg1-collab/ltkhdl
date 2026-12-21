# KỊCH BẢN VIDEO DEMO DỰ ÁN (THỜI LƯỢNG: 3 PHÚT 30 GIÂY – 4 PHÚT 30 GIÂY)
**Đề tài 1:** Phân tích dữ liệu bán hàng và đánh giá hiệu quả kinh doanh của chuỗi cửa hàng Superstore  
**Sinh viên thực hiện:** Nguyễn Văn Phong – MSSV: A53558

---

## Mốc 0:00 – 0:30 | Giới thiệu đề tài & Kiến trúc dự án
- **Hình ảnh trên màn hình:** Mở thư mục `BTL_LTKHDL_Superstore/` trên VS Code (hiển thị cây thư mục `data/`, `code/`, `outputs/charts/`, `Bao_cao_BTL_Superstore.pdf`, `Slide_Thuyet_trinh.pptx`).
- **Lời thoại gợi ý:**
  > "Xin chào thầy/cô và các bạn. Em là Nguyễn Văn Phong, MSSV A53558. Hôm nay em xin trình bày Bài tập lớn môn Lập trình Khoa học Dữ liệu với Đề tài 1: Phân tích dữ liệu bán hàng và đánh giá hiệu quả kinh doanh của chuỗi cửa hàng Superstore giai đoạn 2014–2017. Dự án được tổ chức chuẩn hóa gồm: thư mục `data` chứa 4 bảng quan hệ tách từ dữ liệu gốc, `code` chứa Jupyter Notebook phân tích, các script tự động sinh báo cáo PDF/Slide PowerPoint và Web Dashboard tương tác viết bằng Streamlit + Plotly."

---

## Mốc 0:30 – 1:15 | Demo bước Chuẩn hóa dữ liệu & Kết hợp bảng (`00_prepare_tables.py`)
- **Hình ảnh trên màn hình:** Mở file `code/00_prepare_tables.py` và chạy nhanh hoặc chỉ phần output kiểm chứng trong Notebook.
- **Lời thoại gợi ý:**
  > "Điểm kỹ thuật quan trọng đầu tiên của bài toán là chuẩn hóa dữ liệu gốc `Sample - Superstore.csv` (mã hóa `latin1`, 9.994 dòng) thành 4 bảng quan hệ: `orders_2014_2015.csv`, `orders_2016_2017.csv`, `customers.csv` và `products.xlsx`. Đặc biệt, vì 766/793 khách hàng đặt hàng tại nhiều khu vực khác nhau, bảng `customers.csv` chỉ lưu thông tin định danh và phân khúc, giữ nguyên thông tin địa lý ở bảng đơn hàng để tránh sai lệch doanh thu khi gộp bảng. Sau khi dùng `pd.concat()` và `pd.merge(how='left')`, số liệu khớp tuyệt đối: 9.994 dòng, 5.009 đơn hàng, doanh thu $2,297,200.86 và lợi nhuận $286,397.02 (biên lợi nhuận 12.47%)."

---

## Mốc 1:15 – 2:30 | Trình bày Jupyter Notebook (`01_Phan_tich_Superstore.ipynb`)
- **Hình ảnh trên màn hình:** Cuộn qua `code/01_Phan_tich_Superstore.ipynb` đã chạy sẵn đầy đủ output. Dừng lại ở các điểm nhấn:
  1. Làm sạch dữ liệu (`Postal Code` 5 ký tự, `Shipping_Days`, xử lý missing tổng quát).
  2. Phần **NumPy chuyên sâu**: `np.where()`, `np.percentile()`, phát hiện ngoại lai IQR, ma trận tương quan `np.corrcoef()`, chuẩn hóa Z-score bằng Broadcasting, `np.argmax()`/`np.argmin()`, `np.cumsum()` và `np.dot()` kiểm chứng doanh thu.
  3. Phần **Pandas nâng cao**: `groupby().transform('mean')` so sánh với `agg()`, `pd.crosstab()` tỷ lệ đơn lãi/lỗ theo khu vực, `pivot_table()`.
  4. Lướt qua **6 biểu đồ Matplotlib/Seaborn 300 DPI** (Xu hướng mùa vụ Q4, Khu vực, Top 10 lãi/lỗ, Heatmap, Scatter Discount vs Profit).
- **Lời thoại gợi ý:**
  > "Trong Notebook chính, bên cạnh quy trình EDA và làm sạch, em áp dụng tính toán vector hóa bằng NumPy như `np.where` gắn nhãn trạng thái lãi/lỗ, ma trận tương quan `np.corrcoef` cho thấy chiết khấu tương quan âm với lợi nhuận, `np.argmax`/`np.argmin` tìm giao dịch lãi cao nhất và lỗ nặng nhất, cùng `np.dot` kiểm chứng tổng doanh thu. Với Pandas, em dùng `transform('mean')` để so sánh từng dòng đơn với trung bình khu vực và `crosstab` để chỉ ra khu vực Central có tỷ lệ dòng đơn bị lỗ cao nhất. Qua 6 biểu đồ trực quan, phát hiện cốt lõi là chiết khấu sâu (>20–30%, đặc biệt nhóm Tables/Furniture tại Central) là nguyên nhân chính gây xói mòn lợi nhuận."

---

## Mốc 2:30 – 4:00 | Demo trực tiếp Web Dashboard (`code/app.py`)
- **Hình ảnh trên màn hình:** Chuyển sang trình duyệt đang mở `http://localhost:8501` (Streamlit Dashboard).
- **Thao tác trực tiếp khi quay:**
  1. **0:00 của đoạn Demo (2:30):** Chỉ 5 KPI Cards tổng quan khi chọn tất cả bộ lọc (`$2,297,200.86`, `$286,397.02`, `12.47%`, `5,009` đơn, tỷ lệ lỗ).
  2. **Thao tác lọc 1 (2:50):** Trên Sidebar, lọc riêng `Region = Central` và `Category = Furniture` -> quan sát KPI biên lợi nhuận giảm mạnh và tỷ lệ dòng lỗ tăng vọt; chỉ vào Heatmap và bảng Scatter.
  3. **Thao tác lọc 2 (3:20):** Reset bộ lọc về toàn bộ -> chọn `Year = 2016, 2017` -> rê chuột vào biểu đồ đường (`hovermode="x unified"`) để xem đỉnh doanh thu tháng 11–12.
  4. **Thao tác Tab (3:40):** Nhấn chuyển qua lại giữa 3 tab `Top 10 Doanh thu`, `Top 10 Lợi nhuận`, `Top 10 Lỗ nặng nhất`. Mở `st.expander` xem bảng chi tiết và chỉ nút `Tải dữ liệu đã lọc (.csv)`.
- **Lời thoại gợi ý:**
  > "Đây là Web Dashboard tương tác xây dựng bằng Streamlit và Plotly. Khi em lọc riêng khu vực Central và danh mục Furniture trên thanh Sidebar, toàn bộ 5 KPI, biểu đồ xu hướng và hệ số tương quan `np.corrcoef()` tự động cập nhật ngay lập tức, cho thấy rõ sự sụt giảm lợi nhuận khi chiết khấu tăng cao. Người dùng cũng có thể chuyển nhanh giữa các tab Top 10 sản phẩm lãi/lỗ và xuất dữ liệu đã lọc ra file CSV."

---

## Mốc 4:00 – 4:30 | Tổng kết giải pháp & Kết thúc
- **Hình ảnh trên màn hình:** Mở nhanh file `Bao_cao_BTL_Superstore.pdf` và `Slide_Thuyet_trinh.pptx`.
- **Lời thoại gợi ý:**
  > "Từ các phát hiện trên, em đề xuất kiểm soát trần chiết khấu tối đa 20%, tái cấu trúc danh mục Tables/Bookcases và tập trung tồn kho vào mùa cao điểm Quý 4. Toàn bộ báo cáo PDF, slide thuyết trình 11 trang, notebook và dashboard đều đã được tự động hóa hoàn chỉnh. Cảm ơn thầy/cô và các bạn đã lắng nghe!"
