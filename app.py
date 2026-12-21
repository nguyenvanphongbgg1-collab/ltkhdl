"""
Web Dashboard Tương Tác - Phân Tích Dữ Liệu Bán Hàng Superstore (2014 - 2017)
Xây dựng bằng Streamlit + Plotly + Pandas + NumPy (Sẵn sàng Deploy Streamlit Cloud).

Gồm 2 chế độ điều hướng:
1. 📊 Phân tích Tổng quan (Executive Overview Dashboard + Auto Insights + Discount Tiers)
2. ⚡ Trung tâm Mô phỏng Động (Dynamic Models render đơn lẻ chống lag:
   Animated Racing/Bubble Charts, Full-Year 2017 Live Streaming, Animated US Map,
   Seasonal Monte Carlo 2018, Cached Interactive 3D Analytics)
"""

from pathlib import Path
import time
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(
    page_title="Superstore BI & Dynamic Models",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Ánh xạ tên bang Hoa Kỳ sang mã 2 chữ cái chuẩn USPS (đủ 49 bang trong Superstore + AK/HI)
US_STATE_TO_ABBREV: dict[str, str] = {
    "Alabama": "AL", "Alaska": "AK", "Arizona": "AZ", "Arkansas": "AR",
    "California": "CA", "Colorado": "CO", "Connecticut": "CT", "Delaware": "DE",
    "District of Columbia": "DC", "Florida": "FL", "Georgia": "GA", "Hawaii": "HI",
    "Idaho": "ID", "Illinois": "IL", "Indiana": "IN", "Iowa": "IA",
    "Kansas": "KS", "Kentucky": "KY", "Louisiana": "LA", "Maine": "ME",
    "Maryland": "MD", "Massachusetts": "MA", "Michigan": "MI", "Minnesota": "MN",
    "Mississippi": "MS", "Missouri": "MO", "Montana": "MT", "Nebraska": "NE",
    "Nevada": "NV", "New Hampshire": "NH", "New Jersey": "NJ", "New Mexico": "NM",
    "New York": "NY", "North Carolina": "NC", "North Dakota": "ND", "Ohio": "OH",
    "Oklahoma": "OK", "Oregon": "OR", "Pennsylvania": "PA", "Rhode Island": "RI",
    "South Carolina": "SC", "South Dakota": "SD", "Tennessee": "TN", "Texas": "TX",
    "Utah": "UT", "Vermont": "VT", "Virginia": "VA", "Washington": "WA",
    "West Virginia": "WV", "Wisconsin": "WI", "Wyoming": "WY",
}

# Bảng màu đồng bộ chuẩn Executive SaaS
PALETTE = {
    "navy": "#0F172A",
    "primary": "#2563EB",
    "emerald": "#10B981",
    "rose": "#EF4444",
    "amber": "#F59E0B",
    "slate": "#64748B",
    "grid": "#E2E8F0",
    "surface": "#FFFFFF",
}

CATEGORY_COLORS = {
    "Technology": "#2563EB",
    "Office Supplies": "#10B981",
    "Furniture": "#EF4444",
}

# Cấu hình toolbar Plotly gọn gàng, ổn định khi zoom/resize
PLOTLY_CONFIG = {
    "displaylogo": False,
    "responsive": True,
    "modeBarButtonsToRemove": ["lasso2d", "select2d", "autoScale2d"],
}

# Custom CSS chuẩn Modern BI / SaaS Dashboard (khóa tương phản sáng, chống mờ chữ khi Dark Mode)
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
        color: #0F172A;
    }
    .stApp {
        background-color: #F8FAFC;
        color: #0F172A;
    }
    .block-container {
        padding-top: 1.4rem;
        padding-bottom: 2.5rem;
        max-width: 1440px;
    }
    section[data-testid="stSidebar"] {
        background-color: #FFFFFF;
        border-right: 1px solid #E2E8F0;
    }

    /* Hero Banner */
    .hero-banner {
        background: linear-gradient(135deg, #0F172A 0%, #1E3A8A 55%, #2563EB 100%);
        padding: 1.5rem 2rem;
        border-radius: 16px;
        color: #FFFFFF;
        box-shadow: 0 10px 25px rgba(15, 23, 42, 0.14);
        margin-bottom: 1.15rem;
        display: flex;
        justify-content: space-between;
        align-items: center;
        flex-wrap: wrap;
        gap: 1rem;
    }
    .hero-title {
        margin: 0;
        font-size: 1.6rem;
        font-weight: 800;
        letter-spacing: -0.02em;
        color: #FFFFFF !important;
    }
    .hero-sub {
        margin: 0.35rem 0 0 0;
        font-size: 0.92rem;
        color: #CBD5E1 !important;
    }
    .hero-badges {
        display: flex;
        gap: 0.5rem;
        flex-wrap: wrap;
    }
    .hero-badge {
        background: rgba(255, 255, 255, 0.14);
        border: 1px solid rgba(255, 255, 255, 0.22);
        backdrop-filter: blur(6px);
        padding: 0.35rem 0.75rem;
        border-radius: 999px;
        font-size: 0.78rem;
        font-weight: 600;
        color: #F8FAFC !important;
    }

    /* Pill-style Mode & Model Switcher */
    div[role="radiogroup"] {
        background: #FFFFFF;
        padding: 0.35rem;
        border-radius: 12px;
        border: 1px solid #E2E8F0;
        box-shadow: 0 2px 6px rgba(15, 23, 42, 0.04);
        display: inline-flex;
        flex-wrap: wrap;
        gap: 0.4rem;
    }
    div[role="radiogroup"] label {
        border-radius: 9px !important;
        padding: 0.42rem 0.95rem !important;
        margin: 0 !important;
        font-weight: 600 !important;
        color: #0F172A !important;
        transition: all 0.15s ease;
    }

    /* KPI Cards */
    .kpi-card {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 14px;
        padding: 1.05rem 1.2rem;
        box-shadow: 0 2px 10px rgba(15, 23, 42, 0.04);
        transition: transform 0.16s ease, box-shadow 0.16s ease;
        position: relative;
        overflow: hidden;
    }
    .kpi-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 20px rgba(15, 23, 42, 0.08);
    }
    .kpi-card::before {
        content: "";
        position: absolute;
        top: 0; left: 0; right: 0;
        height: 4px;
        background: #2563EB;
    }
    .kpi-card.profit-pos::before { background: #10B981; }
    .kpi-card.loss-warn::before { background: #EF4444; }
    .kpi-card.amber-accent::before { background: #F59E0B; }

    .kpi-top {
        display: flex;
        justify-content: space-between;
        align-items: center;
    }
    .kpi-label {
        font-size: 0.76rem;
        color: #64748B;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }
    .kpi-pill {
        font-size: 0.72rem;
        font-weight: 600;
        padding: 0.14rem 0.5rem;
        border-radius: 999px;
        background: #EFF6FF;
        color: #1D4ED8;
    }
    .kpi-card.profit-pos .kpi-pill { background: #ECFDF5; color: #047857; }
    .kpi-card.loss-warn .kpi-pill { background: #FEF2F2; color: #B91C1C; }
    .kpi-card.amber-accent .kpi-pill { background: #FFFBEB; color: #B45309; }

    .kpi-value {
        font-size: 1.62rem;
        font-weight: 800;
        color: #0F172A;
        margin-top: 0.35rem;
        font-variant-numeric: tabular-nums;
        letter-spacing: -0.02em;
    }
    .kpi-sub {
        font-size: 0.78rem;
        color: #64748B;
        margin-top: 0.25rem;
    }

    /* Section, Auto Insights & Alert Styling */
    .section-title {
        font-size: 1.08rem;
        font-weight: 700;
        color: #0F172A;
        margin: 0 0 0.2rem 0;
    }
    .section-desc {
        font-size: 0.84rem;
        color: #64748B;
        margin: 0 0 0.8rem 0;
    }
    .insight-box {
        background: linear-gradient(135deg, #EFF6FF 0%, #F8FAFC 100%);
        border: 1px solid #BFDBFE;
        border-left: 5px solid #2563EB;
        border-radius: 12px;
        padding: 1rem 1.25rem;
        color: #0F172A;
        margin-bottom: 0.5rem;
    }
    .insight-box ul {
        margin: 0.45rem 0 0 0;
        padding-left: 1.2rem;
    }
    .insight-box li {
        margin-bottom: 0.35rem;
        font-size: 0.9rem;
        line-height: 1.5;
        color: #1E293B;
    }
    .alert-box {
        background: #FEF2F2;
        border: 1px solid #FECACA;
        border-left: 5px solid #EF4444;
        padding: 0.75rem 1rem;
        border-radius: 10px;
        color: #991B1B;
        font-weight: 600;
        font-size: 0.88rem;
        margin-bottom: 0.7rem;
    }

    /* Clean Tabs (dùng cho Top 10 sản phẩm ở Chế độ 1) */
    .stTabs [data-baseweb="tab-list"] {
        gap: 0.5rem;
        background: transparent;
    }
    .stTabs [data-baseweb="tab"] {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 10px;
        padding: 0.5rem 1rem;
        font-weight: 600;
        color: #475569;
    }
    .stTabs [aria-selected="true"] {
        background: #0F172A !important;
        color: #FFFFFF !important;
        border-color: #0F172A !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def apply_chart_theme(
    fig: go.Figure,
    title: str = "",
    height: int = 410,
    margin: dict | None = None,
    legend_top: bool = True,
    uirevision: str = "keep_zoom",
) -> go.Figure:
    """Áp dụng giao diện thống nhất, chống vỡ chữ và giữ bố cục ổn định khi zoom/resize."""
    layout_kwargs = dict(
        template="plotly_white",
        height=height,
        autosize=True,
        uirevision=uirevision,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="#FFFFFF",
        font=dict(family="Inter, Arial, sans-serif", size=12, color="#1E293B"),
        margin=margin or dict(l=55, r=28, t=68 if title else 36, b=52),
        hoverlabel=dict(
            bgcolor="#0F172A",
            bordercolor="#0F172A",
            font=dict(color="#FFFFFF", size=12, family="Inter, Arial, sans-serif"),
        ),
    )
    if title:
        layout_kwargs["title"] = dict(
            text=f"<b>{title}</b>",
            x=0.0,
            xanchor="left",
            y=0.97,
            yanchor="top",
            font=dict(size=15, color="#0F172A"),
        )
    if legend_top:
        layout_kwargs["legend"] = dict(
            orientation="h",
            yanchor="bottom",
            y=1.01,
            xanchor="right",
            x=1.0,
            bgcolor="rgba(255,255,255,0.7)",
            font=dict(size=11.5),
            title_text="",
        )
    fig.update_layout(**layout_kwargs)
    fig.update_xaxes(
        showgrid=True,
        gridcolor="#F1F5F9",
        zeroline=False,
        automargin=True,
        linecolor="#CBD5E1",
        tickfont=dict(size=11, color="#475569"),
    )
    fig.update_yaxes(
        showgrid=True,
        gridcolor="#F1F5F9",
        zeroline=False,
        automargin=True,
        linecolor="#CBD5E1",
        tickfont=dict(size=11, color="#475569"),
    )
    return fig


@st.cache_data
def load_data() -> tuple[pd.DataFrame, str]:
    """Đọc dữ liệu đã làm sạch hoặc tự động fallback về dữ liệu gốc (tự dò nhiều cấp thư mục)."""
    script_dir = Path(__file__).resolve().parent
    cwd = Path.cwd().resolve()

    search_dirs = [
        script_dir / "data",
        script_dir.parent / "data",
        script_dir,
        cwd / "data",
        cwd,
    ]

    cleaned_path = None
    raw_path = None
    for d in search_dirs:
        if (d / "superstore_cleaned.csv").exists():
            cleaned_path = d / "superstore_cleaned.csv"
            break
    if cleaned_path is None:
        for root in (script_dir, cwd):
            matches = list(root.rglob("superstore_cleaned.csv"))
            if matches:
                cleaned_path = matches[0]
                break

    if cleaned_path is None:
        for d in search_dirs:
            if (d / "Sample - Superstore.csv").exists():
                raw_path = d / "Sample - Superstore.csv"
                break
        if raw_path is None:
            for root in (script_dir, cwd):
                matches = list(root.rglob("Sample - Superstore.csv"))
                if matches:
                    raw_path = matches[0]
                    break

    if cleaned_path is not None and cleaned_path.exists():
        df = pd.read_csv(cleaned_path, encoding="utf-8-sig")
        df["Order Date"] = pd.to_datetime(df["Order Date"], format="mixed")
        df["Ship Date"] = pd.to_datetime(df["Ship Date"], format="mixed")
        df["Postal Code"] = (
            df["Postal Code"].astype(str).str.replace(r"\.0$", "", regex=True).str.zfill(5)
        )
        source_note = str(cleaned_path.name)
    elif raw_path is not None and raw_path.exists():
        df = pd.read_csv(raw_path, encoding="latin1")
        df = df.drop_duplicates().reset_index(drop=True)
        df["Order Date"] = pd.to_datetime(df["Order Date"], format="mixed")
        df["Ship Date"] = pd.to_datetime(df["Ship Date"], format="mixed")
        df["Postal Code"] = df["Postal Code"].fillna(0).astype(int).astype(str).str.zfill(5)
        df["Shipping_Days"] = (df["Ship Date"] - df["Order Date"]).dt.days
        df["Year"] = df["Order Date"].dt.year
        df["Quarter"] = df["Order Date"].dt.quarter
        df["Month"] = df["Order Date"].dt.month
        df["Year_Month"] = df["Order Date"].dt.to_period("M").astype(str)
        df["Profit_Margin"] = np.where(df["Sales"] > 0, (df["Profit"] / df["Sales"]) * 100, 0.0)
        df["Status"] = np.where(df["Profit"] < 0, "Bị lỗ", "Có lãi")
        source_note = f"{raw_path.name} (fallback)"
    else:
        raise FileNotFoundError(
            f"Không tìm thấy superstore_cleaned.csv hoặc Sample - Superstore.csv trong {script_dir} và {cwd}. "
            "Hãy đảm bảo đã upload thư mục data/ lên GitHub repository."
        )

    df["Year_Quarter"] = df["Order Date"].dt.to_period("Q").astype(str)
    return df, source_note


def render_kpi_card(label: str, value: str, sub: str, pill: str = "", variant: str = "") -> str:
    cls = f"kpi-card {variant}".strip()
    pill_html = f'<span class="kpi-pill">{pill}</span>' if pill else ""
    return (
        f'<div class="{cls}">'
        f'<div class="kpi-top"><span class="kpi-label">{label}</span>{pill_html}</div>'
        f'<div class="kpi-value">{value}</div>'
        f'<div class="kpi-sub">{sub}</div>'
        f"</div>"
    )


# ==============================================================================
# CÁC HÀM XỬ LÝ & TỔNG HỢP DỮ LIỆU (PURE, CACHED & TESTABLE)
# ==============================================================================
def build_product_ranking_data(df_sub: pd.DataFrame) -> pd.DataFrame:
    """
    Gom nhóm theo Product Name (lấy Category và Sub-Category đầu tiên) để khớp 100%
    với Notebook phân tích chính, đồng thời xử lý chống trùng nhãn trục Y khi cắt Short_Name.
    """
    prod_agg = (
        df_sub.groupby("Product Name", as_index=False)
        .agg(
            Category=("Category", "first"),
            Sub_Category=("Sub-Category", "first"),
            Sales=("Sales", "sum"),
            Profit=("Profit", "sum"),
            Quantity=("Quantity", "sum"),
        )
        .rename(columns={"Sub_Category": "Sub-Category"})
    )

    base_shorts = [
        str(name) if len(str(name)) <= 42 else str(name)[:39] + "..."
        for name in prod_agg["Product Name"]
    ]
    counts: dict[str, int] = {}
    for s in base_shorts:
        counts[s] = counts.get(s, 0) + 1

    seen: dict[str, int] = {}
    unique_shorts: list[str] = []
    for s in base_shorts:
        if counts[s] > 1:
            seen[s] = seen.get(s, 0) + 1
            unique_shorts.append(f"{s} #{seen[s]}")
        else:
            unique_shorts.append(s)

    prod_agg["Short_Name"] = unique_shorts
    return prod_agg


def build_discount_tier_summary(df_sub: pd.DataFrame) -> pd.DataFrame:
    """Tổng hợp Lợi nhuận và Tỷ lệ dòng lỗ (%) theo 4 khung giảm giá chuẩn của Notebook."""
    tmp = df_sub.copy()
    tmp["Disc_Tier"] = pd.cut(
        tmp["Discount"],
        bins=[-0.01, 0.0, 0.2, 0.4, 1.0],
        labels=["0% (Không giảm)", "1%–20%", "21%–40%", ">40% (Giảm sâu)"],
    )
    tier_df = (
        tmp.groupby("Disc_Tier", observed=False)
        .agg(
            Lines=("Order ID", "count"),
            Sum_Profit=("Profit", "sum"),
            Avg_Profit=("Profit", "mean"),
            Loss_Pct=("Profit", lambda s: float((s < 0).mean() * 100.0) if len(s) > 0 else 0.0),
        )
        .reset_index()
    )
    tier_df["Disc_Tier"] = tier_df["Disc_Tier"].astype(str)
    tier_df["Sum_Profit"] = tier_df["Sum_Profit"].fillna(0.0)
    tier_df["Avg_Profit"] = tier_df["Avg_Profit"].fillna(0.0)
    tier_df["Loss_Pct"] = tier_df["Loss_Pct"].fillna(0.0)
    return tier_df


def generate_auto_insights(df_sub: pd.DataFrame, prod_agg: pd.DataFrame) -> list[str]:
    """Sinh 3 nhận xét quản trị tự động khớp 100% với bộ lọc hiện tại."""
    insights: list[str] = []

    # 1. Khu vực dẫn đầu vs. kém hiệu quả nhất
    reg_df = (
        df_sub.groupby("Region", as_index=False)
        .agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"))
    )
    reg_df["Margin"] = np.where(reg_df["Sales"] > 0, reg_df["Profit"] / reg_df["Sales"] * 100.0, 0.0)
    reg_df = reg_df.sort_values("Profit", ascending=False).reset_index(drop=True)
    if len(reg_df) >= 2:
        best_r = reg_df.iloc[0]
        worst_r = reg_df.iloc[-1]
        insights.append(
            f"<b>Hiệu suất Khu vực:</b> <b>{best_r['Region']}</b> dẫn đầu lợi nhuận với "
            f"<b>${best_r['Profit']:,.2f}</b> (biên LN <b>{best_r['Margin']:.2f}%</b>), trong khi "
            f"<b>{worst_r['Region']}</b> đạt mức thấp nhất với <b>${worst_r['Profit']:,.2f}</b> "
            f"(biên LN <b>{worst_r['Margin']:.2f}%</b>)."
        )
    elif len(reg_df) == 1:
        only_r = reg_df.iloc[0]
        insights.append(
            f"<b>Hiệu suất Khu vực ({only_r['Region']}):</b> Ghi nhận doanh thu "
            f"<b>${only_r['Sales']:,.2f}</b> và lợi nhuận ròng <b>${only_r['Profit']:,.2f}</b> "
            f"(biên LN <b>{only_r['Margin']:.2f}%</b>)."
        )

    # 2. Sản phẩm lãi cao nhất vs. lỗ nặng nhất
    if not prod_agg.empty:
        best_p = prod_agg.nlargest(1, "Profit").iloc[0]
        loss_p_df = prod_agg[prod_agg["Profit"] < 0]
        if not loss_p_df.empty:
            worst_p = loss_p_df.nsmallest(1, "Profit").iloc[0]
            insights.append(
                f"<b>Cực trị Sản phẩm:</b> Mặt hàng sinh lời số 1 là <b>{best_p['Product Name']}</b> "
                f"(<b>+${best_p['Profit']:,.2f}</b>), ngược lại sản phẩm gây lỗ nặng nhất là "
                f"<b>{worst_p['Product Name']}</b> (<b>-${abs(worst_p['Profit']):,.2f}</b>)."
            )
        else:
            insights.append(
                f"<b>Cực trị Sản phẩm:</b> Mặt hàng sinh lời số 1 là <b>{best_p['Product Name']}</b> "
                f"(<b>+${best_p['Profit']:,.2f}</b>); hiện <b>không có sản phẩm nào bị lỗ ròng</b> trong bộ lọc này."
            )

    # 3. Tổn thất từ các đơn hàng giảm giá > 20%
    high_disc = df_sub[df_sub["Discount"] > 0.20]
    high_disc_loss = high_disc[high_disc["Profit"] < 0]
    if not high_disc_loss.empty:
        loss_sum = abs(float(high_disc_loss["Profit"].sum()))
        hd_loss_rate = len(high_disc_loss) / len(high_disc) * 100.0
        insights.append(
            f"<b>Tác động Giảm giá sâu (>20%):</b> Phát sinh <b>{len(high_disc_loss):,}/{len(high_disc):,}</b> "
            f"dòng đơn bị lỗ (tỷ lệ lỗ <b>{hd_loss_rate:.1f}%</b>), làm bốc hơi tổng cộng "
            f"<b>-${loss_sum:,.2f}</b> lợi nhuận."
        )
    else:
        insights.append(
            "<b>Tác động Giảm giá sâu (>20%):</b> Không phát sinh dòng đơn hàng nào bị lỗ do chiết khấu vượt 20% trong phạm vi đang lọc."
        )

    return insights


@st.cache_data
def build_racing_and_bubble_data(df: pd.DataFrame, freq: str = "M") -> pd.DataFrame:
    """
    Tổng hợp doanh thu, lợi nhuận, số lượng theo Tháng (48 bước) hoặc Quý (16 bước) × Sub-Category.
    Điền đầy đủ các kỳ bị thiếu bằng 0 để hoạt ảnh mượt mà, tính doanh thu lũy kế và lợi nhuận lũy kế.
    """
    time_col = "Year_Month" if freq == "M" else "Year_Quarter"
    all_periods = sorted(df[time_col].dropna().unique().tolist())
    subcat_cat = (
        df[["Sub-Category", "Category"]]
        .drop_duplicates(subset=["Sub-Category"], keep="first")
        .sort_values("Sub-Category")
    )
    all_subcats = subcat_cat["Sub-Category"].tolist()

    agg = (
        df.groupby([time_col, "Sub-Category"], as_index=False)
        .agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"), Quantity=("Quantity", "sum"))
    )

    full_idx = pd.MultiIndex.from_product(
        [all_periods, all_subcats], names=[time_col, "Sub-Category"]
    )
    full_df = (
        agg.set_index([time_col, "Sub-Category"])
        .reindex(full_idx, fill_value=0.0)
        .reset_index()
        .merge(subcat_cat, on="Sub-Category", how="left")
        .rename(columns={time_col: "Period"})
    )
    full_df = full_df.sort_values(["Sub-Category", "Period"]).reset_index(drop=True)
    full_df["Cumulative_Sales"] = full_df.groupby("Sub-Category")["Sales"].cumsum()
    full_df["Cumulative_Profit"] = full_df.groupby("Sub-Category")["Profit"].cumsum()
    full_df["Cumulative_Qty"] = full_df.groupby("Sub-Category")["Quantity"].cumsum().clip(lower=1.0)
    full_df["Quantity"] = full_df["Quantity"].fillna(0.0).clip(lower=0.0)
    full_df = full_df.sort_values(["Period", "Cumulative_Sales"], ascending=[True, True]).reset_index(drop=True)
    return full_df


@st.cache_data
def build_us_map_data(df: pd.DataFrame, freq: str = "M") -> pd.DataFrame:
    """
    Ánh xạ State -> State_Code và tổng hợp Sales, Profit (theo kỳ & lũy kế)
    theo Tháng (48 bước) hoặc Quý (16 bước) × 49 bang Hoa Kỳ.
    """
    time_col = "Year_Month" if freq == "M" else "Year_Quarter"
    tmp = df.copy()
    tmp["State_Code"] = tmp["State"].map(US_STATE_TO_ABBREV)
    tmp = tmp.dropna(subset=["State_Code"])

    all_periods = sorted(tmp[time_col].dropna().unique().tolist())
    state_ref = (
        tmp[["State_Code", "State"]]
        .drop_duplicates(subset=["State_Code"], keep="first")
        .sort_values("State_Code")
    )
    all_codes = state_ref["State_Code"].tolist()

    agg = (
        tmp.groupby([time_col, "State_Code"], as_index=False)
        .agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"), Orders=("Order ID", "nunique"))
    )

    full_idx = pd.MultiIndex.from_product(
        [all_periods, all_codes], names=[time_col, "State_Code"]
    )
    map_df = (
        agg.set_index([time_col, "State_Code"])
        .reindex(full_idx, fill_value=0.0)
        .reset_index()
        .merge(state_ref, on="State_Code", how="left")
        .rename(columns={time_col: "Period"})
    )
    map_df = map_df.sort_values(["State_Code", "Period"]).reset_index(drop=True)
    map_df["Cumulative_Sales"] = map_df.groupby("State_Code")["Sales"].cumsum()
    map_df["Cumulative_Profit"] = map_df.groupby("State_Code")["Profit"].cumsum()
    map_df["Orders"] = map_df["Orders"].astype(int)
    map_df = map_df.sort_values(["Period", "State_Code"]).reset_index(drop=True)
    return map_df


@st.cache_data
def build_3d_product_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    Tổng hợp nhanh & cache 1.862 mã sản phẩm cho Mô hình 3D #1 (không chạy lambda mode lặp lại).
    Tìm Region phổ biến nhất của từng Product ID bằng phép đếm nhóm vector hóa.
    """
    dom_region = (
        df.groupby(["Product ID", "Region"])
        .size()
        .reset_index(name="_cnt")
        .sort_values(["Product ID", "_cnt", "Region"], ascending=[True, False, True])
        .drop_duplicates(subset=["Product ID"], keep="first")[["Product ID", "Region"]]
    )
    df3d = (
        df.groupby(["Product ID", "Product Name", "Category", "Sub-Category"], as_index=False)
        .agg(
            Sales=("Sales", "sum"),
            Profit=("Profit", "sum"),
            Discount=("Discount", "mean"),
            Quantity=("Quantity", "sum"),
        )
        .merge(dom_region, on="Product ID", how="left")
    )
    df3d["Region"] = df3d["Region"].fillna("West")
    df3d["Status"] = np.where(df3d["Profit"] < 0, "Bị lỗ", "Có lãi")
    df3d["Discount_Pct"] = df3d["Discount"] * 100.0
    return df3d


@st.cache_data
def build_3d_discount_surface_pivot(df: pd.DataFrame) -> pd.DataFrame:
    """
    Tạo ma trận 3D Surface Khu vực × Khung giảm giá × Lợi nhuận TB.
    Giữ nguyên np.nan ở các ô không phát sinh giao dịch (South/West tại 1–10% và 21–30%)
    để không tạo đỉnh/đáy $0 giả trên mặt phẳng 3D.
    """
    tmp = df.copy()
    tmp["Disc_Bin"] = pd.cut(
        tmp["Discount"],
        bins=[-0.01, 0.0, 0.1, 0.2, 0.3, 0.5, 1.0],
        labels=["0%", "1–10%", "11–20%", "21–30%", "31–50%", ">50%"],
    )
    piv = pd.pivot_table(
        tmp,
        values="Profit",
        index="Region",
        columns="Disc_Bin",
        aggfunc="mean",
        observed=False,
    )
    return piv


def run_monte_carlo(
    df: pd.DataFrame,
    n_sims: int = 1000,
    volatility: float = 1.0,
    target_profit: float = 100_000.0,
    growth_pct: float = 14.0,
    policy_boost_pct: float = 0.0,
    seed: int = 42,
) -> dict:
    """
    Mô phỏng rủi ro Monte Carlo 100% vector hóa cho 12 tháng năm 2018:
    - Trích xuất phân bố mùa vụ riêng của từng tháng (Tháng 1 -> Tháng 12) giai đoạn 2014–2017.
    - Quy đổi lên mức nền lợi nhuận thực tế năm 2017 ($93,439.27).
    - Kết hợp tốc độ tăng trưởng kỳ vọng 2018 (mặc định +14%) và chính sách áp trần giảm giá.
    - Sử dụng bộ sinh số ngẫu nhiên hiện đại np.random.default_rng(seed).
    """
    ym = (
        df.groupby(["Year", "Month"])["Profit"]
        .sum()
        .unstack("Month")
        .reindex(columns=list(range(1, 13)), fill_value=0.0)
        .fillna(0.0)
        .sort_index()
    )

    m_mean = ym.mean(axis=0).to_numpy(dtype=float)  # vector (12,) trung bình từng tháng
    if len(ym) > 1:
        m_std = ym.std(axis=0, ddof=1).to_numpy(dtype=float)
    else:
        m_std = np.abs(m_mean) * 0.25

    base_2017_annual = float(ym.loc[2017].sum()) if 2017 in ym.index else float(ym.iloc[-1].sum())
    hist_annual_avg = float(m_mean.sum())
    scale_to_2017 = (base_2017_annual / hist_annual_avg) if hist_annual_avg != 0 else 1.0

    # Trung bình & độ lệch chuẩn từng tháng quy về nền 2017
    base_2017_monthly_mean = m_mean * scale_to_2017
    base_2017_monthly_std = m_std * scale_to_2017

    combined_multiplier = (1.0 + growth_pct / 100.0) * (1.0 + policy_boost_pct / 100.0)
    adj_monthly_mean = base_2017_monthly_mean * combined_multiplier
    adj_monthly_std = base_2017_monthly_std * volatility

    rng = np.random.default_rng(seed)
    sim_monthly = rng.normal(loc=adj_monthly_mean, scale=adj_monthly_std, size=(n_sims, 12))
    sim_cum = np.cumsum(sim_monthly, axis=1)

    p5, p50, p95 = np.percentile(sim_cum, [5, 50, 95], axis=0)
    final_profits = sim_cum[:, -1]
    prob_hit_target = float(np.mean(final_profits >= target_profit) * 100.0)

    return {
        "base_2017_annual": base_2017_annual,
        "expected_2018_annual": float(adj_monthly_mean.sum()),
        "adj_monthly_mean": adj_monthly_mean,
        "adj_monthly_std": adj_monthly_std,
        "sim_cum": sim_cum,
        "p5": p5,
        "p50": p50,
        "p95": p95,
        "final_profits": final_profits,
        "prob_hit_target": prob_hit_target,
    }


# ==============================================================================
# CHẾ ĐỘ 1: PHÂN TÍCH TỔNG QUAN (EXECUTIVE OVERVIEW)
# ==============================================================================
def render_overview_mode(df: pd.DataFrame, source_note: str) -> None:
    st.sidebar.markdown("### 🎛️ Bộ lọc phân tích")
    st.sidebar.caption(f"Nguồn: `{source_note}`")

    years = sorted(df["Year"].unique().tolist())
    regions = sorted(df["Region"].unique().tolist())
    categories = sorted(df["Category"].unique().tolist())
    segments = sorted(df["Segment"].unique().tolist())

    # Khởi tạo session_state cho 4 bộ lọc để hỗ trợ nút Reset 1-click
    if "flt_years" not in st.session_state:
        st.session_state["flt_years"] = list(years)
    if "flt_regions" not in st.session_state:
        st.session_state["flt_regions"] = list(regions)
    if "flt_categories" not in st.session_state:
        st.session_state["flt_categories"] = list(categories)
    if "flt_segments" not in st.session_state:
        st.session_state["flt_segments"] = list(segments)

    def _reset_overview_filters() -> None:
        st.session_state["flt_years"] = list(years)
        st.session_state["flt_regions"] = list(regions)
        st.session_state["flt_categories"] = list(categories)
        st.session_state["flt_segments"] = list(segments)

    st.sidebar.button(
        "🔄 Đặt lại bộ lọc",
        on_click=_reset_overview_filters,
        use_container_width=True,
    )

    sel_years = st.sidebar.multiselect("Năm (Year)", years, key="flt_years")
    sel_regions = st.sidebar.multiselect("Khu vực (Region)", regions, key="flt_regions")
    sel_categories = st.sidebar.multiselect("Danh mục (Category)", categories, key="flt_categories")
    sel_segments = st.sidebar.multiselect("Phân khúc (Segment)", segments, key="flt_segments")

    df_filtered = df[
        df["Year"].isin(sel_years)
        & df["Region"].isin(sel_regions)
        & df["Category"].isin(sel_categories)
        & df["Segment"].isin(sel_segments)
    ].copy()

    st.sidebar.divider()
    st.sidebar.metric("Dòng dữ liệu đang chọn", f"{len(df_filtered):,} / {len(df):,}")

    if df_filtered.empty:
        st.warning("⚠️ Không có dữ liệu phù hợp với bộ lọc hiện tại. Hãy nhấn **🔄 Đặt lại bộ lọc** hoặc chọn thêm giá trị ở Sidebar.")
        return

    # KPI Row (5 cards)
    total_sales = float(df_filtered["Sales"].sum())
    total_profit = float(df_filtered["Profit"].sum())
    profit_margin = (total_profit / total_sales * 100) if total_sales > 0 else 0.0
    unique_orders = int(df_filtered["Order ID"].nunique())
    total_lines = len(df_filtered)
    loss_lines = int((df_filtered["Profit"] < 0).sum())
    loss_rate = (loss_lines / total_lines * 100) if total_lines > 0 else 0.0
    avg_order_val = total_sales / unique_orders if unique_orders > 0 else 0.0

    c1, c2, c3, c4, c5 = st.columns(5)
    with c1:
        st.markdown(
            render_kpi_card("Tổng Doanh Thu", f"${total_sales:,.0f}", f"{total_lines:,} dòng giao dịch", "Sales"),
            unsafe_allow_html=True,
        )
    with c2:
        variant = "profit-pos" if total_profit >= 0 else "loss-warn"
        st.markdown(
            render_kpi_card("Tổng Lợi Nhuận", f"${total_profit:,.0f}", "Lợi nhuận ròng sau CK", "Net Profit", variant),
            unsafe_allow_html=True,
        )
    with c3:
        m_var = "profit-pos" if profit_margin >= 10 else ("amber-accent" if profit_margin >= 0 else "loss-warn")
        st.markdown(
            render_kpi_card("Biên Lợi Nhuận", f"{profit_margin:.2f}%", "Profit / Sales", "Margin", m_var),
            unsafe_allow_html=True,
        )
    with c4:
        st.markdown(
            render_kpi_card("Số Đơn Hàng", f"{unique_orders:,}", f"TB ${avg_order_val:,.0f} / đơn", "Orders"),
            unsafe_allow_html=True,
        )
    with c5:
        st.markdown(
            render_kpi_card("Tỷ Lệ Dòng Bị Lỗ", f"{loss_rate:.2f}%", f"{loss_lines:,} / {total_lines:,} dòng", "Risk", "loss-warn"),
            unsafe_allow_html=True,
        )

    st.markdown("<div style='height:14px'></div>", unsafe_allow_html=True)

    # Chart 1: Monthly Sales & Profit Trend
    with st.container(border=True):
        monthly = (
            df_filtered.groupby("Year_Month", as_index=False)
            .agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"))
            .sort_values("Year_Month")
        )
        monthly["Month_Date"] = pd.to_datetime(monthly["Year_Month"] + "-01")

        fig_trend = go.Figure()
        fig_trend.add_trace(
            go.Scatter(
                x=monthly["Month_Date"],
                y=monthly["Sales"],
                name="Doanh thu (Sales)",
                mode="lines+markers",
                line=dict(color=PALETTE["primary"], width=2.8),
                marker=dict(size=5.5),
                fill="tozeroy",
                fillcolor="rgba(37, 99, 235, 0.08)",
                hovertemplate="Doanh thu: <b>%{y:$,.2f}</b><extra></extra>",
            )
        )
        fig_trend.add_trace(
            go.Scatter(
                x=monthly["Month_Date"],
                y=monthly["Profit"],
                name="Lợi nhuận (Profit)",
                mode="lines+markers",
                line=dict(color=PALETTE["emerald"], width=2.8),
                marker=dict(size=5.5),
                hovertemplate="Lợi nhuận: <b>%{y:$,.2f}</b><extra></extra>",
            )
        )
        apply_chart_theme(fig_trend, "📈 Xu hướng Doanh thu & Lợi nhuận theo Tháng", height=390)
        fig_trend.update_layout(hovermode="x unified")
        fig_trend.update_xaxes(title_text="", tickformat="%b %Y", dtick="M3")
        fig_trend.update_yaxes(title_text="USD", tickprefix="$")
        st.plotly_chart(fig_trend, use_container_width=True, config=PLOTLY_CONFIG)

    # Row 2: Region Grouped Bar & Region x Category Heatmap
    col_left, col_right = st.columns(2, gap="medium")

    with col_left:
        with st.container(border=True):
            reg_df = (
                df_filtered.groupby("Region", as_index=False)
                .agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"))
                .sort_values("Sales", ascending=False)
            )
            fig_reg = go.Figure(
                data=[
                    go.Bar(
                        name="Doanh thu",
                        x=reg_df["Region"],
                        y=reg_df["Sales"],
                        marker_color=PALETTE["primary"],
                        marker_line_width=0,
                        text=reg_df["Sales"],
                        texttemplate="%{text:$,.0f}",
                        textposition="outside",
                        cliponaxis=False,
                        hovertemplate="<b>%{x}</b><br>Doanh thu: <b>%{y:$,.2f}</b><extra></extra>",
                    ),
                    go.Bar(
                        name="Lợi nhuận",
                        x=reg_df["Region"],
                        y=reg_df["Profit"],
                        marker_color=PALETTE["emerald"],
                        marker_line_width=0,
                        text=reg_df["Profit"],
                        texttemplate="%{text:$,.0f}",
                        textposition="outside",
                        cliponaxis=False,
                        hovertemplate="<b>%{x}</b><br>Lợi nhuận: <b>%{y:$,.2f}</b><extra></extra>",
                    ),
                ]
            )
            apply_chart_theme(fig_reg, "🌍 Doanh thu & Lợi nhuận theo Khu vực", height=400)
            fig_reg.update_layout(barmode="group", bargap=0.25, bargroupgap=0.08)
            fig_reg.update_xaxes(title_text="")
            min_reg_y = min(0.0, float(reg_df["Profit"].min()) * 1.25)
            fig_reg.update_yaxes(
                title_text="USD",
                tickprefix="$",
                range=[min_reg_y, max(float(reg_df["Sales"].max()) * 1.18, 100.0)],
            )
            st.plotly_chart(fig_reg, use_container_width=True, config=PLOTLY_CONFIG)

    with col_right:
        with st.container(border=True):
            pivot_hm = pd.pivot_table(
                df_filtered,
                values="Profit",
                index="Region",
                columns="Category",
                aggfunc="sum",
                fill_value=0.0,
            )
            fig_hm = px.imshow(
                pivot_hm,
                text_auto=",.0f",
                color_continuous_scale="RdYlGn",
                color_continuous_midpoint=0,
                aspect="auto",
            )
            apply_chart_theme(
                fig_hm,
                "🔥 Heatmap Lợi nhuận: Khu vực × Danh mục (USD)",
                height=400,
                legend_top=False,
                margin=dict(l=65, r=20, t=62, b=45),
            )
            fig_hm.update_traces(
                textfont=dict(size=12),
                hovertemplate="Khu vực: <b>%{y}</b><br>Danh mục: <b>%{x}</b><br>Lợi nhuận: <b>%{z:$,.2f}</b><extra></extra>",
            )
            fig_hm.update_coloraxes(colorbar=dict(title="USD", thickness=14, len=0.85))
            fig_hm.update_xaxes(title_text="", showgrid=False)
            fig_hm.update_yaxes(title_text="", showgrid=False)
            st.plotly_chart(fig_hm, use_container_width=True, config=PLOTLY_CONFIG)

    # Row 3: Tabs for Top 10 Products (gom theo Product Name đồng bộ 100% với Notebook)
    prod_agg = build_product_ranking_data(df_filtered)

    with st.container(border=True):
        st.markdown('<p class="section-title">🏆 Phân tích Hiệu quả Sản phẩm (Top 10 – Đồng bộ chuẩn Notebook)</p>', unsafe_allow_html=True)
        st.markdown('<p class="section-desc">Tổng hợp theo tên sản phẩm (Product Name): bán chạy nhất, sinh lời tốt nhất và gây lỗ ròng nặng nhất.</p>', unsafe_allow_html=True)

        tab1, tab2, tab3 = st.tabs(["💰 Top 10 Doanh thu", "📈 Top 10 Lợi nhuận", "🚨 Top 10 Lỗ nặng nhất"])

        with tab1:
            top_sales = prod_agg.nlargest(10, "Sales").sort_values("Sales", ascending=True)
            fig_ts = px.bar(
                top_sales,
                x="Sales",
                y="Short_Name",
                orientation="h",
                color="Category",
                color_discrete_map=CATEGORY_COLORS,
                hover_data={
                    "Product Name": True,
                    "Sub-Category": True,
                    "Sales": ":$,.2f",
                    "Profit": ":$,.2f",
                    "Quantity": ":,.0f",
                    "Short_Name": False,
                },
                text="Sales",
            )
            fig_ts.update_traces(texttemplate="%{text:$,.0f}", textposition="outside", cliponaxis=False)
            apply_chart_theme(fig_ts, "Top 10 Sản phẩm Doanh thu cao nhất", height=430, margin=dict(l=20, r=75, t=62, b=45))
            fig_ts.update_xaxes(title_text="Doanh thu (USD)", tickprefix="$", range=[0, max(float(top_sales["Sales"].max()) * 1.18, 10.0)])
            fig_ts.update_yaxes(title_text="")
            st.plotly_chart(fig_ts, use_container_width=True, config=PLOTLY_CONFIG)

        with tab2:
            pos_prods = prod_agg[prod_agg["Profit"] > 0]
            if pos_prods.empty:
                st.warning("⚠️ Không có sản phẩm nào có lợi nhuận dương trong bộ lọc hiện tại.")
            else:
                top_profit = pos_prods.nlargest(10, "Profit").sort_values("Profit", ascending=True)
                fig_tp = px.bar(
                    top_profit,
                    x="Profit",
                    y="Short_Name",
                    orientation="h",
                    color="Category",
                    color_discrete_map=CATEGORY_COLORS,
                    hover_data={
                        "Product Name": True,
                        "Sub-Category": True,
                        "Sales": ":$,.2f",
                        "Profit": ":$,.2f",
                        "Quantity": ":,.0f",
                        "Short_Name": False,
                    },
                    text="Profit",
                )
                fig_tp.update_traces(texttemplate="%{text:$,.0f}", textposition="outside", cliponaxis=False)
                apply_chart_theme(fig_tp, "Top 10 Sản phẩm Lợi nhuận cao nhất", height=430, margin=dict(l=20, r=75, t=62, b=45))
                fig_tp.update_xaxes(title_text="Lợi nhuận (USD)", tickprefix="$", range=[0, max(float(top_profit["Profit"].max()) * 1.18, 10.0)])
                fig_tp.update_yaxes(title_text="")
                st.plotly_chart(fig_tp, use_container_width=True, config=PLOTLY_CONFIG)

        with tab3:
            loss_prods = prod_agg[prod_agg["Profit"] < 0]
            if loss_prods.empty:
                st.success("✅ Không có sản phẩm nào bị lỗ trong phạm vi bộ lọc hiện tại!")
            else:
                top_loss = loss_prods.nsmallest(10, "Profit").sort_values("Profit", ascending=False)
                fig_tl = px.bar(
                    top_loss,
                    x="Profit",
                    y="Short_Name",
                    orientation="h",
                    color="Category",
                    color_discrete_map=CATEGORY_COLORS,
                    hover_data={
                        "Product Name": True,
                        "Sub-Category": True,
                        "Sales": ":$,.2f",
                        "Profit": ":$,.2f",
                        "Quantity": ":,.0f",
                        "Short_Name": False,
                    },
                    text="Profit",
                )
                fig_tl.update_traces(texttemplate="%{text:$,.0f}", textposition="outside", cliponaxis=False)
                apply_chart_theme(fig_tl, "Top 10 Sản phẩm gây lỗ nặng nhất", height=430, margin=dict(l=20, r=45, t=62, b=45))
                min_loss = float(top_loss["Profit"].min())
                fig_tl.update_xaxes(title_text="Lỗ ròng (USD)", tickprefix="$", range=[min(min_loss * 1.24, -10.0), 0.0])
                fig_tl.update_yaxes(title_text="")
                st.plotly_chart(fig_tl, use_container_width=True, config=PLOTLY_CONFIG)

    # Row 4: 2 cột st.columns([1.25, 1]) - Scatter Discount vs Profit & Bar 4 Khung Giảm Giá
    with st.container(border=True):
        disc_arr = df_filtered["Discount"].to_numpy(dtype=float)
        prof_arr = df_filtered["Profit"].to_numpy(dtype=float)
        if len(disc_arr) >= 2 and np.std(disc_arr) > 0 and np.std(prof_arr) > 0:
            pearson_r = float(np.corrcoef(disc_arr, prof_arr)[0, 1])
            corr_badge = f"Pearson r = {pearson_r:.4f} (tương quan nghịch giữa Giảm giá & Lợi nhuận)"
        else:
            corr_badge = "Không đủ biến thiên dữ liệu để tính hệ số tương quan Pearson."

        st.markdown('<p class="section-title">🏷️ Tác động của Mức giảm giá (Discount) đến Lợi nhuận (Profit)</p>', unsafe_allow_html=True)
        st.info(f"📐 **Phân tích NumPy (`np.corrcoef`)**: {corr_badge}")

        col_sc, col_tier = st.columns([1.25, 1.0], gap="medium")

        with col_sc:
            plot_sc = df_filtered.copy()
            plot_sc["Discount_Pct"] = plot_sc["Discount"] * 100.0
            fig_scatter = px.scatter(
                plot_sc,
                x="Discount_Pct",
                y="Profit",
                color="Category",
                hover_data={
                    "Order ID": True,
                    "Sub-Category": True,
                    "Region": True,
                    "Sales": ":$,.2f",
                    "Profit": ":$,.2f",
                    "Discount_Pct": ":.0f",
                },
                opacity=0.62,
                color_discrete_map=CATEGORY_COLORS,
            )
            fig_scatter.update_traces(marker=dict(size=7, line=dict(width=0.4, color="#FFFFFF")))
            fig_scatter.add_hline(y=0, line_dash="dash", line_color="#0F172A", line_width=1.6)
            fig_scatter.add_vline(
                x=20,
                line_dash="dot",
                line_color="#EF4444",
                line_width=1.8,
                annotation_text="Ngưỡng 20%",
                annotation_position="top right",
                annotation_font_color="#EF4444",
            )
            apply_chart_theme(fig_scatter, "Phân tán Mức giảm giá (%) vs. Lợi nhuận", height=430)
            fig_scatter.update_xaxes(title_text="Mức giảm giá (%)", ticksuffix="%", range=[-3, 85])
            fig_scatter.update_yaxes(title_text="Lợi nhuận (USD)", tickprefix="$")
            st.plotly_chart(fig_scatter, use_container_width=True, config=PLOTLY_CONFIG)

        with col_tier:
            tier_df = build_discount_tier_summary(df_filtered)
            bar_colors = []
            for idx_t, row_t in tier_df.iterrows():
                val_p = float(row_t["Sum_Profit"])
                if val_p >= 0:
                    bar_colors.append("#10B981" if idx_t == 0 else "#2563EB")
                else:
                    bar_colors.append("#F59E0B" if idx_t == 2 else "#EF4444")

            bar_labels = [
                f"{'-' if r['Sum_Profit'] < 0 else ''}${abs(r['Sum_Profit']):,.0f}<br>({r['Loss_Pct']:.1f}% lỗ)"
                for _, r in tier_df.iterrows()
            ]
            fig_tier = go.Figure(
                data=[
                    go.Bar(
                        x=tier_df["Disc_Tier"],
                        y=tier_df["Sum_Profit"],
                        marker_color=bar_colors,
                        text=bar_labels,
                        textposition="outside",
                        cliponaxis=False,
                        customdata=np.stack([tier_df["Lines"], tier_df["Loss_Pct"]], axis=-1),
                        hovertemplate=(
                            "<b>%{x}</b><br>"
                            "Tổng lợi nhuận: <b>%{y:$,.2f}</b><br>"
                            "Số dòng đơn: <b>%{customdata[0]:,.0f}</b><br>"
                            "Tỷ lệ dòng lỗ: <b>%{customdata[1]:.1f}%</b><extra></extra>"
                        ),
                    )
                ]
            )
            fig_tier.add_hline(y=0, line_color="#0F172A", line_width=1.4)
            apply_chart_theme(
                fig_tier,
                "Tổng Lợi nhuận & Tỷ lệ lỗ theo Khung giảm giá",
                height=430,
                legend_top=False,
                margin=dict(l=55, r=20, t=62, b=58),
            )
            max_tp = max(float(tier_df["Sum_Profit"].max()), 100.0)
            min_tp = min(float(tier_df["Sum_Profit"].min()), 0.0)
            pad_top = max(max_tp * 0.25, abs(min_tp) * 0.15, 50.0)
            pad_bot = max(abs(min_tp) * 0.34, max_tp * 0.08) if min_tp < 0 else 0.0
            fig_tier.update_xaxes(title_text="")
            fig_tier.update_yaxes(
                title_text="Tổng Lợi nhuận (USD)",
                tickprefix="$",
                range=[min_tp - pad_bot, max_tp + pad_top],
            )
            st.plotly_chart(fig_tier, use_container_width=True, config=PLOTLY_CONFIG)

    # Row 5: Auto Executive Insights (ngay trên bảng dữ liệu chi tiết)
    auto_bullets = generate_auto_insights(df_filtered, prod_agg)
    bullets_html = "".join(f"<li>{b}</li>" for b in auto_bullets)
    st.markdown(
        f"""
        <div class="insight-box">
            <p class="section-title" style="margin-bottom:0.15rem">💡 Nhận xét tự động theo bộ lọc (Auto Executive Insights)</p>
            <ul>{bullets_html}</ul>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Detailed Data Table & Export
    with st.expander("📋 Xem bảng dữ liệu chi tiết & Tải xuống CSV"):
        display_cols = [
            "Order ID", "Order Date", "Region", "Segment", "Category",
            "Sub-Category", "Product Name", "Sales", "Quantity", "Discount", "Profit", "Status",
        ]
        avail_cols = [c for c in display_cols if c in df_filtered.columns]
        st.dataframe(df_filtered[avail_cols].head(500), use_container_width=True, hide_index=True)
        st.caption("Hiển thị tối đa 500 dòng đầu tiên trên giao diện. Nhấn nút bên dưới để tải toàn bộ dữ liệu đã lọc.")
        csv_bytes = df_filtered.to_csv(index=False, encoding="utf-8-sig").encode("utf-8-sig")
        st.download_button(
            label="⬇️ Tải dữ liệu đã lọc (.csv)",
            data=csv_bytes,
            file_name="superstore_filtered.csv",
            mime="text/csv",
        )


# ==============================================================================
# CHẾ ĐỘ 2: TRUNG TÂM MÔ PHỎNG ĐỘNG (DYNAMIC MODELS - RENDER ĐƠN LẺ CHỐNG LAG)
# ==============================================================================
SPEED_OPTIONS = {
    "🐢 Rất chậm (1.5s/bước)": (1500, 900),
    "🚶 Chậm mượt (1.0s/bước)": (1000, 650),
    "⚡ Vừa phải (0.65s/bước)": (650, 400),
    "🚀 Nhanh (0.35s/bước)": (350, 200),
}


def render_tab_animated_charts(df: pd.DataFrame) -> None:
    with st.container(border=True):
        c_opt1, c_opt2, c_opt3 = st.columns([1.4, 1.4, 1.2])
        with c_opt1:
            granularity = st.radio(
                "Độ mịn trục thời gian",
                ["Theo Tháng (48 bước – Mượt)", "Theo Quý (16 bước)"],
                horizontal=True,
                key="anim_gran",
            )
        with c_opt2:
            speed_label = st.select_slider(
                "Tốc độ phát hoạt ảnh",
                options=list(SPEED_OPTIONS.keys()),
                value="🚶 Chậm mượt (1.0s/bước)",
                key="anim_speed",
            )
        with c_opt3:
            bubble_mode = st.radio(
                "Chế độ Bong bóng",
                ["Lũy kế (Mượt)", "Theo từng kỳ"],
                horizontal=True,
                key="bubble_mode",
            )

    freq = "M" if "Tháng" in granularity else "Q"
    frame_ms, trans_ms = SPEED_OPTIONS[speed_label]
    period_prefix = "Tháng: " if freq == "M" else "Quý: "

    anim_df = build_racing_and_bubble_data(df, freq=freq)
    max_cum_sales = float(anim_df["Cumulative_Sales"].max()) if not anim_df.empty else 1.0

    # Tính danh sách ordered_subcats tăng dần theo Cumulative_Sales cho TỪNG kỳ để các thanh vượt mặt nhau chính xác
    order_by_period: dict[str, list[str]] = {}
    for period_val, grp in anim_df.groupby("Period", sort=False):
        ordered_subcats = (
            grp.sort_values(["Cumulative_Sales", "Sub-Category"], ascending=[True, True])["Sub-Category"]
            .tolist()
        )
        order_by_period[str(period_val)] = ordered_subcats

    first_period = str(anim_df["Period"].iloc[0])
    initial_order = order_by_period[first_period]

    # 1. Animated Racing Bar Chart
    with st.container(border=True):
        st.markdown('<p class="section-title">🏎️ Đua Top Doanh thu Lũy kế theo Tiểu mục (Sub-Category)</p>', unsafe_allow_html=True)
        st.markdown(
            f'<p class="section-desc">Đang chia theo <b>{"48 Tháng (2014-01 → 2017-12)" if freq == "M" else "16 Quý (2014Q1 → 2017Q4)"}</b> ở tốc độ <b>{speed_label}</b>. Bấm ▶️ Play để xem 17 nhóm sản phẩm tráo đổi thứ hạng và vượt mặt nhau theo thời gian thực.</p>',
            unsafe_allow_html=True,
        )

        fig_race = px.bar(
            anim_df,
            x="Cumulative_Sales",
            y="Sub-Category",
            color="Category",
            orientation="h",
            animation_frame="Period",
            animation_group="Sub-Category",
            range_x=[0, max_cum_sales * 1.18],
            color_discrete_map=CATEGORY_COLORS,
            hover_data={
                "Sales": ":$,.2f",
                "Profit": ":$,.2f",
                "Cumulative_Sales": ":$,.2f",
            },
            text="Cumulative_Sales",
        )
        fig_race.update_traces(
            texttemplate="%{x:$,.0f}",
            textposition="outside",
            cliponaxis=False,
            textfont=dict(size=10.5, color="#0F172A"),
        )
        apply_chart_theme(
            fig_race,
            "",
            height=640,
            margin=dict(l=125, r=85, t=42, b=105),
            uirevision=f"race_{freq}",
        )
        fig_race.update_layout(
            bargap=0.22,
            yaxis=dict(
                categoryorder="array",
                categoryarray=initial_order,
                title="",
                fixedrange=True,
            ),
            xaxis=dict(title="Doanh thu lũy kế (USD)", tickprefix="$", fixedrange=True),
        )
        for frame in fig_race.frames:
            p_key = str(frame.name)
            if p_key in order_by_period:
                frame.layout.update(
                    yaxis=dict(
                        categoryorder="array",
                        categoryarray=order_by_period[p_key],
                    )
                )
        if fig_race.layout.updatemenus:
            fig_race.layout.updatemenus[0].y = -0.14
            fig_race.layout.updatemenus[0].buttons[0].args[1]["frame"]["duration"] = frame_ms
            fig_race.layout.updatemenus[0].buttons[0].args[1]["transition"]["duration"] = trans_ms
        if fig_race.layout.sliders:
            fig_race.layout.sliders[0].y = -0.06
            fig_race.layout.sliders[0].currentvalue = dict(prefix=period_prefix, font=dict(size=13, color="#0F172A"))
        st.plotly_chart(fig_race, use_container_width=True, config=PLOTLY_CONFIG)

    # 2. Animated Bubble Chart (Hans Rosling style)
    with st.container(border=True):
        use_cum = bubble_mode == "Lũy kế (Mượt)"
        x_col = "Cumulative_Sales" if use_cum else "Sales"
        y_col = "Cumulative_Profit" if use_cum else "Profit"
        s_col = "Cumulative_Qty" if use_cum else "Quantity"

        st.markdown('<p class="section-title">🫧 Bong bóng Chuyển động (Hans Rosling): Doanh thu vs. Lợi nhuận</p>', unsafe_allow_html=True)
        st.markdown(
            '<p class="section-desc">Chế độ <b>Lũy kế</b> giúp bong bóng trượt liên tục không bị nhảy giật: thấy rõ nhóm <b>Tables</b> trôi dần xuống dưới đường đỏ $0 trong khi <b>Phones / Copiers</b> bay lên cao.</p>',
            unsafe_allow_html=True,
        )

        max_x = float(anim_df[x_col].max())
        min_y = float(anim_df[y_col].min())
        max_y = float(anim_df[y_col].max())
        pad_y = max(abs(min_y), abs(max_y)) * 0.16

        fig_bubble = px.scatter(
            anim_df,
            x=x_col,
            y=y_col,
            size=s_col,
            color="Category",
            hover_name="Sub-Category",
            animation_frame="Period",
            animation_group="Sub-Category",
            size_max=48,
            range_x=[-max_x * 0.05, max_x * 1.12],
            range_y=[min_y - pad_y, max_y + pad_y],
            color_discrete_map=CATEGORY_COLORS,
            hover_data={x_col: ":$,.2f", y_col: ":$,.2f", s_col: ":,.0f"},
        )
        fig_bubble.update_traces(
            marker=dict(line=dict(width=1.4, color="#FFFFFF"), opacity=0.88)
        )
        fig_bubble.add_hline(y=0, line_dash="dash", line_color=PALETTE["rose"], line_width=2)
        apply_chart_theme(
            fig_bubble,
            "",
            height=560,
            margin=dict(l=70, r=35, t=42, b=115),
            uirevision=f"bubble_{freq}_{use_cum}",
        )
        fig_bubble.update_xaxes(title_text="Doanh thu lũy kế (USD)" if use_cum else "Doanh thu trong kỳ (USD)", tickprefix="$")
        fig_bubble.update_yaxes(title_text="Lợi nhuận lũy kế (USD)" if use_cum else "Lợi nhuận trong kỳ (USD)", tickprefix="$")
        if fig_bubble.layout.updatemenus:
            fig_bubble.layout.updatemenus[0].y = -0.18
            fig_bubble.layout.updatemenus[0].buttons[0].args[1]["frame"]["duration"] = frame_ms
            fig_bubble.layout.updatemenus[0].buttons[0].args[1]["transition"]["duration"] = trans_ms
        if fig_bubble.layout.sliders:
            fig_bubble.layout.sliders[0].y = -0.09
            fig_bubble.layout.sliders[0].currentvalue = dict(prefix=period_prefix, font=dict(size=13, color="#0F172A"))
        st.plotly_chart(fig_bubble, use_container_width=True, config=PLOTLY_CONFIG)


def _make_initial_live_state(df_2017: pd.DataFrame, batch_size: int) -> tuple[int, list[dict]]:
    """Tạo trạng thái khởi đầu gồm 4 nhịp đầu tiên của năm 2017."""
    total_rows = len(df_2017)
    init_ticks: list[dict] = []
    end_idx = 0
    for tick in range(1, 5):
        end_idx = min(tick * batch_size, total_rows)
        s_df = df_2017.iloc[:end_idx]
        init_ticks.append(
            {
                "Tick_Num": tick,
                "Tick_Date": s_df["Order Date"].iloc[-1].strftime("%Y-%m-%d"),
                "Cum_Sales": float(s_df["Sales"].sum()),
                "Cum_Profit": float(s_df["Profit"].sum()),
            }
        )
        if end_idx >= total_rows:
            break
    return end_idx, init_ticks


def _render_live_snapshot(
    slice_df: pd.DataFrame,
    history_ticks: list[dict],
    kpi_ph,
    chart_ph,
    alert_ph,
    total_2017_rows: int,
) -> None:
    """Cập nhật toàn bộ giao diện Live Streaming trên 3 vùng st.empty() mượt, không giật trục."""
    cum_sales = float(slice_df["Sales"].sum())
    cum_profit = float(slice_df["Profit"].sum())
    orders_done = int(slice_df["Order ID"].nunique())
    loss_df = slice_df[slice_df["Profit"] < 0]
    loss_count = len(loss_df)
    last_date_str = slice_df["Order Date"].max().strftime("%Y-%m-%d")
    loss_pct = (loss_count / len(slice_df) * 100.0) if len(slice_df) > 0 else 0.0

    with kpi_ph.container():
        k1, k2, k3, k4 = st.columns(4)
        with k1:
            st.markdown(
                render_kpi_card("Doanh Thu Lũy Kế (2017)", f"${cum_sales:,.0f}", f"Ngày hiện tại: {last_date_str}", "Live"),
                unsafe_allow_html=True,
            )
        with k2:
            v = "profit-pos" if cum_profit >= 0 else "loss-warn"
            st.markdown(
                render_kpi_card("Lợi Nhuận Lũy Kế", f"${cum_profit:,.0f}", f"{len(slice_df):,} / {total_2017_rows:,} dòng", "Net", v),
                unsafe_allow_html=True,
            )
        with k3:
            st.markdown(
                render_kpi_card("Số Đơn Đã Xử Lý", f"{orders_done:,}", "Unique Order ID", "Orders"),
                unsafe_allow_html=True,
            )
        with k4:
            st.markdown(
                render_kpi_card("Dòng Đơn Lỗ Phát Hiện", f"{loss_count:,}", f"Chiếm {loss_pct:.1f}% dòng đã quét", "Alert", "loss-warn"),
                unsafe_allow_html=True,
            )

    hist_df = pd.DataFrame(history_ticks)
    fig_live = go.Figure()
    fig_live.add_trace(
        go.Scatter(
            x=hist_df["Tick_Num"],
            y=hist_df["Cum_Sales"],
            customdata=hist_df["Tick_Date"],
            name="Doanh thu lũy kế",
            mode="lines+markers",
            line=dict(color=PALETTE["primary"], width=2.8),
            marker=dict(size=5),
            fill="tozeroy",
            fillcolor="rgba(37, 99, 235, 0.08)",
            hovertemplate="Nhịp %{x} (%{customdata})<br>Doanh thu lũy kế: <b>%{y:$,.2f}</b><extra></extra>",
        )
    )
    fig_live.add_trace(
        go.Scatter(
            x=hist_df["Tick_Num"],
            y=hist_df["Cum_Profit"],
            customdata=hist_df["Tick_Date"],
            name="Lợi nhuận lũy kế",
            mode="lines+markers",
            line=dict(color=PALETTE["emerald"], width=2.8),
            marker=dict(size=5),
            hovertemplate="Nhịp %{x} (%{customdata})<br>Lợi nhuận lũy kế: <b>%{y:$,.2f}</b><extra></extra>",
        )
    )
    apply_chart_theme(fig_live, "📡 Luồng Doanh thu & Lợi nhuận Lũy kế Thời gian thực (Trọn năm 2017)", height=350, uirevision="live_stream")
    fig_live.update_layout(hovermode="x unified")
    fig_live.update_xaxes(title_text="Nhịp cập nhật (Tick)", nticks=10)
    fig_live.update_yaxes(title_text="USD", tickprefix="$")
    chart_ph.plotly_chart(fig_live, use_container_width=True, config=PLOTLY_CONFIG)

    with alert_ph.container():
        st.markdown('<p class="section-title">🚨 Bảng Cảnh báo Đỏ (Live Loss Alert – 5 dòng lỗ gần nhất)</p>', unsafe_allow_html=True)
        if loss_df.empty:
            st.success("✅ Chưa phát hiện dòng đơn hàng nào bị lỗ trong luồng hiện tại.")
        else:
            recent_loss = loss_df.tail(5).iloc[::-1].copy()
            high_disc_count = int((recent_loss["Discount"] > 0.20).sum())
            if high_disc_count > 0:
                st.markdown(
                    f'<div class="alert-box">⚠️ CẢNH BÁO NÓNG: Có {high_disc_count}/5 dòng lỗ gần nhất áp dụng chiết khấu vượt ngưỡng 20%!</div>',
                    unsafe_allow_html=True,
                )
            display_alert = pd.DataFrame(
                {
                    "Order ID": recent_loss["Order ID"],
                    "Order Date": recent_loss["Order Date"].dt.strftime("%Y-%m-%d"),
                    "Product Name": recent_loss["Product Name"],
                    "Discount": (recent_loss["Discount"] * 100).map(lambda x: f"{x:.0f}%"),
                    "Profit": recent_loss["Profit"].map(lambda x: f"-${abs(x):,.2f}" if x < 0 else f"${x:,.2f}"),
                    "Mức Cảnh Báo": np.where(
                        recent_loss["Discount"] > 0.20,
                        "🔴 Vượt trần giảm giá (>20%)",
                        "🟠 Lỗ biên mỏng (≤20%)",
                    ),
                }
            )
            st.dataframe(display_alert, use_container_width=True, hide_index=True)


def render_tab_live_streaming(df: pd.DataFrame) -> None:
    df_2017 = df[df["Year"] == 2017].sort_values(["Order Date", "Row ID"]).reset_index(drop=True)
    if df_2017.empty:
        st.warning("Không có dữ liệu năm 2017 để giả lập.")
        return

    total_rows = len(df_2017)

    with st.container(border=True):
        st.markdown('<p class="section-title">🔴 Trung tâm Điều hành Thời gian thực (Live Streaming – Trọn 100% Năm 2017)</p>', unsafe_allow_html=True)
        ctrl1, ctrl2, b1, b2, b3 = st.columns([2.0, 2.0, 1.3, 1.15, 1.05])
        with ctrl1:
            speed = st.slider("⏱️ Tốc độ phát (giây/nhịp)", min_value=0.15, max_value=1.5, value=0.45, step=0.05)
        with ctrl2:
            batch_size = st.slider("📦 Số dòng đơn mỗi nhịp", min_value=10, max_value=100, value=55, step=5)
        with b1:
            st.markdown("<div style='height:26px'></div>", unsafe_allow_html=True)
            play_btn = st.button("▶️ Phát / Tiếp tục", type="primary", use_container_width=True)
        with b2:
            st.markdown("<div style='height:26px'></div>", unsafe_allow_html=True)
            pause_btn = st.button("⏸️ Tạm dừng", use_container_width=True)
        with b3:
            st.markdown("<div style='height:26px'></div>", unsafe_allow_html=True)
            reset_btn = st.button("🔄 Đặt lại", use_container_width=True)

    # Khởi tạo trạng thái lưu tiến độ trong session_state
    if "live_running" not in st.session_state or "live_end_idx" not in st.session_state or "live_history" not in st.session_state:
        init_idx, init_hist = _make_initial_live_state(df_2017, batch_size)
        st.session_state["live_running"] = False
        st.session_state["live_end_idx"] = init_idx
        st.session_state["live_history"] = init_hist

    if reset_btn:
        init_idx, init_hist = _make_initial_live_state(df_2017, batch_size)
        st.session_state["live_running"] = False
        st.session_state["live_end_idx"] = init_idx
        st.session_state["live_history"] = init_hist
    elif pause_btn:
        st.session_state["live_running"] = False
    elif play_btn:
        if int(st.session_state["live_end_idx"]) >= total_rows:
            st.session_state["live_end_idx"] = 0
            st.session_state["live_history"] = []
        st.session_state["live_running"] = True

    progress_ph = st.empty()
    kpi_ph = st.empty()
    st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)
    with st.container(border=True):
        chart_ph = st.empty()
    with st.container(border=True):
        alert_ph = st.empty()

    if st.session_state["live_running"]:
        curr_idx = int(st.session_state["live_end_idx"])
        history_ticks = list(st.session_state["live_history"])
        tick_num = len(history_ticks)
        total_est_ticks = tick_num + int(np.ceil(max(total_rows - curr_idx, 0) / batch_size))

        while curr_idx < total_rows:
            curr_idx = min(curr_idx + batch_size, total_rows)
            tick_num += 1
            slice_df = df_2017.iloc[:curr_idx]
            history_ticks.append(
                {
                    "Tick_Num": tick_num,
                    "Tick_Date": slice_df["Order Date"].iloc[-1].strftime("%Y-%m-%d"),
                    "Cum_Sales": float(slice_df["Sales"].sum()),
                    "Cum_Profit": float(slice_df["Profit"].sum()),
                }
            )
            # Lưu tức thì tiến độ vào session_state để khi bấm Tạm dừng giữ nguyên đúng vị trí này
            st.session_state["live_end_idx"] = curr_idx
            st.session_state["live_history"] = list(history_ticks)

            progress_ph.progress(
                curr_idx / total_rows,
                text=(
                    f"🔴 ĐANG PHÁT LIVE — Nhịp {tick_num}/{total_est_ticks} "
                    f"({curr_idx:,}/{total_rows:,} dòng • {curr_idx / total_rows * 100:.1f}% năm 2017)"
                ),
            )
            _render_live_snapshot(slice_df, history_ticks, kpi_ph, chart_ph, alert_ph, total_rows)
            if curr_idx >= total_rows:
                break
            time.sleep(speed)

        st.session_state["live_running"] = False
        progress_ph.success(
            f"✅ Hoàn tất 100% phiên phát trực tiếp năm 2017 ({total_rows:,}/{total_rows:,} dòng đơn từ tháng 01 đến hết tháng 12)!"
        )
    else:
        saved_idx = min(max(int(st.session_state["live_end_idx"]), 1), total_rows)
        saved_hist = list(st.session_state["live_history"])
        if not saved_hist:
            saved_idx, saved_hist = _make_initial_live_state(df_2017, batch_size)
            st.session_state["live_end_idx"] = saved_idx
            st.session_state["live_history"] = saved_hist

        slice_df = df_2017.iloc[:saved_idx]
        cur_date = slice_df["Order Date"].iloc[-1].strftime("%Y-%m-%d")
        if saved_idx >= total_rows:
            progress_ph.success(
                f"✅ Đã phát trọn vẹn 100% dữ liệu năm 2017 ({total_rows:,}/{total_rows:,} dòng • đến ngày {cur_date}). "
                "Nhấn **▶️ Phát / Tiếp tục** để chạy lại từ đầu hoặc **🔄 Đặt lại**."
            )
        else:
            progress_ph.info(
                f"⏸️ Đang dừng tại **{saved_idx:,}/{total_rows:,} dòng ({saved_idx / total_rows * 100:.1f}%)** — "
                f"Ngày giao dịch hiện tại: **{cur_date}**. Nhấn **▶️ Phát / Tiếp tục** để chạy tiếp hoặc **🔄 Đặt lại**."
            )
        _render_live_snapshot(slice_df, saved_hist, kpi_ph, chart_ph, alert_ph, total_rows)


def render_tab_us_map(df: pd.DataFrame) -> None:
    with st.container(border=True):
        m1, m2, m3 = st.columns([1.3, 1.3, 1.4])
        with m1:
            map_gran = st.radio(
                "Độ mịn thời gian bản đồ",
                ["Theo Tháng (48 bước)", "Theo Quý (16 bước)"],
                horizontal=True,
                key="map_gran",
            )
        with m2:
            map_metric = st.radio(
                "Chế độ tô màu",
                ["Lũy kế (Đổi màu êm)", "Theo từng kỳ"],
                horizontal=True,
                key="map_metric",
            )
        with m3:
            map_speed = st.select_slider(
                "Tốc độ phát bản đồ",
                options=list(SPEED_OPTIONS.keys()),
                value="🚶 Chậm mượt (1.0s/bước)",
                key="map_speed",
            )

    freq = "M" if "Tháng" in map_gran else "Q"
    frame_ms, _ = SPEED_OPTIONS[map_speed]
    use_cum = "Lũy kế" in map_metric
    color_col = "Cumulative_Profit" if use_cum else "Profit"
    sales_col = "Cumulative_Sales" if use_cum else "Sales"

    map_df = build_us_map_data(df, freq=freq)
    p_cap = max(float(np.percentile(np.abs(map_df[color_col].to_numpy(dtype=float)), 97)), 1000.0)

    with st.container(border=True):
        st.markdown('<p class="section-title">🗺️ Bản đồ Lợi nhuận Hoa Kỳ Đổi màu Động (49 Bang)</p>', unsafe_allow_html=True)
        st.markdown(
            '<p class="section-desc">Chế độ <b>Lũy kế theo 48 Tháng</b> cho thấy California/New York chuyển xanh đậm dần theo thời gian trong khi Texas/Ohio/Pennsylvania chuyển đỏ đậm cảnh báo lỗ.</p>',
            unsafe_allow_html=True,
        )

        fig_map = px.choropleth(
            map_df,
            locations="State_Code",
            locationmode="USA-states",
            color=color_col,
            hover_name="State",
            hover_data={
                "State_Code": True,
                sales_col: ":$,.2f",
                color_col: ":$,.2f",
                "Orders": ":,.0f",
            },
            scope="usa",
            animation_frame="Period",
            color_continuous_scale="RdYlGn",
            color_continuous_midpoint=0,
            range_color=[-p_cap, p_cap],
        )
        fig_map.update_layout(
            template="plotly_white",
            height=580,
            uirevision=f"us_map_{freq}_{use_cum}",
            paper_bgcolor="rgba(0,0,0,0)",
            margin=dict(l=10, r=10, t=20, b=95),
            geo=dict(
                bgcolor="rgba(0,0,0,0)",
                lakecolor="#EFF6FF",
                subunitcolor="#FFFFFF",
                subunitwidth=1,
            ),
            coloraxis_colorbar=dict(
                title="LN Lũy kế ($)" if use_cum else "Lợi nhuận ($)",
                thickness=14,
                len=0.78,
                tickprefix="$",
            ),
            hoverlabel=dict(bgcolor="#0F172A", font=dict(color="#FFFFFF", family="Inter, Arial, sans-serif")),
        )
        if fig_map.layout.updatemenus:
            fig_map.layout.updatemenus[0].y = -0.10
            fig_map.layout.updatemenus[0].buttons[0].args[1]["frame"]["duration"] = frame_ms
        if fig_map.layout.sliders:
            fig_map.layout.sliders[0].y = -0.02
            fig_map.layout.sliders[0].currentvalue = dict(
                prefix="Tháng: " if freq == "M" else "Quý: ",
                font=dict(size=13, color="#0F172A"),
            )
        st.plotly_chart(fig_map, use_container_width=True, config=PLOTLY_CONFIG)

    state_tot = (
        map_df.groupby(["State", "State_Code"], as_index=False)
        .agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"))
    )
    col_a, col_b = st.columns(2, gap="medium")
    with col_a:
        with st.container(border=True):
            st.markdown("##### 🟢 Top 5 Bang sinh lời cao nhất (2014–2017)")
            st.dataframe(
                state_tot.nlargest(5, "Profit").style.format({"Sales": "${:,.2f}", "Profit": "${:,.2f}"}),
                use_container_width=True,
                hide_index=True,
            )
    with col_b:
        with st.container(border=True):
            st.markdown("##### 🔴 Top 5 Bang lỗ nặng nhất (2014–2017)")
            st.dataframe(
                state_tot.nsmallest(5, "Profit").style.format({"Sales": "${:,.2f}", "Profit": "${:,.2f}"}),
                use_container_width=True,
                hide_index=True,
            )


def render_tab_monte_carlo(df: pd.DataFrame) -> None:
    if "mc_seed" not in st.session_state:
        st.session_state["mc_seed"] = 42

    def _reroll_seed() -> None:
        st.session_state["mc_seed"] = int(st.session_state.get("mc_seed", 42)) + 1

    with st.container(border=True):
        top_mc1, top_mc2 = st.columns([3.8, 1.2])
        with top_mc1:
            st.markdown('<p class="section-title">🎲 Mô phỏng Rủi ro Động Monte Carlo 2018 (Chuẩn Mùa vụ & Tăng trưởng)</p>', unsafe_allow_html=True)
            st.markdown(
                '<p class="section-desc">Phân bổ tỷ trọng mùa vụ 12 tháng trên nền thực tế năm 2017 ($93,439), thể hiện rõ cú bứt tốc lợi nhuận vào Quý 4.</p>',
                unsafe_allow_html=True,
            )
        with top_mc2:
            st.button(
                f"🎲 Chạy lại ngẫu nhiên (Seed #{st.session_state['mc_seed']})",
                on_click=_reroll_seed,
                use_container_width=True,
            )

        c_s1, c_s2, c_s3, c_s4, c_s5 = st.columns(5)
        with c_s1:
            n_sims = st.slider("Số kịch bản mô phỏng", min_value=200, max_value=2000, value=1000, step=100)
        with c_s2:
            growth_pct = st.slider("📈 Tăng trưởng kỳ vọng 2018 (%)", min_value=-10, max_value=30, value=14, step=1)
        with c_s3:
            volatility = st.slider("Độ biến động thị trường (x)", min_value=0.5, max_value=2.0, value=1.0, step=0.1)
        with c_s4:
            target_profit = st.slider("Mục tiêu Lợi nhuận 2018 ($)", min_value=20_000, max_value=250_000, value=100_000, step=5_000)
        with c_s5:
            policy_boost = st.slider("Áp trần giảm giá (+Biên LN %)", min_value=0, max_value=30, value=0, step=1)

    t0 = time.perf_counter()
    res = run_monte_carlo(
        df=df,
        n_sims=n_sims,
        volatility=volatility,
        target_profit=float(target_profit),
        growth_pct=float(growth_pct),
        policy_boost_pct=float(policy_boost),
        seed=int(st.session_state["mc_seed"]),
    )
    elapsed_ms = (time.perf_counter() - t0) * 1000.0

    st.caption(
        f"⚡ NumPy `default_rng({st.session_state['mc_seed']})` mô phỏng {n_sims:,} kịch bản × 12 tháng trong **{elapsed_ms:.2f} ms** | "
        f"Nền thực tế 2017: **${res['base_2017_annual']:,.0f}** (tăng trưởng thực 2016→2017: +14.24%) | "
        f"Kỳ vọng 2018 sau điều chỉnh: **${res['expected_2018_annual']:,.0f}/năm**."
    )

    p5_end = float(res["p5"][-1])
    p50_end = float(res["p50"][-1])
    p95_end = float(res["p95"][-1])
    prob = float(res["prob_hit_target"])

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        v_prob = "profit-pos" if prob >= 50 else "loss-warn"
        st.markdown(
            render_kpi_card("Xác Suất Đạt Mục Tiêu", f"{prob:.1f}%", f"Mục tiêu: ${target_profit:,.0f}", "Target", v_prob),
            unsafe_allow_html=True,
        )
    with k2:
        st.markdown(
            render_kpi_card("Lợi Nhuận Trung Vị (P50)", f"${p50_end:,.0f}", "Kịch bản kỳ vọng cuối 2018", "Median", "profit-pos"),
            unsafe_allow_html=True,
        )
    with k3:
        st.markdown(
            render_kpi_card("Kịch Bản Xấu Nhất (P5)", f"${p5_end:,.0f}", "Ngưỡng rủi ro 5% thấp nhất", "VaR 5%", "loss-warn"),
            unsafe_allow_html=True,
        )
    with k4:
        st.markdown(
            render_kpi_card("Kịch Bản Tốt Nhất (P95)", f"${p95_end:,.0f}", "Ngưỡng lạc quan 5% cao nhất", "Best 5%"),
            unsafe_allow_html=True,
        )

    st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)

    col_fan, col_hist = st.columns([1.35, 1.0], gap="medium")

    with col_fan:
        with st.container(border=True):
            months_2018 = [f"T{m:02d}/2018" for m in range(1, 13)]
            fig_fan = go.Figure()

            for i in range(min(40, n_sims)):
                fig_fan.add_trace(
                    go.Scatter(
                        x=months_2018,
                        y=res["sim_cum"][i],
                        mode="lines",
                        line=dict(color="rgba(37, 99, 235, 0.12)", width=1),
                        showlegend=False,
                        hoverinfo="skip",
                    )
                )

            fig_fan.add_trace(
                go.Scatter(
                    x=months_2018,
                    y=res["p95"],
                    mode="lines",
                    line=dict(color=PALETTE["emerald"], width=1.8, dash="dot"),
                    name="P95 (Tốt nhất)",
                    hovertemplate="P95: <b>%{y:$,.0f}</b><extra></extra>",
                )
            )
            fig_fan.add_trace(
                go.Scatter(
                    x=months_2018,
                    y=res["p5"],
                    mode="lines",
                    line=dict(color=PALETTE["rose"], width=1.8, dash="dot"),
                    fill="tonexty",
                    fillcolor="rgba(16, 185, 129, 0.14)",
                    name="P5 – P95 (Dải 90%)",
                    hovertemplate="P5: <b>%{y:$,.0f}</b><extra></extra>",
                )
            )
            fig_fan.add_trace(
                go.Scatter(
                    x=months_2018,
                    y=res["p50"],
                    mode="lines+markers",
                    line=dict(color=PALETTE["navy"], width=3.4),
                    marker=dict(size=6),
                    name="P50 (Trung vị)",
                    hovertemplate="P50: <b>%{y:$,.0f}</b><extra></extra>",
                )
            )
            fig_fan.add_hline(y=target_profit, line_dash="dash", line_color=PALETTE["rose"], line_width=2)
            apply_chart_theme(fig_fan, "🌀 Biểu đồ Quạt (Fan Chart): Lợi nhuận Lũy kế Mùa vụ 2018", height=430, uirevision="mc_fan")
            fig_fan.update_layout(hovermode="x unified")
            fig_fan.update_xaxes(title_text="")
            fig_fan.update_yaxes(title_text="Lợi nhuận lũy kế (USD)", tickprefix="$")
            st.plotly_chart(fig_fan, use_container_width=True, config=PLOTLY_CONFIG)

    with col_hist:
        with st.container(border=True):
            fig_hist = px.histogram(
                x=res["final_profits"],
                nbins=36,
                color_discrete_sequence=[PALETTE["primary"]],
                opacity=0.84,
            )
            fig_hist.update_traces(
                hovertemplate="Lợi nhuận cuối năm: <b>%{x:$,.0f}</b><br>Số kịch bản: <b>%{y}</b><extra></extra>"
            )
            fig_hist.add_vline(x=target_profit, line_dash="dash", line_color=PALETTE["rose"], line_width=2.4)
            fig_hist.add_vline(x=p50_end, line_dash="dot", line_color=PALETTE["emerald"], line_width=2.2)
            apply_chart_theme(fig_hist, "📊 Phân phối Lợi nhuận Cuối 2018", height=430, legend_top=False, uirevision="mc_hist")
            fig_hist.update_xaxes(title_text="Lợi nhuận cuối năm (USD)", tickprefix="$")
            fig_hist.update_yaxes(title_text="Số kịch bản")
            st.plotly_chart(fig_hist, use_container_width=True, config=PLOTLY_CONFIG)


def render_tab_3d_models(df: pd.DataFrame) -> None:
    """Mô hình 5: Không gian 3D Tương tác (Cached 3D Scatter + Mặt phẳng Z=0 & 3D Surface Terrain chuẩn NaN)."""
    # 1. Không gian 3D: Discount × Sales × Profit + Mặt phẳng hòa vốn Z = 0
    with st.container(border=True):
        st.markdown('<p class="section-title">🧊 Mô hình 3D #1: Không gian Đa chiều Giảm giá × Doanh thu × Lợi nhuận</p>', unsafe_allow_html=True)
        st.markdown(
            '<p class="section-desc">Kéo chuột để xoay 360°, cuộn chuột để phóng to/thu nhỏ. Mặt phẳng xám bán trong suốt là <b>mốc hòa vốn Z = $0</b> — mọi điểm nằm dưới mặt phẳng đều đang lỗ vốn.</p>',
            unsafe_allow_html=True,
        )

        c3d_1, c3d_2 = st.columns([1.4, 1.4])
        with c3d_1:
            view_level = st.radio(
                "Cấp độ điểm 3D",
                ["Theo Sản phẩm (1.862 điểm – Mượt 60fps)", "Theo Đơn hàng năm 2017 (3.312 dòng)"],
                horizontal=True,
                key="scatter3d_level",
            )
        with c3d_2:
            color_by = st.radio(
                "Tô màu theo",
                ["Category", "Status", "Region"],
                horizontal=True,
                key="scatter3d_color",
            )

        is_product_view = "Sản phẩm" in view_level
        if is_product_view:
            df3d = build_3d_product_data(df)
            x_axis_label = "Giảm giá TB (%)"
        else:
            df3d = df[df["Year"] == 2017].copy()
            df3d["Discount_Pct"] = df3d["Discount"] * 100.0
            x_axis_label = "Giảm giá (%)"

        color_map = (
            CATEGORY_COLORS
            if color_by == "Category"
            else ({"Có lãi": "#10B981", "Bị lỗ": "#EF4444"} if color_by == "Status" else None)
        )

        fig_3d = px.scatter_3d(
            df3d,
            x="Discount_Pct",
            y="Sales",
            z="Profit",
            color=color_by,
            size="Quantity",
            size_max=22,
            hover_name="Product Name",
            hover_data={
                "Sub-Category": True,
                "Discount_Pct": ":.1f",
                "Sales": ":$,.2f",
                "Profit": ":$,.2f",
            },
            color_discrete_map=color_map,
            opacity=0.82,
        )

        # Thêm mặt phẳng hòa vốn 3D (Z = 0)
        gx = np.linspace(0, max(float(df3d["Discount_Pct"].max()), 80.0), 10)
        gy = np.linspace(0, float(df3d["Sales"].max()), 10)
        GX, GY = np.meshgrid(gx, gy)
        GZ = np.zeros_like(GX)
        fig_3d.add_trace(
            go.Surface(
                x=GX,
                y=GY,
                z=GZ,
                showscale=False,
                opacity=0.22,
                colorscale=[[0, "#94A3B8"], [1, "#94A3B8"]],
                name="Mặt phẳng hòa vốn ($0)",
                hoverinfo="skip",
            )
        )

        fig_3d.update_layout(
            height=620,
            uirevision=f"3d_scatter_{is_product_view}",
            paper_bgcolor="rgba(0,0,0,0)",
            margin=dict(l=0, r=0, t=20, b=10),
            legend=dict(orientation="h", yanchor="bottom", y=1.01, xanchor="right", x=1.0, title_text=""),
            scene=dict(
                xaxis=dict(title=x_axis_label, ticksuffix="%", backgroundcolor="#F8FAFC", gridcolor="#CBD5E1"),
                yaxis=dict(title="Doanh thu (USD)", tickprefix="$", backgroundcolor="#F8FAFC", gridcolor="#CBD5E1"),
                zaxis=dict(title="Lợi nhuận (USD)", tickprefix="$", backgroundcolor="#F8FAFC", gridcolor="#CBD5E1"),
                camera=dict(eye=dict(x=1.55, y=-1.55, z=0.95)),
            ),
        )
        st.plotly_chart(fig_3d, use_container_width=True, config=PLOTLY_CONFIG)

    # 2. Bề mặt Địa hình 3D (3D Surface Terrain)
    with st.container(border=True):
        st.markdown('<p class="section-title">🏔️ Mô hình 3D #2: Bề mặt Địa hình Kinh doanh (3D Surface Terrain)</p>', unsafe_allow_html=True)
        surf_choice = st.radio(
            "Chọn bề mặt địa hình 3D:",
            [
                "🏔️ Địa hình Mùa vụ (Năm × Tháng × Doanh thu)",
                "🌋 Vực thẳm Chiết khấu (Khu vực × Khung giảm giá × Lợi nhuận TB)",
            ],
            horizontal=True,
            key="surf3d_choice",
        )

        if "Mùa vụ" in surf_choice:
            piv = pd.pivot_table(df, values="Sales", index="Year", columns="Month", aggfunc="sum", fill_value=0.0)
            piv = piv.reindex(index=sorted(df["Year"].unique()), columns=list(range(1, 13)), fill_value=0.0)
            fig_surf = go.Figure(
                data=[
                    go.Surface(
                        z=piv.to_numpy(dtype=float),
                        x=[f"Tháng {m}" for m in piv.columns],
                        y=[str(y) for y in piv.index],
                        colorscale="Viridis",
                        contours=dict(
                            z=dict(show=True, usecolormap=True, highlightcolor="#FFFFFF", project_z=True)
                        ),
                        colorbar=dict(title="Doanh thu ($)", thickness=14, len=0.75, tickprefix="$"),
                        hovertemplate="<b>%{y} – %{x}</b><br>Doanh thu: <b>%{z:$,.2f}</b><extra></extra>",
                    )
                ]
            )
            fig_surf.update_layout(
                height=580,
                uirevision="3d_surf_season",
                paper_bgcolor="rgba(0,0,0,0)",
                margin=dict(l=0, r=0, t=20, b=10),
                scene=dict(
                    xaxis=dict(title="Tháng trong năm", backgroundcolor="#F8FAFC", gridcolor="#CBD5E1"),
                    yaxis=dict(title="Năm", backgroundcolor="#F8FAFC", gridcolor="#CBD5E1"),
                    zaxis=dict(title="Doanh thu (USD)", tickprefix="$", backgroundcolor="#F8FAFC", gridcolor="#CBD5E1"),
                    camera=dict(eye=dict(x=1.45, y=-1.65, z=1.05)),
                ),
            )
            st.caption("💡 Xoay địa hình để thấy dãy núi cao vút vào **Tháng 9 – Tháng 11 – Tháng 12** dâng cao dần từ 2014 lên đỉnh 2017.")
        else:
            piv = build_3d_discount_surface_pivot(df)
            fig_surf = go.Figure(
                data=[
                    go.Surface(
                        z=piv.to_numpy(dtype=float),
                        x=[str(c) for c in piv.columns],
                        y=piv.index.tolist(),
                        colorscale="RdYlGn",
                        cmid=0,
                        connectgaps=False,
                        contours=dict(
                            z=dict(show=True, usecolormap=True, project_z=True)
                        ),
                        colorbar=dict(title="LN TB ($)", thickness=14, len=0.75, tickprefix="$"),
                        hovertemplate="Khu vực: <b>%{y}</b><br>Khung giảm giá: <b>%{x}</b><br>Lợi nhuận TB: <b>%{z:$,.2f}</b><extra></extra>",
                    )
                ]
            )
            fig_surf.update_layout(
                height=580,
                uirevision="3d_surf_disc",
                paper_bgcolor="rgba(0,0,0,0)",
                margin=dict(l=0, r=0, t=20, b=10),
                scene=dict(
                    xaxis=dict(title="Khung giảm giá", backgroundcolor="#F8FAFC", gridcolor="#CBD5E1"),
                    yaxis=dict(title="Khu vực", backgroundcolor="#F8FAFC", gridcolor="#CBD5E1"),
                    zaxis=dict(title="Lợi nhuận TB / dòng ($)", tickprefix="$", backgroundcolor="#F8FAFC", gridcolor="#CBD5E1"),
                    camera=dict(eye=dict(x=1.55, y=-1.55, z=1.0)),
                ),
            )
            st.caption(
                "💡 Quan sát bề mặt đổ dốc dựng đứng từ **vùng xanh (0–20%)** rơi thẳng xuống **vực đỏ sâu âm** khi chiết khấu vượt 20%. "
                "*(Lưu ý: Các vùng khuyết trên bề mặt là do khu vực **South** và **West** thực tế không áp dụng khung giảm giá **1–10%** và **21–30%**, được giữ nguyên `NaN` để không tạo mốc $0 giả.)*"
            )

        st.plotly_chart(fig_surf, use_container_width=True, config=PLOTLY_CONFIG)


def render_dynamic_models_mode(df: pd.DataFrame, source_note: str) -> None:
    st.sidebar.markdown("### ⚡ Trung tâm Mô phỏng Động")
    st.sidebar.caption(f"Nguồn: `{source_note}`")
    st.sidebar.info(
        "Chế độ hiệu năng cao: Chỉ dựng (render) duy nhất mô hình đang được chọn trên thanh Pill, "
        "loại bỏ hoàn toàn độ trễ trên Streamlit Cloud."
    )

    model_options = [
        "🏁 Đua Top & Bong bóng (48 Tháng)",
        "🔴 Live Streaming 2017",
        "🗺️ Bản đồ Lợi nhuận Mỹ",
        "🎲 Monte Carlo 2018",
        "🧊 Mô hình 3D Tương tác",
    ]
    selected_model = st.radio(
        "Chọn mô hình động:",
        model_options,
        horizontal=True,
        label_visibility="collapsed",
        key="dynamic_model_selector",
    )
    st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)

    if selected_model == model_options[0]:
        render_tab_animated_charts(df)
    elif selected_model == model_options[1]:
        render_tab_live_streaming(df)
    elif selected_model == model_options[2]:
        render_tab_us_map(df)
    elif selected_model == model_options[3]:
        render_tab_monte_carlo(df)
    else:
        render_tab_3d_models(df)


def main() -> None:
    try:
        df, source_note = load_data()
    except Exception as exc:
        st.error(f"Lỗi tải dữ liệu: {exc}")
        st.stop()

    # Hero Header
    st.markdown(
        f"""
        <div class="hero-banner">
            <div>
                <h1 class="hero-title">📊 Superstore Executive & Dynamic Models</h1>
                <p class="hero-sub">Đề tài 1 • Phân tích hiệu quả kinh doanh & Mô phỏng động chuỗi cửa hàng Superstore (Nguyễn Văn Phong – A53558)</p>
            </div>
            <div class="hero-badges">
                <span class="hero-badge">📅 2014 – 2017</span>
                <span class="hero-badge">🧾 {len(df):,} Giao dịch</span>
                <span class="hero-badge">📦 {df["Order ID"].nunique():,} Đơn hàng</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Thanh điều hướng 2 chế độ dạng Pill gọn đẹp
    mode = st.radio(
        "Chọn chế độ hiển thị:",
        ["📊 Phân tích Tổng quan", "⚡ Trung tâm Mô phỏng Động (Dynamic Models)"],
        horizontal=True,
        label_visibility="collapsed",
        key="top_mode_selector",
    )
    st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)

    if mode == "📊 Phân tích Tổng quan":
        render_overview_mode(df, source_note)
    else:
        render_dynamic_models_mode(df, source_note)


if __name__ == "__main__":
    main()
