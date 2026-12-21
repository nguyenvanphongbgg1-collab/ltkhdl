"""
Script tự động xuất Báo cáo PDF hoàn chỉnh: Bao_cao_BTL_Superstore.pdf
Hỗ trợ đầy đủ font tiếng Việt có dấu (Arial / DejaVuSans), chèn bảng số liệu thực tế
và toàn bộ 6 biểu đồ PNG 300 DPI từ outputs/charts/.
"""

from pathlib import Path
import numpy as np
import pandas as pd
from PIL import Image as PILImage
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.pdfmetrics import registerFontFamily
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    Image,
    KeepTogether,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

NAVY = colors.HexColor("#0F2942")
BLUE = colors.HexColor("#1E6091")
TEAL = colors.HexColor("#2A9D8F")
RED = colors.HexColor("#E63946")
LIGHT_BG = colors.HexColor("#F1F5F9")
BORDER = colors.HexColor("#CBD5E1")
DARK_TEXT = colors.HexColor("#1E293B")


def register_vietnamese_font() -> str:
    """Đăng ký bộ font TrueType hỗ trợ đầy đủ tiếng Việt có dấu."""
    win_fonts = Path(r"C:\Windows\Fonts")
    candidates = [
        (
            win_fonts / "arial.ttf",
            win_fonts / "arialbd.ttf",
            win_fonts / "ariali.ttf",
            win_fonts / "arialbi.ttf",
        ),
        (
            win_fonts / "calibri.ttf",
            win_fonts / "calibrib.ttf",
            win_fonts / "calibrii.ttf",
            win_fonts / "calibriz.ttf",
        ),
    ]

    try:
        import matplotlib
        mpl_ttf = Path(matplotlib.get_data_path()) / "fonts" / "ttf"
        candidates.append(
            (
                mpl_ttf / "DejaVuSans.ttf",
                mpl_ttf / "DejaVuSans-Bold.ttf",
                mpl_ttf / "DejaVuSans-Oblique.ttf",
                mpl_ttf / "DejaVuSans-BoldOblique.ttf",
            )
        )
    except Exception:
        pass

    for reg, bold, ital, bi in candidates:
        if reg.exists() and bold.exists():
            pdfmetrics.registerFont(TTFont("VietFont", str(reg)))
            pdfmetrics.registerFont(TTFont("VietFont-Bold", str(bold)))
            pdfmetrics.registerFont(TTFont("VietFont-Italic", str(ital if ital.exists() else reg)))
            pdfmetrics.registerFont(TTFont("VietFont-BoldItalic", str(bi if bi.exists() else bold)))
            registerFontFamily(
                "VietFont",
                normal="VietFont",
                bold="VietFont-Bold",
                italic="VietFont-Italic",
                boldItalic="VietFont-BoldItalic",
            )
            return "VietFont"

    raise RuntimeError("Không tìm thấy font TrueType hỗ trợ tiếng Việt.")


def scaled_image(img_path: Path, max_width: float, max_height: float = 10.5 * cm) -> Image:
    """Tạo đối tượng ReportLab Image giữ nguyên tỷ lệ khung hình."""
    with PILImage.open(img_path) as im:
        w, h = im.size
    ratio = min(max_width / w, max_height / h)
    return Image(str(img_path), width=w * ratio, height=h * ratio)


def styled_table(data: list[list], col_widths: list[float] | None = None, align_right_cols: set[int] | None = None) -> Table:
    """Tạo bảng dữ liệu với định dạng thống nhất."""
    tbl = Table(data, colWidths=col_widths, repeatRows=1)
    cmds = [
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "VietFont-Bold"),
        ("FONTNAME", (0, 1), (-1, -1), "VietFont"),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("LEADING", (0, 0), (-1, -1), 13),
        ("ALIGN", (0, 0), (-1, 0), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("GRID", (0, 0), (-1, -1), 0.5, BORDER),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT_BG]),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
    ]
    if align_right_cols:
        for col_idx in align_right_cols:
            cmds.append(("ALIGN", (col_idx, 1), (col_idx, -1), "RIGHT"))
    tbl.setStyle(TableStyle(cmds))
    return tbl


def draw_footer(canvas, doc) -> None:
    """Vẽ header/footer cho các trang nội dung."""
    canvas.saveState()
    canvas.setFont("VietFont", 8.5)
    canvas.setFillColor(colors.HexColor("#64748B"))
    canvas.drawString(2.0 * cm, 1.2 * cm, "BTL Lập trình Khoa học Dữ liệu | Đề tài 1: Phân tích dữ liệu Superstore")
    canvas.drawRightString(A4[0] - 2.0 * cm, 1.2 * cm, f"Trang {doc.page}")
    canvas.restoreState()


def main() -> None:
    base_dir = Path(__file__).resolve().parent.parent
    data_path = base_dir / "data" / "superstore_cleaned.csv"
    charts_dir = base_dir / "outputs" / "charts"
    out_pdf = base_dir / "Bao_cao_BTL_Superstore.pdf"

    if not data_path.exists():
        raise FileNotFoundError(f"Chưa tìm thấy {data_path}. Hãy chạy Notebook trước.")

    font_name = register_vietnamese_font()
    df = pd.read_csv(data_path, encoding="utf-8-sig")

    # Tính các chỉ số động từ dữ liệu sạch
    total_rows = len(df)
    unique_orders = int(df["Order ID"].nunique())
    unique_customers = int(df["Customer ID"].nunique())
    unique_products = int(df["Product ID"].nunique())
    total_sales = float(df["Sales"].sum())
    total_profit = float(df["Profit"].sum())
    margin = (total_profit / total_sales) * 100
    loss_lines = int((df["Profit"] < 0).sum())
    loss_rate = (loss_lines / total_rows) * 100
    avg_ship_days = float(df["Shipping_Days"].mean())
    pearson_r = float(np.corrcoef(df["Discount"].to_numpy(), df["Profit"].to_numpy())[0, 1])

    # Styles
    base_styles = getSampleStyleSheet()
    s_cover_top = ParagraphStyle(
        "CoverTop", parent=base_styles["Normal"], fontName=f"{font_name}-Bold", fontSize=13,
        textColor=BLUE, alignment=TA_CENTER, spaceAfter=10,
    )
    s_cover_title = ParagraphStyle(
        "CoverTitle", parent=base_styles["Normal"], fontName=f"{font_name}-Bold", fontSize=22,
        leading=29, textColor=NAVY, alignment=TA_CENTER, spaceAfter=14,
    )
    s_cover_sub = ParagraphStyle(
        "CoverSub", parent=base_styles["Normal"], fontName=font_name, fontSize=13,
        leading=19, textColor=DARK_TEXT, alignment=TA_CENTER, spaceAfter=24,
    )
    s_h1 = ParagraphStyle(
        "H1", parent=base_styles["Normal"], fontName=f"{font_name}-Bold", fontSize=15,
        leading=21, textColor=NAVY, spaceBefore=10, spaceAfter=8,
    )
    s_h2 = ParagraphStyle(
        "H2", parent=base_styles["Normal"], fontName=f"{font_name}-Bold", fontSize=12,
        leading=17, textColor=BLUE, spaceBefore=10, spaceAfter=5,
    )
    s_body = ParagraphStyle(
        "Body", parent=base_styles["Normal"], fontName=font_name, fontSize=10.2,
        leading=15.5, textColor=DARK_TEXT, alignment=TA_JUSTIFY, spaceAfter=6,
    )
    s_bullet = ParagraphStyle(
        "Bullet", parent=s_body, leftIndent=14, firstLineIndent=-8, spaceAfter=4,
    )
    s_caption = ParagraphStyle(
        "Caption", parent=base_styles["Normal"], fontName=f"{font_name}-Italic", fontSize=9.2,
        leading=13, textColor=colors.HexColor("#475569"), alignment=TA_CENTER, spaceAfter=8,
    )

    doc = SimpleDocTemplate(
        str(out_pdf),
        pagesize=A4,
        leftMargin=2.0 * cm,
        rightMargin=2.0 * cm,
        topMargin=2.0 * cm,
        bottomMargin=2.0 * cm,
        title="Báo cáo BTL Lập trình Khoa học Dữ liệu - Superstore",
        author="Nguyễn Văn Phong - A53558",
    )
    content_width = A4[0] - 4.0 * cm
    story = []

    # ==========================================================================
    # TRANG BÌA
    # ==========================================================================
    story.append(Spacer(1, 2.0 * cm))
    story.append(Paragraph("HỌC PHẦN: LẬP TRÌNH KHOA HỌC DỮ LIỆU", s_cover_top))
    story.append(Paragraph("BÁO CÁO BÀI TẬP LỚN", s_cover_title))
    story.append(
        Paragraph(
            "<b>ĐỀ TÀI 1: PHÂN TÍCH DỮ LIỆU BÁN HÀNG VÀ ĐÁNH GIÁ HIỆU QUẢ KINH DOANH "
            "CỦA CHUỖI CỬA HÀNG SUPERSTORE (2014 – 2017)</b>",
            s_cover_sub,
        )
    )
    story.append(Spacer(1, 1.2 * cm))

    info_data = [
        ["THÔNG TIN SINH VIÊN & DỰ ÁN", ""],
        ["Sinh viên thực hiện", "Nguyễn Văn Phong"],
        ["Mã số sinh viên (MSSV)", "A53558"],
        ["Tập dữ liệu", "Sample - Superstore (9.994 dòng × 21 cột, 2014–2017)"],
        ["Công nghệ sử dụng", "Python, NumPy, Pandas, Matplotlib, Seaborn, Plotly, Streamlit"],
        ["Sản phẩm bàn giao", "Notebook phân tích, 6 biểu đồ 300 DPI, Báo cáo PDF, Slide PPTX, Web Dashboard"],
    ]
    info_tbl = Table(info_data, colWidths=[5.5 * cm, content_width - 5.5 * cm])
    info_tbl.setStyle(
        TableStyle(
            [
                ("SPAN", (0, 0), (1, 0)),
                ("BACKGROUND", (0, 0), (1, 0), NAVY),
                ("TEXTCOLOR", (0, 0), (1, 0), colors.white),
                ("FONTNAME", (0, 0), (1, 0), "VietFont-Bold"),
                ("ALIGN", (0, 0), (1, 0), "CENTER"),
                ("FONTNAME", (0, 1), (0, -1), "VietFont-Bold"),
                ("FONTNAME", (1, 1), (1, -1), "VietFont"),
                ("FONTSIZE", (0, 0), (-1, -1), 10),
                ("LEADING", (0, 0), (-1, -1), 15),
                ("BACKGROUND", (0, 1), (-1, -1), LIGHT_BG),
                ("GRID", (0, 0), (-1, -1), 0.75, BLUE),
                ("TOPPADDING", (0, 0), (-1, -1), 8),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
                ("LEFTPADDING", (0, 0), (-1, -1), 10),
            ]
        )
    )
    story.append(info_tbl)
    story.append(Spacer(1, 3.0 * cm))
    story.append(Paragraph("Năm thực hiện: 2026", ParagraphStyle("Yr", parent=s_cover_top, textColor=DARK_TEXT)))
    story.append(PageBreak())

    # ==========================================================================
    # CHƯƠNG 1
    # ==========================================================================
    story.append(Paragraph("CHƯƠNG 1: GIỚI THIỆU BÀI TOÁN & NGUỒN DỮ LIỆU", s_h1))
    story.append(
        Paragraph(
            "Trong bối cảnh bán lẻ cạnh tranh cao, việc chỉ theo dõi tổng doanh thu không còn đủ để đảm bảo "
            "tăng trưởng bền vững. Nhiều chiến dịch khuyến mãi giúp tăng doanh số ngắn hạn nhưng lại âm thầm "
            "xói mòn lợi nhuận ròng. Đề tài 1 tập trung phân tích toàn diện hoạt động bán hàng của chuỗi bán lẻ "
            "Superstore tại Hoa Kỳ trong 4 năm (2014–2017), nhằm phát hiện các động lực tăng trưởng, nhận diện "
            "các điểm nghẽn gây thua lỗ theo khu vực, danh mục sản phẩm và chính sách chiết khấu.",
            s_body,
        )
    )
    story.append(Paragraph("1.1. Mục tiêu nghiên cứu", s_h2))
    for item in [
        "• Chuẩn hóa tập dữ liệu bán lẻ thành mô hình đa bảng quan hệ (đơn hàng, khách hàng, sản phẩm) và kiểm chứng toàn vẹn dữ liệu.",
        "• Thực hiện quy trình EDA, làm sạch dữ liệu và kỹ thuật tính toán vector/ma trận chuyên sâu bằng NumPy & Pandas.",
        "• Trực quan hóa 6 nhóm biểu đồ trọng tâm để đánh giá xu hướng mùa vụ, hiệu quả khu vực, danh mục và tác động của chiết khấu.",
        "• Xây dựng Web Dashboard tương tác bằng Streamlit + Plotly hỗ trợ ban lãnh đạo lọc và ra quyết định nhanh.",
    ]:
        story.append(Paragraph(item, s_bullet))

    story.append(Paragraph("1.2. Nguồn dữ liệu", s_h2))
    story.append(
        Paragraph(
            "Tập dữ liệu gốc <b>Sample - Superstore.csv</b> (nguồn tham khảo Kaggle Superstore Dataset, mã hóa "
            "<i>latin1</i>) bao gồm <b>9.994 dòng chi tiết giao dịch</b> và <b>21 thuộc tính</b> trong giai đoạn "
            "từ 03/01/2014 đến 30/12/2017, tương ứng <b>5.009 đơn hàng</b>, <b>793 khách hàng</b> và <b>1.862 mã sản phẩm</b>.",
            s_body,
        )
    )

    # ==========================================================================
    # CHƯƠNG 2
    # ==========================================================================
    story.append(Paragraph("CHƯƠNG 2: QUY TRÌNH CHUẨN HÓA BẢNG, KHÁM PHÁ VÀ LÀM SẠCH DỮ LIỆU", s_h1))
    story.append(Paragraph("2.1. Quy tắc tách 4 bảng quan hệ & Kiểm chứng toàn vẹn", s_h2))
    story.append(
        Paragraph(
            "Qua phân tích sâu dữ liệu gốc, có tới <b>766/793 khách hàng</b> phát sinh đơn hàng tại nhiều khu vực "
            "(<i>Region</i>) khác nhau. Nếu đưa thông tin địa lý vào bảng khách hàng và khử trùng lặp, số liệu "
            "doanh thu theo khu vực sau khi gộp bảng sẽ bị sai lệch nghiêm trọng. Do đó, script <code>00_prepare_tables.py</code> "
            "được thiết kế chuẩn hóa như sau:",
            s_body,
        )
    )
    for item in [
        "• <b>customers.csv</b> (793 dòng): Chỉ chứa <code>[Customer ID, Customer Name, Segment]</code>.",
        "• <b>products.xlsx</b> (1.862 dòng): Chứa <code>[Product ID, Category, Sub-Category, Product Name]</code> (khử trùng theo <code>Product ID</code>).",
        "• <b>orders_2014_2015.csv</b> (4.095 dòng) & <b>orders_2016_2017.csv</b> (5.899 dòng): Chứa các trường đơn hàng kèm địa chỉ giao hàng (<code>Region, State, City, Postal Code</code>).",
    ]:
        story.append(Paragraph(item, s_bullet))

    story.append(
        Paragraph(
            f"Sau khi nối dọc 2 bảng đơn hàng bằng <code>pd.concat()</code> và ghép bảng khách hàng, sản phẩm bằng "
            f"<code>pd.merge(..., how='left')</code>, kết quả khớp tuyệt đối: <b>{total_rows:,} dòng</b>, "
            f"<b>{unique_orders:,} đơn hàng</b>, Doanh thu <b>${total_sales:,.2f}</b>, Lợi nhuận <b>${total_profit:,.2f}</b> "
            f"(Biên lợi nhuận <b>{margin:.2f}%</b>).",
            s_body,
        )
    )

    story.append(Paragraph("2.2. Làm sạch và chuẩn hóa dữ liệu", s_h2))
    for item in [
        "• <b>Xử lý giá trị thiếu & trùng lặp:</b> Cài đặt cơ chế xử lý tổng quát (điền trung vị cho cột số, mode cho cột chữ) và kiểm tra 0 dòng trùng lặp hoàn toàn.",
        "• <b>Chuẩn hóa thời gian & mã bưu chính:</b> Chuyển <code>Order Date</code> và <code>Ship Date</code> sang <code>datetime</code>; định dạng <code>Postal Code</code> thành chuỗi 5 ký tự (<code>zfill(5)</code>).",
        f"• <b>Biến dẫn xuất vận chuyển:</b> Tính <code>Shipping_Days = Ship Date - Order Date</code>, đạt trung bình <b>{avg_ship_days:.2f} ngày</b>.",
    ]:
        story.append(Paragraph(item, s_bullet))

    # ==========================================================================
    # CHƯƠNG 3
    # ==========================================================================
    story.append(Paragraph("CHƯƠNG 3: PHƯƠNG PHÁP XỬ LÝ BẰNG NUMPY VÀ PANDAS", s_h1))
    story.append(
        Paragraph(
            "Notebook <code>01_Phan_tich_Superstore.ipynb</code> vận dụng đồng bộ sức mạnh tính toán mảng của NumPy "
            "và thao tác bảng đa chiều của Pandas:",
            s_body,
        )
    )
    for item in [
        "• <b>Vector hóa với NumPy:</b> Chuyển các cột số sang <code>ndarray</code>, tính <code>Profit_Margin</code> và gắn nhãn <code>Status</code> (<i>Có lãi / Bị lỗ</i>) bằng <code>np.where()</code>.",
        "• <b>Thống kê & Ngoại lai (IQR):</b> Tính <code>np.mean()</code>, <code>np.std()</code>, <code>np.var()</code>, phân vị Q1/Q2/Q3/P90 bằng <code>np.percentile()</code> và đếm số lượng giao dịch ngoại lai theo ngưỡng IQR.",
        f"• <b>Ma trận tương quan, Hiệp phương sai & Broadcasting:</b> Dùng <code>np.corrcoef()</code> (ghi nhận tương quan nghịch giữa <i>Discount</i> và <i>Profit</i> là <b>r = {pearson_r:.4f}</b>), <code>np.cov()</code> và chuẩn hóa Z-score bằng Broadcasting.",
        "• <b>Truy xuất cực trị, Lũy kế & Kiểm chứng Dot Product:</b> Dùng <code>np.argmax()</code>/<code>np.argmin()</code> tìm giao dịch lãi cao nhất/lỗ nặng nhất; <code>np.cumsum()</code> theo dõi doanh thu cộng dồn 48 tháng; và <code>np.dot(Sales/Quantity, Quantity)</code> xác minh tổng doanh thu $2,297,200.86.",
        "• <b>Kỹ thuật Pandas nâng cao:</b> Tạo <code>Order_Size</code> bằng <code>apply()</code>; dùng <code>groupby('Region')['Sales'].transform('mean')</code> giữ nguyên 9.994 dòng để so sánh từng đơn với trung bình khu vực (khác biệt với <code>agg()</code> nén theo nhóm); lập bảng chéo <code>pd.pivot_table()</code> và <code>pd.crosstab(normalize='index', margins=True)</code>.",
    ]:
        story.append(Paragraph(item, s_bullet))

    # ==========================================================================
    # CHƯƠNG 4
    # ==========================================================================
    story.append(PageBreak())
    story.append(Paragraph("CHƯƠNG 4: KẾT QUẢ TRỰC QUAN HÓA, KPI & PHÂN TÍCH KINH DOANH", s_h1))
    story.append(Paragraph("4.1. Bảng tổng hợp các chỉ số KPI cốt lõi (2014 – 2017)", s_h2))

    kpi_table_data = [
        ["Chỉ số KPI", "Giá trị thực tế", "Ghi chú phân tích"],
        ["Tổng Doanh thu (Sales)", f"${total_sales:,.2f}", f"Trên {total_rows:,} dòng giao dịch ({unique_orders:,} đơn hàng)"],
        ["Tổng Lợi nhuận (Profit)", f"${total_profit:,.2f}", "Lợi nhuận ròng sau chiết khấu"],
        ["Biên lợi nhuận chung", f"{margin:.2f}%", "Mức trung bình toàn chuỗi 4 năm"],
        ["Quy mô khách hàng & sản phẩm", f"{unique_customers:,} KH / {unique_products:,} SP", "Phân bổ tại 4 khu vực, 3 danh mục"],
        ["Tỷ lệ dòng đơn bị lỗ", f"{loss_rate:.2f}%", f"{loss_lines:,} / {total_rows:,} dòng có Profit < 0"],
        ["Hệ số tương quan Discount - Profit", f"r = {pearson_r:.4f}", "Chiết khấu càng cao, lợi nhuận càng giảm mạnh"],
    ]
    story.append(styled_table(kpi_table_data, col_widths=[5.5 * cm, 4.2 * cm, content_width - 9.7 * cm]))
    story.append(Spacer(1, 0.35 * cm))

    # Bảng tổng hợp theo Khu vực + Crosstab tỷ lệ lỗ
    story.append(Paragraph("4.2. Hiệu quả kinh doanh và Tỷ lệ đơn lỗ theo Khu vực", s_h2))
    reg_agg = (
        df.groupby("Region", as_index=False)
        .agg(
            Orders=("Order ID", "nunique"),
            Sales=("Sales", "sum"),
            Profit=("Profit", "sum"),
            Loss_Pct=("Profit", lambda s: (s < 0).mean() * 100),
        )
        .sort_values("Sales", ascending=False)
    )
    reg_rows = [["Khu vực", "Số đơn hàng", "Doanh thu (USD)", "Lợi nhuận (USD)", "Biên LN (%)", "Tỷ lệ dòng lỗ (%)"]]
    for _, r in reg_agg.iterrows():
        m = (r["Profit"] / r["Sales"]) * 100
        reg_rows.append([
            r["Region"],
            f"{int(r['Orders']):,}",
            f"${r['Sales']:,.2f}",
            f"${r['Profit']:,.2f}",
            f"{m:.2f}%",
            f"{r['Loss_Pct']:.2f}%",
        ])
    story.append(styled_table(reg_rows, col_widths=[2.4 * cm, 2.5 * cm, 3.3 * cm, 3.3 * cm, 2.5 * cm, 3.0 * cm], align_right_cols={1, 2, 3, 4, 5}))
    story.append(Spacer(1, 0.35 * cm))

    # Bảng theo Khung giảm giá
    story.append(Paragraph("4.3. Tổng hợp Lợi nhuận theo Khung mức giảm giá (Discount Tiers)", s_h2))
    df["Disc_Tier"] = pd.cut(
        df["Discount"], bins=[-0.01, 0.0, 0.2, 0.4, 1.0],
        labels=["0% (Không giảm)", "1% – 20%", "21% – 40%", "> 40% (Giảm sâu)"],
    )
    tier_agg = df.groupby("Disc_Tier", observed=False).agg(
        Lines=("Row ID", "count"),
        Sales=("Sales", "sum"),
        Profit=("Profit", "sum"),
        Loss_Pct=("Profit", lambda s: (s < 0).mean() * 100),
    ).reset_index()
    tier_rows = [["Khung giảm giá", "Số dòng", "Doanh thu (USD)", "Lợi nhuận (USD)", "Tỷ lệ dòng lỗ (%)"]]
    for _, r in tier_agg.iterrows():
        tier_rows.append([
            str(r["Disc_Tier"]),
            f"{int(r['Lines']):,}",
            f"${r['Sales']:,.2f}",
            f"${r['Profit']:,.2f}",
            f"{r['Loss_Pct']:.2f}%",
        ])
    story.append(styled_table(tier_rows, col_widths=[4.0 * cm, 2.4 * cm, 3.6 * cm, 3.6 * cm, 3.4 * cm], align_right_cols={1, 2, 3, 4}))
    story.append(Spacer(1, 0.4 * cm))

    # 6 Biểu đồ & 6 Nhận xét kinh doanh chi tiết
    charts_info = [
        (
            "01_monthly_sales_profit_trend.png",
            "Hình 4.1: Xu hướng Doanh thu & Lợi nhuận theo Tháng (2014–2017)",
            "<b>Nhận xét 1 (Tính mùa vụ & Tăng trưởng):</b> Doanh thu tăng trưởng liên tục qua 4 năm và đạt đỉnh rõ rệt "
            "vào Quý 4 (tháng 9, 11, 12). Tháng 2017-11 ghi nhận doanh thu kỷ lục $118,447.83; tháng 2016-12 đạt lợi nhuận "
            "cao nhất $17,885.31. Ngược lại, tháng 1–2 đầu năm là giai đoạn thấp điểm cần tối ưu chi phí vận hành.",
        ),
        (
            "02_region_sales_profit.png",
            "Hình 4.2: So sánh Doanh thu và Lợi nhuận theo Khu vực",
            "<b>Nhận xét 2 (Hiệu suất khu vực):</b> West dẫn đầu cả doanh thu ($725,457.82) lẫn lợi nhuận ($108,418.45, "
            "biên LN 14.94%) với tỷ lệ lỗ thấp nhất (9.93%). East xếp thứ hai ($91,522.78 lợi nhuận). Điểm cảnh báo nghiêm "
            "trọng là Central: doanh thu đạt $501,239.89 nhưng lợi nhuận chỉ $39,706.36 (biên LN 7.92%) và tỷ lệ dòng lỗ lên tới 31.90%.",
        ),
        (
            "03_top10_products_sales_vs_profit.png",
            "Hình 4.3: Top 10 Sản phẩm Doanh thu cao nhất vs. Top 10 Lợi nhuận cao nhất",
            "<b>Nhận xét 3 (Nghịch lý Doanh thu vs Lợi nhuận):</b> Canon imageCLASS 2200 Advanced Copier là sản phẩm ngôi sao "
            "số 1 ở cả doanh thu ($61,599.82) và lợi nhuận ($25,199.93). Tuy nhiên, sản phẩm top 3 doanh thu là Cisco TelePresence "
            "System EX90 ($22,638.48) lại lỗ -$1,811.08 do chiết khấu sâu, cho thấy không thể đánh giá hiệu quả chỉ bằng doanh số.",
        ),
        (
            "04_top10_loss_products.png",
            "Hình 4.4: Top 10 Sản phẩm gây lỗ nặng nhất toàn hệ thống",
            "<b>Nhận xét 4 (Sản phẩm bào mòn lợi nhuận):</b> Đứng đầu thua lỗ là Cubify CubeX 3D Printer Double Head Print "
            "(-$8,879.97), tiếp theo là Lexmark MX611dhe (-$4,589.97) và Cubify CubeX Triple Head (-$3,839.99). Phần lớn nhóm "
            "gây lỗ là thiết bị giá trị lớn hoặc nội thất cồng kềnh khi áp dụng mức giảm giá từ 40% đến 70%.",
        ),
        (
            "05_heatmap_region_category_profit.png",
            "Hình 4.5: Heatmap Lợi nhuận theo Khu vực × Danh mục",
            "<b>Nhận xét 5 (Điểm nghẽn Central × Furniture):</b> 11/12 ô giao cắt đều có lãi dương, dẫn đầu là West × Office Supplies "
            "(+$52,610) và East × Technology (+$47,462). Ô duy nhất âm là Central × Furniture (-$2,871), khẳng định đây là tâm điểm "
            "cần tái cấu trúc giá vốn, vận chuyển và chiết khấu nội thất.",
        ),
        (
            "06_discount_vs_profit_impact.png",
            "Hình 4.6: Tác động của Mức giảm giá (Discount) đến Lợi nhuận (Profit)",
            "<b>Nhận xét 6 (Ngưỡng cảnh báo chiết khấu 20%):</b> Nhóm không giảm giá (0%) mang lại +$320,987.60 với 0% đơn lỗ; "
            "nhóm 1–20% vẫn có lãi +$100,785.47 (13.75% lỗ). Tuy nhiên, khi giảm 21–40%, tỷ lệ lỗ vọt lên 90.22% (-$35,817.47) "
            "và khi giảm > 40%, 100% đơn hàng đều lỗ (-$99,558.59).",
        ),
    ]

    for fname, cap, insight in charts_info:
        img_file = charts_dir / fname
        if img_file.exists():
            block = KeepTogether([
                scaled_image(img_file, content_width, max_height=9.0 * cm),
                Paragraph(cap, s_caption),
                Paragraph(insight, s_body),
                Spacer(1, 0.35 * cm),
            ])
            story.append(block)

    # ==========================================================================
    # CHƯƠNG 5
    # ==========================================================================
    story.append(PageBreak())
    story.append(Paragraph("CHƯƠNG 5: WEB DASHBOARD TƯƠNG TÁC, ĐỀ XUẤT GIẢI PHÁP & KẾT LUẬN", s_h1))
    story.append(Paragraph("5.1. Giới thiệu Web Dashboard tương tác (Streamlit + Plotly)", s_h2))
    story.append(
        Paragraph(
            "Bên cạnh báo cáo tĩnh, nhóm đã xây dựng ứng dụng Web Dashboard tại <code>code/app.py</code> bằng "
            "<b>Streamlit</b> và <b>Plotly</b>. Dashboard cung cấp thanh bộ lọc đa chiều theo Thời gian, Khu vực, "
            "Danh mục và Phân khúc; tự động cập nhật 5 thẻ KPI Executive, biểu đồ xu hướng tháng, Heatmap Khu vực × Danh mục, "
            "3 tab xếp hạng Top 10 sản phẩm lãi/lỗ, biểu đồ phân tán Discount vs. Profit kèm hệ số tương quan tính động bằng "
            "<code>np.corrcoef()</code> và chức năng tải về dữ liệu đã lọc (.csv).",
            s_body,
        )
    )

    story.append(Paragraph("5.2. Đề xuất giải pháp quản trị kinh doanh", s_h2))
    for item in [
        "• <b>1. Áp dụng trần chiết khấu 20%:</b> Khóa ngưỡng giảm giá tự động ở mức tối đa 20% trên hệ thống bán hàng; mọi ngoại lệ > 20% phải được quản lý phê duyệt, qua đó chặn đứng khoản lỗ $135,376 từ nhóm giảm giá sâu.",
        "• <b>2. Tái cấu trúc nhóm Furniture & thị trường Central:</b> Đàm phán lại chi phí logistics và giá nhập cho các mặt hàng Tables/Bookcases và máy in 3D lỗ nặng; áp dụng chính sách miễn giảm phí vận chuyển theo giá trị đơn hàng tối thiểu thay vì giảm giá trực tiếp.",
        "• <b>3. Đẩy mạnh danh mục Technology & Office Supplies tại West/East:</b> Tập trung nguồn lực tiếp thị vào nhóm sản phẩm biên lợi nhuận cao (như dòng máy photocopy Canon/HP) ở các khu vực đang vận hành hiệu quả.",
        "• <b>4. Hoạch định tồn kho theo mùa vụ Quý 4:</b> Chuẩn bị hàng hóa và năng lực giao nhận từ cuối tháng 8 để đón sóng doanh thu tháng 11–12, đồng thời thiết kế gói combo không giảm giá sâu nhằm cải thiện doanh số Quý 1–2.",
    ]:
        story.append(Paragraph(item, s_bullet))

    story.append(Paragraph("5.3. Kết luận", s_h2))
    story.append(
        Paragraph(
            "Bài tập lớn đã hoàn thiện trọn vẹn chuỗi quy trình Khoa học Dữ liệu: từ chuẩn hóa dữ liệu quan hệ không sai lệch "
            "khu vực, xử lý tính toán vector/ma trận bằng NumPy và Pandas, trực quan hóa chuyên sâu bằng Matplotlib/Seaborn, "
            "đến xây dựng sản phẩm Web Dashboard tương tác, báo cáo PDF và slide thuyết trình tự động. Các phát hiện và khuyến nghị "
            "từ dữ liệu giúp chuỗi Superstore chuyển dịch từ tư duy chạy theo doanh số sang tối ưu hóa lợi nhuận bền vững.",
            s_body,
        )
    )

    doc.build(story, onLaterPages=draw_footer)
    print(f"Đã tạo Báo cáo PDF thành công: {out_pdf} ({out_pdf.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
