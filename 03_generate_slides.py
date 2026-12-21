"""
Script tự động xuất Slide thuyết trình PowerPoint: Slide_Thuyet_trinh.pptx (11 slide, tỷ lệ 16:9).
Phối màu Navy - Xanh dương - Xanh lá - Đỏ nhấn cảnh báo, chèn trực tiếp 6 biểu đồ PNG 300 DPI.
"""

from pathlib import Path
import numpy as np
import pandas as pd
from PIL import Image as PILImage
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt

NAVY = RGBColor(15, 41, 66)        # #0F2942
BLUE = RGBColor(30, 96, 145)       # #1E6091
GREEN = RGBColor(42, 157, 143)     # #2A9D8F
RED = RGBColor(230, 57, 70)        # #E63946
LIGHT_BG = RGBColor(244, 246, 249) # #F4F6F9
DARK_TEXT = RGBColor(30, 41, 59)   # #1E293B
MUTED = RGBColor(100, 116, 139)    # #64748B
WHITE = RGBColor(255, 255, 255)
BORDER = RGBColor(203, 213, 225)

FONT_NAME = "Arial"


def set_slide_bg(slide, color: RGBColor) -> None:
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_header(slide, title: str, subtitle: str = "", page_num: int = 0) -> None:
    """Thêm thanh tiêu đề chuẩn trên các slide nội dung."""
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.95))
    bar.fill.solid()
    bar.fill.fore_color.rgb = NAVY
    bar.line.fill.background()

    accent = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0.95), Inches(13.333), Inches(0.06))
    accent.fill.solid()
    accent.fill.fore_color.rgb = GREEN
    accent.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(0.5), Inches(0.1), Inches(11.5), Inches(0.78))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = title
    p.font.name = FONT_NAME
    p.font.size = Pt(22)
    p.font.bold = True
    p.font.color.rgb = WHITE

    if subtitle:
        p2 = tf.add_paragraph()
        p2.text = subtitle
        p2.font.name = FONT_NAME
        p2.font.size = Pt(11.5)
        p2.font.color.rgb = RGBColor(203, 213, 225)

    if page_num > 0:
        ft = slide.shapes.add_textbox(Inches(0.5), Inches(7.1), Inches(12.333), Inches(0.3))
        ftf = ft.text_frame
        fp = ftf.paragraphs[0]
        fp.text = f"BTL Lập trình Khoa học Dữ liệu | Nguyễn Văn Phong - A53558                                                                                                     Slide {page_num}/11"
        fp.font.name = FONT_NAME
        fp.font.size = Pt(9.5)
        fp.font.color.rgb = MUTED


def add_card(slide, left: float, top: float, width: float, height: float, title: str, bullets: list[str], top_color: RGBColor = BLUE) -> None:
    """Vẽ card nội dung bo tròn có viền nhấn phía trên."""
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    card.adjustments[0] = 0.03
    card.fill.solid()
    card.fill.fore_color.rgb = WHITE
    card.line.color.rgb = BORDER
    card.line.width = Pt(1)

    strip = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(0.08))
    strip.fill.solid()
    strip.fill.fore_color.rgb = top_color
    strip.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(left + 0.2), Inches(top + 0.16), Inches(width - 0.4), Inches(height - 0.25))
    tf = tb.text_frame
    tf.word_wrap = True

    p0 = tf.paragraphs[0]
    p0.text = title
    p0.font.name = FONT_NAME
    p0.font.size = Pt(14.5)
    p0.font.bold = True
    p0.font.color.rgb = NAVY
    p0.space_after = Pt(6)

    for b in bullets:
        p = tf.add_paragraph()
        p.text = f"• {b}"
        p.font.name = FONT_NAME
        p.font.size = Pt(12)
        p.font.color.rgb = DARK_TEXT
        p.space_after = Pt(4)


def add_image_fit(slide, img_path: Path, left: float, top: float, max_w: float, max_h: float) -> None:
    """Chèn ảnh PNG giữ nguyên tỷ lệ khung hình trong khung cho trước."""
    with PILImage.open(img_path) as im:
        w, h = im.size
    ratio = min(max_w / w, max_h / h)
    draw_w = w * ratio
    draw_h = h * ratio
    offset_x = left + (max_w - draw_w) / 2
    offset_y = top + (max_h - draw_h) / 2
    slide.shapes.add_picture(str(img_path), Inches(offset_x), Inches(offset_y), width=Inches(draw_w), height=Inches(draw_h))


def main() -> None:
    base_dir = Path(__file__).resolve().parent.parent
    data_path = base_dir / "data" / "superstore_cleaned.csv"
    charts_dir = base_dir / "outputs" / "charts"
    out_pptx = base_dir / "Slide_Thuyet_trinh.pptx"

    if not data_path.exists():
        raise FileNotFoundError(f"Chưa tìm thấy {data_path}. Hãy chạy Notebook trước.")

    df = pd.read_csv(data_path, encoding="utf-8-sig")

    total_rows = len(df)
    unique_orders = int(df["Order ID"].nunique())
    unique_customers = int(df["Customer ID"].nunique())
    unique_products = int(df["Product ID"].nunique())
    total_sales = float(df["Sales"].sum())
    total_profit = float(df["Profit"].sum())
    margin = (total_profit / total_sales) * 100
    loss_rate = float((df["Profit"] < 0).mean() * 100)
    pearson_r = float(np.corrcoef(df["Discount"].to_numpy(), df["Profit"].to_numpy())[0, 1])

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank_layout = prs.slide_layouts[6]

    # ==========================================================================
    # SLIDE 1: BÌA ĐỀ TÀI
    # ==========================================================================
    s1 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s1, NAVY)

    side_bar = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(0.35), Inches(7.5))
    side_bar.fill.solid()
    side_bar.fill.fore_color.rgb = GREEN
    side_bar.line.fill.background()

    tb = s1.shapes.add_textbox(Inches(1.1), Inches(1.4), Inches(11.2), Inches(4.6))
    tf = tb.text_frame
    tf.word_wrap = True

    p = tf.paragraphs[0]
    p.text = "HỌC PHẦN: LẬP TRÌNH KHOA HỌC DỮ LIỆU"
    p.font.name = FONT_NAME
    p.font.size = Pt(16)
    p.font.bold = True
    p.font.color.rgb = GREEN
    p.space_after = Pt(16)

    p2 = tf.add_paragraph()
    p2.text = "ĐỀ TÀI 1: PHÂN TÍCH DỮ LIỆU BÁN HÀNG VÀ ĐÁNH GIÁ HIỆU QUẢ KINH DOANH CHUỖI CỬA HÀNG SUPERSTORE"
    p2.font.name = FONT_NAME
    p2.font.size = Pt(30)
    p2.font.bold = True
    p2.font.color.rgb = WHITE
    p2.space_after = Pt(20)

    p3 = tf.add_paragraph()
    p3.text = "Giai đoạn dữ liệu: 2014 – 2017  |  9.994 dòng giao dịch  |  5.009 đơn hàng"
    p3.font.name = FONT_NAME
    p3.font.size = Pt(15)
    p3.font.color.rgb = RGBColor(203, 213, 225)

    info_box = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(1.1), Inches(5.3), Inches(7.2), Inches(1.25))
    info_box.adjustments[0] = 0.08
    info_box.fill.solid()
    info_box.fill.fore_color.rgb = BLUE
    info_box.line.color.rgb = GREEN
    itf = info_box.text_frame
    itf.word_wrap = True
    ip1 = itf.paragraphs[0]
    ip1.text = "   Sinh viên thực hiện: Nguyễn Văn Phong   |   MSSV: A53558"
    ip1.font.name = FONT_NAME
    ip1.font.size = Pt(16)
    ip1.font.bold = True
    ip1.font.color.rgb = WHITE
    ip2 = itf.add_paragraph()
    ip2.text = "   Công cụ: Python, NumPy, Pandas, Matplotlib, Seaborn, Plotly, Streamlit"
    ip2.font.name = FONT_NAME
    ip2.font.size = Pt(13)
    ip2.font.color.rgb = RGBColor(226, 232, 240)

    # ==========================================================================
    # SLIDE 2: BỐI CẢNH & MỤC TIÊU
    # ==========================================================================
    s2 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s2, LIGHT_BG)
    add_header(s2, "BỐI CẢNH BÀI TOÁN & MỤC TIÊU PHÂN TÍCH", "Tại sao chuỗi bán lẻ Superstore cần phân tích chuyên sâu?", 2)
    add_card(
        s2, 0.6, 1.35, 5.9, 5.3,
        "Thách thức kinh doanh đặt ra",
        [
            "Doanh thu tăng trưởng qua các năm nhưng biên lợi nhuận có đồng đều giữa các khu vực và danh mục?",
            "Nhiều chương trình giảm giá mạnh (20%–80%) kích cầu ngắn hạn nhưng có nguy cơ gây lỗ ròng trên từng đơn hàng.",
            "Cần nhận diện chính xác nhóm sản phẩm ngôi sao, sản phẩm gây lỗ và điểm nghẽn địa lý.",
            "Dữ liệu gốc phân tán đa nguồn/đa định dạng cần chuẩn hóa chuẩn xác trước khi phân tích.",
        ],
        top_color=RED,
    )
    add_card(
        s2, 6.8, 1.35, 5.9, 5.3,
        "Mục tiêu & Phạm vi giải quyết",
        [
            "Chuẩn hóa 4 bảng quan hệ (Đơn hàng 14–15, Đơn hàng 16–17, Khách hàng, Sản phẩm Excel) đảm bảo 100% toàn vẹn.",
            "Làm sạch dữ liệu, tính toán vector/ma trận chuyên sâu bằng NumPy & Pandas.",
            "Trực quan hóa 6 biểu đồ 300 DPI giải mã xu hướng mùa vụ, khu vực, sản phẩm và tác động chiết khấu.",
            "Xây dựng Web Dashboard tương tác (Streamlit + Plotly) giúp ra quyết định nhanh theo thời gian thực.",
        ],
        top_color=GREEN,
    )

    # ==========================================================================
    # SLIDE 3: KIẾN TRÚC DỮ LIỆU
    # ==========================================================================
    s3 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s3, LIGHT_BG)
    add_header(s3, "KIẾN TRÚC DỮ LIỆU & QUY TẮC CHUẨN HÓA 4 BẢNG", "Đảm bảo tính toàn vẹn tuyệt đối khi concat() và left merge()", 3)

    add_card(
        s3, 0.6, 1.35, 3.85, 2.55,
        "1. Bảng Đơn hàng (CSV)",
        [
            "orders_2014_2015.csv (4.095 dòng)",
            "orders_2016_2017.csv (5.899 dòng)",
            "Chứa thông tin giao dịch + Địa chỉ giao hàng (Region, State, City, Postal Code).",
        ],
        top_color=BLUE,
    )
    add_card(
        s3, 4.75, 1.35, 3.85, 2.55,
        "2. Bảng Khách hàng (CSV)",
        [
            "customers.csv: 793 khách hàng duy nhất.",
            "Chỉ gồm: Customer ID, Customer Name, Segment.",
            "KHÔNG chứa Region để tránh sai lệch khi 766/793 KH mua ở nhiều khu vực.",
        ],
        top_color=RED,
    )
    add_card(
        s3, 8.9, 1.35, 3.85, 2.55,
        "3. Bảng Sản phẩm (Excel)",
        [
            "products.xlsx: 1.862 mã Product ID.",
            "Gồm: Product ID, Category, Sub-Category, Product Name.",
            "Khử trùng chặt chẽ theo Product ID.",
        ],
        top_color=GREEN,
    )
    add_card(
        s3, 0.6, 4.2, 12.15, 2.5,
        "Quy trình tái ghép & Kết quả kiểm chứng toàn vẹn (00_prepare_tables.py & Notebook)",
        [
            "Bước 1: Dùng pd.concat() nối dọc 2 bảng đơn hàng -> 9.994 dòng giao dịch.",
            "Bước 2: Dùng pd.merge(..., how='left') ghép customers theo Customer ID và products theo Product ID.",
            f"Bước 3 (Kiểm chứng): Số dòng = {total_rows:,} | Unique Orders = {unique_orders:,} | Sales = ${total_sales:,.2f} | Profit = ${total_profit:,.2f} | Margin = {margin:.2f}%.",
        ],
        top_color=NAVY,
    )

    # ==========================================================================
    # SLIDE 4: QUY TRÌNH LÀM SẠCH & TÍNH TOÁN NUMPY/PANDAS
    # ==========================================================================
    s4 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s4, LIGHT_BG)
    add_header(s4, "QUY TRÌNH LÀM SẠCH & KỸ THUẬT NUMPY / PANDAS CHUYÊN SÂU", "Tối ưu tốc độ vector hóa và phân tích đa chiều", 4)

    add_card(
        s4, 0.6, 1.35, 5.9, 5.3,
        "Làm sạch & Chuẩn hóa (Data Cleaning)",
        [
            "Kiểm tra & xử lý missing values tổng quát (median cho cột số, mode cho cột chữ).",
            "Kiểm tra bản ghi trùng lặp (0 dòng trùng hoàn toàn).",
            "Chuyển Order Date & Ship Date sang datetime64; tính Shipping_Days (trung bình ~3.96 ngày).",
            "Chuẩn hóa Postal Code thành chuỗi 5 ký tự (.zfill(5)) tránh mất số 0 đầu.",
            "Tạo biến thời gian: Year, Quarter, Month, Year_Month và phân loại Order_Size bằng apply().",
        ],
        top_color=BLUE,
    )
    add_card(
        s4, 6.8, 1.35, 5.9, 5.3,
        "Tính toán NumPy & Pandas nâng cao",
        [
            "NumPy ndarray: Tính vector hóa Profit_Margin và nhãn Status ('Có lãi'/'Bị lỗ') bằng np.where().",
            "Thống kê & Ngoại lai: np.mean(), np.std(), np.var(), np.percentile() (Q1/Q2/Q3/P90) & IQR.",
            f"Tương quan & Broadcasting: np.corrcoef() (r = {pearson_r:.4f}), np.cov(), chuẩn hóa Z-score.",
            "Cực trị & Kiểm chứng: np.argmax()/np.argmin(), np.cumsum() lũy kế tháng, np.dot() xác minh Sales.",
            "Pandas: groupby('Region')['Sales'].transform('mean'), pivot_table() & crosstab(normalize='index').",
        ],
        top_color=GREEN,
    )

    # ==========================================================================
    # SLIDE 5: TỔNG QUAN KPI KINH DOANH
    # ==========================================================================
    s5 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s5, LIGHT_BG)
    add_header(s5, "TỔNG QUAN KPI HIỆU QUẢ KINH DOANH (2014 – 2017)", "Bức tranh tài chính toàn chuỗi Superstore", 5)

    kpis = [
        ("TỔNG DOANH THU", f"${total_sales:,.2f}", f"{total_rows:,} dòng giao dịch", BLUE),
        ("TỔNG LỢI NHUẬN", f"${total_profit:,.2f}", "Lợi nhuận ròng sau giảm giá", GREEN),
        ("BIÊN LỢI NHUẬN", f"{margin:.2f}%", "Profit / Sales toàn hệ thống", NAVY),
        ("SỐ ĐƠN HÀNG", f"{unique_orders:,}", f"{unique_customers:,} KH | {unique_products:,} SP", BLUE),
        ("TỶ LỆ DÒNG BỊ LỖ", f"{loss_rate:.2f}%", "Gần 1/5 giao dịch bị lỗ vốn", RED),
    ]
    card_w = 2.28
    gap = 0.22
    start_x = 0.55
    for idx, (lbl, val, sub, col) in enumerate(kpis):
        left = start_x + idx * (card_w + gap)
        box = s5.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(1.5), Inches(card_w), Inches(2.15))
        box.adjustments[0] = 0.05
        box.fill.solid()
        box.fill.fore_color.rgb = WHITE
        box.line.color.rgb = BORDER

        top_bar = s5.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(left), Inches(1.5), Inches(card_w), Inches(0.1))
        top_bar.fill.solid()
        top_bar.fill.fore_color.rgb = col
        top_bar.line.fill.background()

        tb = s5.shapes.add_textbox(Inches(left + 0.12), Inches(1.75), Inches(card_w - 0.24), Inches(1.75))
        tf = tb.text_frame
        tf.word_wrap = True
        p1 = tf.paragraphs[0]
        p1.text = lbl
        p1.font.name = FONT_NAME
        p1.font.size = Pt(11)
        p1.font.bold = True
        p1.font.color.rgb = MUTED
        p1.alignment = PP_ALIGN.CENTER

        p2 = tf.add_paragraph()
        p2.text = val
        p2.font.name = FONT_NAME
        p2.font.size = Pt(22)
        p2.font.bold = True
        p2.font.color.rgb = col
        p2.alignment = PP_ALIGN.CENTER
        p2.space_before = Pt(10)
        p2.space_after = Pt(8)

        p3 = tf.add_paragraph()
        p3.text = sub
        p3.font.name = FONT_NAME
        p3.font.size = Pt(10.5)
        p3.font.color.rgb = DARK_TEXT
        p3.alignment = PP_ALIGN.CENTER

    add_card(
        s5, 0.55, 4.0, 12.23, 2.75,
        "Điểm nhấn cốt lõi từ phân tích tổng quan",
        [
            "Chuỗi cửa hàng đạt quy mô doanh thu gần $2.30 triệu với biên lợi nhuận trung bình 12.47% — mức ổn định nhưng còn dư địa cải thiện lớn.",
            "Cảnh báo: 18.72% dòng đơn hàng (1.871 giao dịch) đang chịu lỗ ròng, tập trung mạnh tại khu vực Central (31.90% dòng lỗ) và các đơn giảm giá > 20%.",
            "Nếu kiểm soát được nhóm giao dịch lỗ sâu, tổng lợi nhuận hệ thống có thể tăng thêm trên 35%.",
        ],
        top_color=NAVY,
    )

    # ==========================================================================
    # SLIDE 6: BIỂU ĐỒ 1 - XU HƯỚNG THÁNG
    # ==========================================================================
    s6 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s6, LIGHT_BG)
    add_header(s6, "XU HƯỚNG DOANH THU & LỢI NHUẬN THEO THÁNG (2014–2017)", "Tính mùa vụ mạnh mẽ vào Quý 4 hàng năm", 6)
    add_image_fit(s6, charts_dir / "01_monthly_sales_profit_trend.png", 0.5, 1.25, 8.2, 5.5)
    add_card(
        s6, 8.9, 1.35, 3.9, 5.3,
        "Phát hiện chính",
        [
            "Doanh thu tăng đều qua 4 năm (2014 -> 2017), bứt phá vào Quý 4 (tháng 9, 11, 12).",
            "Đỉnh doanh thu: Tháng 2017-11 đạt $118,447.83.",
            "Đỉnh lợi nhuận: Tháng 2016-12 đạt $17,885.31 (biên LN 18.44%).",
            "Vùng trũng rơi vào tháng 1–2 đầu năm -> Cần kế hoạch nhập hàng từ tháng 8 và tối ưu chi phí Q1.",
        ],
        top_color=BLUE,
    )

    # ==========================================================================
    # SLIDE 7: BIỂU ĐỒ 2 & 5 - KHU VỰC & HEATMAP
    # ==========================================================================
    s7 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s7, LIGHT_BG)
    add_header(s7, "HIỆU QUẢ THEO KHU VỰC & HEATMAP KHU VỰC × DANH MỤC", "Central × Furniture là điểm nghẽn duy nhất bị lỗ ròng", 7)
    add_image_fit(s7, charts_dir / "02_region_sales_profit.png", 0.45, 1.25, 6.1, 4.0)
    add_image_fit(s7, charts_dir / "05_heatmap_region_category_profit.png", 6.75, 1.25, 6.1, 4.0)
    add_card(
        s7, 0.45, 5.4, 12.4, 1.5,
        "Insight Khu vực & Danh mục",
        [
            "West dẫn đầu ($725.5K doanh thu | $108.4K lợi nhuận | chỉ 9.93% dòng lỗ), theo sau là East ($91.5K lợi nhuận). West × Office Supplies đạt đỉnh +$52,610.",
            "Central đạt $501.2K doanh thu nhưng chỉ lãi $39.7K (31.90% dòng lỗ). Ô Central × Furniture lỗ -$2,871 — ô âm duy nhất trên toàn Heatmap.",
        ],
        top_color=RED,
    )

    # ==========================================================================
    # SLIDE 8: BIỂU ĐỒ 3 & 4 - TOP SẢN PHẨM LÃI / LỖ
    # ==========================================================================
    s8 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s8, LIGHT_BG)
    add_header(s8, "TOP 10 SẢN PHẨM DẪN ĐẦU VS. TOP 10 GÂY LỖ NẶNG NHẤT", "Doanh thu cao chưa chắc mang lại lợi nhuận ròng", 8)
    add_image_fit(s8, charts_dir / "03_top10_products_sales_vs_profit.png", 0.4, 1.25, 7.2, 4.1)
    add_image_fit(s8, charts_dir / "04_top10_loss_products.png", 7.75, 1.25, 5.2, 4.1)
    add_card(
        s8, 0.4, 5.45, 12.55, 1.45,
        "Insight Danh mục Sản phẩm",
        [
            "Ngôi sao số 1: Canon imageCLASS 2200 Advanced Copier dẫn đầu cả doanh thu ($61,600) và lợi nhuận ($25,200). Ngược lại, Cisco EX90 (top 3 doanh thu) lại lỗ -$1,811.",
            "Thủ phạm lỗ nặng: Cubify CubeX 3D Printer Double Head (-$8,880), Lexmark MX611dhe (-$4,590) và nhóm Tables/Machines giảm giá sâu.",
        ],
        top_color=GREEN,
    )

    # ==========================================================================
    # SLIDE 9: BIỂU ĐỒ 6 - TÁC ĐỘNG GIẢM GIÁ
    # ==========================================================================
    s9 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s9, LIGHT_BG)
    add_header(s9, "TÁC ĐỘNG CỦA MỨC GIẢM GIÁ (DISCOUNT) ĐẾN LỢI NHUẬN", "Ngưỡng cảnh báo chết người khi chiết khấu vượt quá 20%", 9)
    add_image_fit(s9, charts_dir / "06_discount_vs_profit_impact.png", 0.45, 1.25, 8.3, 5.4)
    add_card(
        s9, 8.9, 1.35, 3.9, 5.3,
        "Quy luật Discount – Profit",
        [
            f"Tương quan âm Pearson r = {pearson_r:.4f}: giảm giá càng cao, lợi nhuận càng lao dốc.",
            "0% giảm giá: +$320,988 lãi (0.00% đơn lỗ).",
            "1–20% giảm giá: +$100,785 lãi (13.75% lỗ).",
            "21–40% giảm giá: Lỗ -$35,817 (90.22% đơn lỗ).",
            "> 40% giảm giá: Lỗ -$99,559 (100% đơn đều lỗ!).",
        ],
        top_color=RED,
    )

    # ==========================================================================
    # SLIDE 10: DEMO WEB DASHBOARD TƯƠNG TÁC
    # ==========================================================================
    s10 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s10, LIGHT_BG)
    add_header(s10, "GIỚI THIỆU DEMO WEB DASHBOARD TƯƠNG TÁC (STREAMLIT)", "Công cụ hỗ trợ ra quyết định trực quan theo thời gian thực", 10)

    add_card(
        s10, 0.6, 1.35, 5.9, 5.3,
        "Kiến trúc & Tính năng nổi bật (code/app.py)",
        [
            "Sidebar lọc đa chiều: Năm (Year), Khu vực (Region), Danh mục (Category), Phân khúc (Segment).",
            "5 KPI Cards tự động cập nhật ngay lập tức theo điều kiện lọc.",
            "Biểu đồ Plotly tương tác: Line Chart hovermode='x unified', Grouped Bar & Heatmap Khu vực × Danh mục.",
            "3 Tab xếp hạng sản phẩm (Top 10 Doanh thu / Lợi nhuận / Lỗ nặng) & Scatter Discount vs. Profit kèm np.corrcoef() động.",
            "Bảng dữ liệu chi tiết và nút tải xuống CSV đã lọc.",
        ],
        top_color=BLUE,
    )
    add_card(
        s10, 6.8, 1.35, 5.9, 5.3,
        "Kịch bản Demo trực tiếp cho Hội đồng",
        [
            "Bước 1: Mở Dashboard toàn cục -> trình bày 5 KPI ($2.30M Sales, $286.4K Profit, 12.47% Margin).",
            "Bước 2: Lọc riêng Region = Central & Category = Furniture -> chứng minh tỷ lệ lỗ tăng vọt và tổng lợi nhuận âm -$2,871.",
            "Bước 3: Chuyển sang West & Technology -> quan sát biên lợi nhuận cao và mức độ tương quan chiết khấu thấp.",
            "Bước 4: Chuyển đổi 3 tab Top 10 sản phẩm và tải file CSV báo cáo con.",
            "Lệnh chạy: streamlit run code/app.py",
        ],
        top_color=GREEN,
    )

    # ==========================================================================
    # SLIDE 11: ĐỀ XUẤT GIẢI PHÁP & KẾT LUẬN
    # ==========================================================================
    s11 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s11, LIGHT_BG)
    add_header(s11, "ĐỀ XUẤT GIẢI PHÁP TỐI ƯU LỢI NHUẬN & KẾT LUẬN", "Chuyển dịch từ tăng trưởng doanh số sang tăng trưởng lợi nhuận bền vững", 11)

    add_card(
        s11, 0.6, 1.35, 5.9, 2.5,
        "1. Kiểm soát trần chiết khấu 20%",
        [
            "Khóa ngưỡng giảm giá tối đa 20% trên hệ thống POS/ERP.",
            "Chặn đứng khoản lỗ -$135,376 từ nhóm đơn giảm > 20%.",
        ],
        top_color=RED,
    )
    add_card(
        s11, 6.8, 1.35, 5.9, 2.5,
        "2. Tái cấu trúc Central & Furniture",
        [
            "Rà soát giá vốn, cước vận chuyển Tables/Bookcases và máy in 3D lỗ nặng.",
            "Áp dụng giá trị đơn tối thiểu thay vì giảm giá trực tiếp.",
        ],
        top_color=BLUE,
    )
    add_card(
        s11, 0.6, 4.15, 5.9, 2.5,
        "3. Mở rộng nhóm sinh lời cao",
        [
            "Tăng ngân sách cho Technology & Office Supplies tại West/East.",
            "Nhân rộng mô hình bán hàng biên lợi nhuận cao của nhóm máy photocopy.",
        ],
        top_color=GREEN,
    )
    add_card(
        s11, 6.8, 4.15, 5.9, 2.5,
        "4. Hoạch định mùa vụ Quý 4 & Kết luận",
        [
            "Chuẩn bị tồn kho từ cuối tháng 8 đón sóng mua sắm tháng 11–12.",
            "Dự án hoàn thiện trọn bộ Notebook, PDF, Slide và Web Dashboard.",
        ],
        top_color=NAVY,
    )

    prs.save(str(out_pptx))
    print(f"Đã tạo Slide PowerPoint thành công: {out_pptx} ({out_pptx.stat().st_size / 1024:.1f} KB, {len(prs.slides)} slides)")


if __name__ == "__main__":
    main()
