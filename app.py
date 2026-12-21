"""
Web Dashboard Tương Tác - Phân Tích Dữ Liệu Bán Hàng Superstore (2014 - 2017)
Xây dựng bằng Streamlit + Plotly + Pandas + NumPy.

Gồm 2 chế độ điều hướng:
1. 📊 Phân tích Tổng quan (Executive Overview Dashboard)
2. ⚡ Trung tâm Mô phỏng Động (Dynamic Models: Animated Charts, Live Streaming,
   Animated US Choropleth Map, Vectorized NumPy Monte Carlo Simulation)
"""

from pathlib import Path
import time
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(
    page_title="Superstore Executive & Dynamic Models Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Ánh xạ tên bang Hoa Kỳ sang mã 2 chữ cái chuẩn USPS (gồm đủ 49 bang trong Superstore + AK/HI)
US_STATE_TO_ABBREV: dict[str, str] = {
    "Alabama": "AL",
    "Alaska": "AK",
    "Arizona": "AZ",
    "Arkansas": "AR",
    "California": "CA",
    "Colorado": "CO",
    "Connecticut": "CT",
    "Delaware": "DE",
    "District of Columbia": "DC",
    "Florida": "FL",
    "Georgia": "GA",
    "Hawaii": "HI",
    "Idaho": "ID",
    "Illinois": "IL",
    "Indiana": "IN",
    "Iowa": "IA",
    "Kansas": "KS",
    "Kentucky": "KY",
    "Louisiana": "LA",
    "Maine": "ME",
    "Maryland": "MD",
    "Massachusetts": "MA",
    "Michigan": "MI",
    "Minnesota": "MN",
    "Mississippi": "MS",
    "Missouri": "MO",
    "Montana": "MT",
    "Nebraska": "NE",
    "Nevada": "NV",
    "New Hampshire": "NH",
    "New Jersey": "NJ",
    "New Mexico": "NM",
    "New York": "NY",
    "North Carolina": "NC",
    "North Dakota": "ND",
    "Ohio": "OH",
    "Oklahoma": "OK",
    "Oregon": "OR",
    "Pennsylvania": "PA",
    "Rhode Island": "RI",
    "South Carolina": "SC",
    "South Dakota": "SD",
    "Tennessee": "TN",
    "Texas": "TX",
    "Utah": "UT",
    "Vermont": "VT",
    "Virginia": "VA",
    "Washington": "WA",
    "West Virginia": "WV",
    "Wisconsin": "WI",
    "Wyoming": "WY",
}

CATEGORY_COLORS = {
    "Technology": "#1E6091",
    "Office Supplies": "#2A9D8F",
    "Furniture": "#E63946",
}

# Custom CSS cho giao diện Executive hiện đại
st.markdown(
    """
    <style>
    .main-header {
        background: linear-gradient(90deg, #0F2942 0%, #1E6091 100%);
        padding: 1.25rem 1.75rem;
        border-radius: 10px;
        color: #FFFFFF;
        margin-bottom: 1.1rem;
    }
    .main-header h1 {
        margin: 0;
        font-size: 1.7rem;
        font-weight: 700;
        color: #FFFFFF;
    }
    .main-header p {
        margin: 0.35rem 0 0 0;
        font-size: 0.94rem;
        color: #DCE8F2;
    }
    .kpi-card {
        background-color: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-top: 4px solid #1E6091;
        border-radius: 8px;
        padding: 0.9rem 1rem;
        box-shadow: 0 2px 6px rgba(15, 41, 66, 0.06);
    }
    .kpi-card.profit-pos { border-top-color: #2A9D8F; }
    .kpi-card.loss-warn { border-top-color: #E63946; }
    .kpi-label {
        font-size: 0.80rem;
        color: #64748B;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.03em;
    }
    .kpi-value {
        font-size: 1.48rem;
        font-weight: 700;
        color: #0F2942;
        margin-top: 0.25rem;
    }
    .kpi-sub {
        font-size: 0.78rem;
        color: #475569;
        margin-top: 0.2rem;
    }
    .alert-box {
        background-color: #FEF2F2;
        border-left: 5px solid #E63946;
        padding: 0.75rem 1rem;
        border-radius: 6px;
        color: #991B1B;
        font-weight: 600;
        margin-bottom: 0.6rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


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

    # Đảm bảo cột Year_Quarter luôn tồn tại phục vụ các biểu đồ động
    df["Year_Quarter"] = df["Order Date"].dt.to_period("Q").astype(str)
    return df, source_note


def render_kpi_card(label: str, value: str, sub: str, variant: str = "") -> str:
    cls = f"kpi-card {variant}".strip()
    return (
        f'<div class="{cls}">'
        f'<div class="kpi-label">{label}</div>'
        f'<div class="kpi-value">{value}</div>'
        f'<div class="kpi-sub">{sub}</div>'
        f"</div>"
    )


# ==============================================================================
# CÁC HÀM XỬ LÝ DỮ LIỆU CHO TRUNG TÂM MÔ PHỎNG ĐỘNG (PURE & TESTABLE)
# ==============================================================================
@st.cache_data
def build_racing_and_bubble_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    Tổng hợp doanh thu, lợi nhuận, số lượng theo Year_Quarter × Sub-Category.
    Điền đầy đủ các quý bị thiếu bằng 0 để hoạt ảnh mượt mà, không giật,
    và tính doanh thu lũy kế bằng groupby('Sub-Category')['Sales'].cumsum().
    """
    all_quarters = sorted(df["Year_Quarter"].dropna().unique().tolist())
    subcat_cat = (
        df[["Sub-Category", "Category"]]
        .drop_duplicates(subset=["Sub-Category"], keep="first")
        .sort_values("Sub-Category")
    )
    all_subcats = subcat_cat["Sub-Category"].tolist()

    agg = (
        df.groupby(["Year_Quarter", "Sub-Category"], as_index=False)
        .agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"), Quantity=("Quantity", "sum"))
    )

    full_idx = pd.MultiIndex.from_product(
        [all_quarters, all_subcats], names=["Year_Quarter", "Sub-Category"]
    )
    full_df = (
        agg.set_index(["Year_Quarter", "Sub-Category"])
        .reindex(full_idx, fill_value=0.0)
        .reset_index()
        .merge(subcat_cat, on="Sub-Category", how="left")
    )
    full_df = full_df.sort_values(["Sub-Category", "Year_Quarter"]).reset_index(drop=True)
    full_df["Cumulative_Sales"] = full_df.groupby("Sub-Category")["Sales"].cumsum()
    full_df["Quantity"] = full_df["Quantity"].fillna(0.0).clip(lower=0.0)
    full_df = full_df.sort_values(["Year_Quarter", "Cumulative_Sales"], ascending=[True, True]).reset_index(drop=True)
    return full_df


@st.cache_data
def build_us_map_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    Ánh xạ State -> State_Code (2 chữ cái chuẩn Mỹ) và tổng hợp Sales, Profit
    theo Year_Quarter × State_Code trên lưới đầy đủ (điền 0 cho quý không phát sinh đơn).
    """
    tmp = df.copy()
    tmp["State_Code"] = tmp["State"].map(US_STATE_TO_ABBREV)
    tmp = tmp.dropna(subset=["State_Code"])

    all_quarters = sorted(tmp["Year_Quarter"].dropna().unique().tolist())
    state_ref = (
        tmp[["State_Code", "State"]]
        .drop_duplicates(subset=["State_Code"], keep="first")
        .sort_values("State_Code")
    )
    all_codes = state_ref["State_Code"].tolist()

    agg = (
        tmp.groupby(["Year_Quarter", "State_Code"], as_index=False)
        .agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"), Orders=("Order ID", "nunique"))
    )

    full_idx = pd.MultiIndex.from_product(
        [all_quarters, all_codes], names=["Year_Quarter", "State_Code"]
    )
    map_df = (
        agg.set_index(["Year_Quarter", "State_Code"])
        .reindex(full_idx, fill_value=0.0)
        .reset_index()
        .merge(state_ref, on="State_Code", how="left")
    )
    map_df["Orders"] = map_df["Orders"].astype(int)
    return map_df


def run_monte_carlo(
    df: pd.DataFrame,
    n_sims: int = 1000,
    volatility: float = 1.0,
    target_profit: float = 100_000.0,
    policy_boost_pct: float = 0.0,
) -> dict:
    """
    Mô phỏng rủi ro Monte Carlo 100% vector hóa bằng NumPy cho 12 tháng năm 2018
    dựa trên trung bình và độ lệch chuẩn lợi nhuận tháng giai đoạn 2014-2017.
    """
    monthly_profit = df.groupby("Year_Month")["Profit"].sum().to_numpy(dtype=float)
    hist_mean = float(np.mean(monthly_profit))
    hist_std = float(np.std(monthly_profit, ddof=1)) if len(monthly_profit) > 1 else 1.0

    adj_mean = hist_mean * (1.0 + policy_boost_pct / 100.0)
    adj_std = hist_std * volatility

    np.random.seed(42)
    sim_monthly = np.random.normal(loc=adj_mean, scale=adj_std, size=(n_sims, 12))
    sim_cum = np.cumsum(sim_monthly, axis=1)

    p5, p50, p95 = np.percentile(sim_cum, [5, 50, 95], axis=0)
    final_profits = sim_cum[:, -1]
    prob_hit_target = float(np.mean(final_profits >= target_profit) * 100.0)

    return {
        "hist_mean": hist_mean,
        "hist_std": hist_std,
        "adj_mean": adj_mean,
        "adj_std": adj_std,
        "sim_cum": sim_cum,
        "p5": p5,
        "p50": p50,
        "p95": p95,
        "final_profits": final_profits,
        "prob_hit_target": prob_hit_target,
    }


# ==============================================================================
# CHẾ ĐỘ 1: PHÂN TÍCH TỔNG QUAN (GIỮ NGUYÊN TOÀN BỘ DASHBOARD HIỆN CÓ)
# ==============================================================================
def render_overview_mode(df: pd.DataFrame, source_note: str) -> None:
    st.sidebar.header("🎛️ Bộ lọc phân tích")
    st.sidebar.caption(f"Nguồn dữ liệu: `{source_note}`")

    years = sorted(df["Year"].unique().tolist())
    regions = sorted(df["Region"].unique().tolist())
    categories = sorted(df["Category"].unique().tolist())
    segments = sorted(df["Segment"].unique().tolist())

    sel_years = st.sidebar.multiselect("Năm (Year)", years, default=years)
    sel_regions = st.sidebar.multiselect("Khu vực (Region)", regions, default=regions)
    sel_categories = st.sidebar.multiselect("Danh mục (Category)", categories, default=categories)
    sel_segments = st.sidebar.multiselect("Phân khúc (Segment)", segments, default=segments)

    df_filtered = df[
        df["Year"].isin(sel_years)
        & df["Region"].isin(sel_regions)
        & df["Category"].isin(sel_categories)
        & df["Segment"].isin(sel_segments)
    ].copy()

    if df_filtered.empty:
        st.warning("⚠️ Không có dữ liệu phù hợp với điều kiện lọc hiện tại. Vui lòng chọn thêm giá trị ở Sidebar.")
        st.stop()

    # KPI Row (5 cards)
    total_sales = float(df_filtered["Sales"].sum())
    total_profit = float(df_filtered["Profit"].sum())
    profit_margin = (total_profit / total_sales * 100) if total_sales > 0 else 0.0
    unique_orders = int(df_filtered["Order ID"].nunique())
    total_lines = len(df_filtered)
    loss_lines = int((df_filtered["Profit"] < 0).sum())
    loss_rate = (loss_lines / total_lines * 100) if total_lines > 0 else 0.0

    c1, c2, c3, c4, c5 = st.columns(5)
    with c1:
        st.markdown(
            render_kpi_card("Tổng Doanh Thu", f"${total_sales:,.2f}", f"{total_lines:,} dòng giao dịch"),
            unsafe_allow_html=True,
        )
    with c2:
        variant = "profit-pos" if total_profit >= 0 else "loss-warn"
        st.markdown(
            render_kpi_card("Tổng Lợi Nhuận", f"${total_profit:,.2f}", "Lợi nhuận ròng sau chiết khấu", variant),
            unsafe_allow_html=True,
        )
    with c3:
        st.markdown(
            render_kpi_card("Biên Lợi Nhuận", f"{profit_margin:.2f}%", "Profit / Sales", "profit-pos"),
            unsafe_allow_html=True,
        )
    with c4:
        avg_order_val = total_sales / unique_orders if unique_orders > 0 else 0.0
        st.markdown(
            render_kpi_card("Số Đơn Hàng", f"{unique_orders:,}", f"TB ${avg_order_val:,.2f} / đơn"),
            unsafe_allow_html=True,
        )
    with c5:
        st.markdown(
            render_kpi_card("Tỷ Lệ Dòng Bị Lỗ", f"{loss_rate:.2f}%", f"{loss_lines:,} / {total_lines:,} dòng lỗ", "loss-warn"),
            unsafe_allow_html=True,
        )

    st.markdown("<br>", unsafe_allow_html=True)

    # Chart 1: Monthly Sales & Profit Trend
    monthly = (
        df_filtered.groupby("Year_Month", as_index=False)
        .agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"))
        .sort_values("Year_Month")
    )

    fig_trend = go.Figure()
    fig_trend.add_trace(
        go.Scatter(
            x=monthly["Year_Month"],
            y=monthly["Sales"],
            name="Doanh thu (Sales)",
            mode="lines+markers",
            line=dict(color="#1E6091", width=2.8),
            marker=dict(size=6),
        )
    )
    fig_trend.add_trace(
        go.Scatter(
            x=monthly["Year_Month"],
            y=monthly["Profit"],
            name="Lợi nhuận (Profit)",
            mode="lines+markers",
            line=dict(color="#2A9D8F", width=2.8),
            marker=dict(size=6),
        )
    )
    fig_trend.update_layout(
        title="📈 Xu hướng Doanh thu & Lợi nhuận theo Tháng",
        xaxis_title="Tháng (Year-Month)",
        yaxis_title="Giá trị (USD)",
        hovermode="x unified",
        template="plotly_white",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        height=400,
    )
    st.plotly_chart(fig_trend, use_container_width=True)

    # Row 2: Region Grouped Bar & Region x Category Heatmap
    col_left, col_right = st.columns(2)

    with col_left:
        reg_df = (
            df_filtered.groupby("Region", as_index=False)
            .agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"))
            .sort_values("Sales", ascending=False)
        )
        fig_reg = go.Figure(
            data=[
                go.Bar(name="Doanh thu", x=reg_df["Region"], y=reg_df["Sales"], marker_color="#1E6091"),
                go.Bar(name="Lợi nhuận", x=reg_df["Region"], y=reg_df["Profit"], marker_color="#2A9D8F"),
            ]
        )
        fig_reg.update_layout(
            barmode="group",
            title="🌍 Doanh thu & Lợi nhuận theo Khu vực",
            xaxis_title="Khu vực",
            yaxis_title="USD",
            template="plotly_white",
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
            height=400,
        )
        st.plotly_chart(fig_reg, use_container_width=True)

    with col_right:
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
            title="🔥 Heatmap Lợi nhuận: Khu vực × Danh mục (USD)",
        )
        fig_hm.update_layout(height=400, template="plotly_white")
        st.plotly_chart(fig_hm, use_container_width=True)

    # Row 3: Tabs for Top 10 Products
    st.subheader("🏆 Phân tích Hiệu quả Sản phẩm (Top 10)")
    prod_agg = (
        df_filtered.groupby(["Product ID", "Product Name", "Category", "Sub-Category"], as_index=False)
        .agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"), Quantity=("Quantity", "sum"))
    )
    prod_agg["Short_Name"] = prod_agg["Product Name"].apply(
        lambda x: x if len(str(x)) <= 45 else str(x)[:42] + "..."
    )

    tab1, tab2, tab3 = st.tabs(
        ["💰 Top 10 Doanh thu", "📈 Top 10 Lợi nhuận", "🚨 Top 10 Lỗ nặng nhất"]
    )

    with tab1:
        top_sales = prod_agg.nlargest(10, "Sales").sort_values("Sales", ascending=True)
        fig_ts = px.bar(
            top_sales,
            x="Sales",
            y="Short_Name",
            orientation="h",
            color="Category",
            hover_data={"Product Name": True, "Profit": ":,.2f", "Quantity": True},
            title="Top 10 Sản phẩm có Doanh thu cao nhất",
            color_discrete_sequence=["#1E6091", "#2A9D8F", "#0F2942"],
        )
        fig_ts.update_layout(yaxis_title="", xaxis_title="Doanh thu (USD)", template="plotly_white", height=420)
        st.plotly_chart(fig_ts, use_container_width=True)

    with tab2:
        top_profit = prod_agg.nlargest(10, "Profit").sort_values("Profit", ascending=True)
        fig_tp = px.bar(
            top_profit,
            x="Profit",
            y="Short_Name",
            orientation="h",
            color="Category",
            hover_data={"Product Name": True, "Sales": ":,.2f", "Quantity": True},
            title="Top 10 Sản phẩm có Lợi nhuận cao nhất",
            color_discrete_sequence=["#2A9D8F", "#1E6091", "#0F2942"],
        )
        fig_tp.update_layout(yaxis_title="", xaxis_title="Lợi nhuận (USD)", template="plotly_white", height=420)
        st.plotly_chart(fig_tp, use_container_width=True)

    with tab3:
        top_loss = prod_agg.nsmallest(10, "Profit").sort_values("Profit", ascending=False)
        fig_tl = px.bar(
            top_loss,
            x="Profit",
            y="Short_Name",
            orientation="h",
            color="Category",
            hover_data={"Product Name": True, "Sales": ":,.2f", "Quantity": True},
            title="Top 10 Sản phẩm gây lỗ nặng nhất",
            color_discrete_sequence=["#E63946", "#F4A261", "#9B2226"],
        )
        fig_tl.update_layout(yaxis_title="", xaxis_title="Lỗ ròng (USD)", template="plotly_white", height=420)
        st.plotly_chart(fig_tl, use_container_width=True)

    # Row 4: Discount vs Profit Scatter + Pearson correlation via np.corrcoef()
    disc_arr = df_filtered["Discount"].to_numpy(dtype=float)
    prof_arr = df_filtered["Profit"].to_numpy(dtype=float)
    if len(disc_arr) >= 2 and np.std(disc_arr) > 0 and np.std(prof_arr) > 0:
        pearson_r = float(np.corrcoef(disc_arr, prof_arr)[0, 1])
        corr_text = f"Hệ số tương quan Pearson (Discount vs Profit): r = {pearson_r:.4f}"
    else:
        corr_text = "Không đủ biến thiên dữ liệu để tính hệ số tương quan Pearson."

    st.subheader("🏷️ Tác động của Mức giảm giá (Discount) đến Lợi nhuận (Profit)")
    st.info(f"📐 **Phân tích NumPy (`np.corrcoef`)**: {corr_text}")

    fig_scatter = px.scatter(
        df_filtered,
        x="Discount",
        y="Profit",
        color="Category",
        hover_data=["Order ID", "Sub-Category", "Region", "Sales"],
        opacity=0.65,
        title="Biểu đồ phân tán: Mức giảm giá vs. Lợi nhuận từng dòng đơn hàng",
        color_discrete_map=CATEGORY_COLORS,
    )
    fig_scatter.add_hline(y=0, line_dash="dash", line_color="#0F2942", annotation_text="Điểm hòa vốn ($0)")
    fig_scatter.update_layout(template="plotly_white", height=430)
    st.plotly_chart(fig_scatter, use_container_width=True)

    # Detailed Data Table & Export
    with st.expander("📋 Xem bảng dữ liệu chi tiết & Tải xuống CSV"):
        display_cols = [
            "Order ID",
            "Order Date",
            "Region",
            "Segment",
            "Category",
            "Sub-Category",
            "Product Name",
            "Sales",
            "Quantity",
            "Discount",
            "Profit",
            "Status",
        ]
        avail_cols = [c for c in display_cols if c in df_filtered.columns]
        st.dataframe(df_filtered[avail_cols].head(500), use_container_width=True)
        st.caption("Hiển thị tối đa 500 dòng đầu tiên trên giao diện. Nhấn nút bên dưới để tải toàn bộ dữ liệu đã lọc.")
        csv_bytes = df_filtered.to_csv(index=False, encoding="utf-8-sig").encode("utf-8-sig")
        st.download_button(
            label="⬇️ Tải dữ liệu đã lọc (.csv)",
            data=csv_bytes,
            file_name="superstore_filtered.csv",
            mime="text/csv",
        )


# ==============================================================================
# CHẾ ĐỘ 2: TRUNG TÂM MÔ PHỎNG ĐỘNG (DYNAMIC MODELS - 4 TABS)
# ==============================================================================
def render_tab_animated_charts(df: pd.DataFrame) -> None:
    st.subheader("🏁 Biểu đồ Đua Top & Bong bóng Chuyển động qua 16 Quý (2014Q1 – 2017Q4)")
    st.caption("Nhấn nút ▶️ Play ở góc dưới bên trái mỗi biểu đồ để quan sát diễn biến tăng trưởng và chuyển dịch lãi/lỗ theo thời gian.")

    anim_df = build_racing_and_bubble_data(df)
    max_cum_sales = float(anim_df["Cumulative_Sales"].max()) if not anim_df.empty else 1.0

    # 1. Animated Racing Bar Chart
    fig_race = px.bar(
        anim_df,
        x="Cumulative_Sales",
        y="Sub-Category",
        color="Category",
        orientation="h",
        animation_frame="Year_Quarter",
        animation_group="Sub-Category",
        range_x=[0, max_cum_sales * 1.15],
        color_discrete_map=CATEGORY_COLORS,
        hover_data={"Sales": ":,.2f", "Profit": ":,.2f", "Cumulative_Sales": ":,.2f"},
        text="Cumulative_Sales",
        title="🏎️ Đua Top Doanh thu Lũy kế theo Tiểu mục Sản phẩm (Sub-Category) qua từng Quý",
    )
    fig_race.update_traces(texttemplate="$%{x:,.0f}", textposition="outside")
    fig_race.update_layout(
        yaxis={"categoryorder": "total ascending", "title": "Tiểu mục sản phẩm"},
        xaxis_title="Doanh thu lũy kế (USD)",
        template="plotly_white",
        height=560,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    )
    # Đảm bảo từng frame tự sắp xếp tăng dần để thanh dẫn đầu luôn nổi lên trên cùng
    for frame in fig_race.frames:
        frame.layout = go.Layout(yaxis={"categoryorder": "total ascending"})
    if fig_race.layout.updatemenus:
        fig_race.layout.updatemenus[0].buttons[0].args[1]["frame"]["duration"] = 550
        fig_race.layout.updatemenus[0].buttons[0].args[1]["transition"]["duration"] = 300
    st.plotly_chart(fig_race, use_container_width=True)

    st.markdown("---")

    # 2. Animated Bubble Chart (Hans Rosling style)
    max_q_sales = float(anim_df["Sales"].max())
    min_q_profit = float(anim_df["Profit"].min())
    max_q_profit = float(anim_df["Profit"].max())
    pad_y = max(abs(min_q_profit), abs(max_q_profit)) * 0.15

    fig_bubble = px.scatter(
        anim_df,
        x="Sales",
        y="Profit",
        size="Quantity",
        color="Category",
        hover_name="Sub-Category",
        animation_frame="Year_Quarter",
        animation_group="Sub-Category",
        size_max=48,
        range_x=[-max_q_sales * 0.05, max_q_sales * 1.12],
        range_y=[min_q_profit - pad_y, max_q_profit + pad_y],
        color_discrete_map=CATEGORY_COLORS,
        hover_data={"Sales": ":,.2f", "Profit": ":,.2f", "Quantity": ":,.0f"},
        title="🫧 Bong bóng Chuyển động (Hans Rosling): Doanh thu vs. Lợi nhuận theo Quý",
    )
    fig_bubble.add_hline(
        y=0,
        line_dash="dash",
        line_color="#E63946",
        line_width=2,
        annotation_text="Ngưỡng hòa vốn ($0) — Bên dưới là vùng LỖ",
        annotation_position="bottom right",
        annotation_font_color="#E63946",
    )
    fig_bubble.update_layout(
        xaxis_title="Doanh thu trong Quý (USD)",
        yaxis_title="Lợi nhuận trong Quý (USD)",
        template="plotly_white",
        height=520,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    )
    if fig_bubble.layout.updatemenus:
        fig_bubble.layout.updatemenus[0].buttons[0].args[1]["frame"]["duration"] = 650
        fig_bubble.layout.updatemenus[0].buttons[0].args[1]["transition"]["duration"] = 350
    st.plotly_chart(fig_bubble, use_container_width=True)


def _render_live_snapshot(
    slice_df: pd.DataFrame,
    history_ticks: list[dict],
    kpi_ph,
    chart_ph,
    alert_ph,
    total_2017_rows: int,
) -> None:
    """Cập nhật toàn bộ giao diện Live Streaming trên 3 vùng st.empty()."""
    cum_sales = float(slice_df["Sales"].sum())
    cum_profit = float(slice_df["Profit"].sum())
    orders_done = int(slice_df["Order ID"].nunique())
    loss_df = slice_df[slice_df["Profit"] < 0]
    loss_count = len(loss_df)
    last_date_str = slice_df["Order Date"].max().strftime("%Y-%m-%d")

    with kpi_ph.container():
        k1, k2, k3, k4 = st.columns(4)
        with k1:
            st.markdown(
                render_kpi_card("Doanh Thu Lũy Kế (2017)", f"${cum_sales:,.2f}", f"Ngày hiện tại: {last_date_str}"),
                unsafe_allow_html=True,
            )
        with k2:
            v = "profit-pos" if cum_profit >= 0 else "loss-warn"
            st.markdown(
                render_kpi_card("Lợi Nhuận Lũy Kế (2017)", f"${cum_profit:,.2f}", f"Tiến độ: {len(slice_df):,}/{total_2017_rows:,} dòng", v),
                unsafe_allow_html=True,
            )
        with k3:
            st.markdown(
                render_kpi_card("Số Đơn Đã Xử Lý", f"{orders_done:,}", "Unique Order ID"),
                unsafe_allow_html=True,
            )
        with k4:
            loss_pct = (loss_count / len(slice_df) * 100.0) if len(slice_df) > 0 else 0.0
            st.markdown(
                render_kpi_card("Dòng Đơn Lỗ Phát Hiện", f"{loss_count:,}", f"Chiếm {loss_pct:.1f}% dòng đã quét", "loss-warn"),
                unsafe_allow_html=True,
            )

    hist_df = pd.DataFrame(history_ticks)
    fig_live = go.Figure()
    fig_live.add_trace(
        go.Scatter(
            x=hist_df["Tick_Label"],
            y=hist_df["Cum_Sales"],
            name="Doanh thu lũy kế",
            mode="lines+markers",
            line=dict(color="#1E6091", width=2.8),
            marker=dict(size=5),
        )
    )
    fig_live.add_trace(
        go.Scatter(
            x=hist_df["Tick_Label"],
            y=hist_df["Cum_Profit"],
            name="Lợi nhuận lũy kế",
            mode="lines+markers",
            line=dict(color="#2A9D8F", width=2.8),
            marker=dict(size=5),
        )
    )
    fig_live.update_layout(
        title="📡 Luồng Doanh thu & Lợi nhuận Lũy kế Thời gian thực (Năm 2017)",
        xaxis_title="Nhịp cập nhật (Ngày giao dịch)",
        yaxis_title="USD",
        hovermode="x unified",
        template="plotly_white",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        height=340,
    )
    chart_ph.plotly_chart(fig_live, use_container_width=True)

    with alert_ph.container():
        st.markdown("#### 🚨 Bảng Cảnh báo Đỏ (Live Loss Alert – 5 dòng đơn lỗ gần nhất)")
        if loss_df.empty:
            st.success("✅ Chưa phát hiện dòng đơn hàng nào bị lỗ trong luồng hiện tại.")
        else:
            recent_loss = loss_df.tail(5).iloc[::-1].copy()
            high_disc_count = int((recent_loss["Discount"] > 0.20).sum())
            if high_disc_count > 0:
                st.markdown(
                    f'<div class="alert-box">⚠️ CẢNH BÁO NÓNG: Có {high_disc_count}/5 dòng lỗ gần nhất áp dụng mức chiết khấu vượt ngưỡng 20%!</div>',
                    unsafe_allow_html=True,
                )
            display_alert = pd.DataFrame(
                {
                    "Order ID": recent_loss["Order ID"],
                    "Order Date": recent_loss["Order Date"].dt.strftime("%Y-%m-%d"),
                    "Product Name": recent_loss["Product Name"],
                    "Discount": (recent_loss["Discount"] * 100).map(lambda x: f"{x:.0f}%"),
                    "Profit": recent_loss["Profit"].map(lambda x: f"${x:,.2f}"),
                    "Mức Cảnh Báo": np.where(
                        recent_loss["Discount"] > 0.20,
                        "🔴 Vượt trần giảm giá (>20%)",
                        "🟠 Lỗ biên mỏng (≤20%)",
                    ),
                }
            )
            st.dataframe(display_alert, use_container_width=True, hide_index=True)


def render_tab_live_streaming(df: pd.DataFrame) -> None:
    st.subheader("🔴 Trung tâm Điều hành Thời gian thực (Live Real-Time Streaming Simulator – Năm 2017)")
    df_2017 = df[df["Year"] == 2017].sort_values(["Order Date", "Row ID"]).reset_index(drop=True)
    if df_2017.empty:
        st.warning("Không có dữ liệu năm 2017 để giả lập.")
        return

    if "live_running" not in st.session_state:
        st.session_state["live_running"] = False

    ctrl1, ctrl2, ctrl3, ctrl4 = st.columns([2.2, 2.2, 1.3, 1.1])
    with ctrl1:
        speed = st.slider("⏱️ Tốc độ phát (giây/nhịp)", min_value=0.1, max_value=1.0, value=0.25, step=0.05)
    with ctrl2:
        batch_size = st.slider("📦 Số dòng đơn mỗi nhịp", min_value=5, max_value=50, value=18, step=1)
    with ctrl3:
        st.markdown("<br>", unsafe_allow_html=True)
        start_btn = st.button("▶️ Bắt đầu phát Live", type="primary", use_container_width=True)
    with ctrl4:
        st.markdown("<br>", unsafe_allow_html=True)
        stop_btn = st.button("⏹️ Dừng", use_container_width=True)

    if start_btn:
        st.session_state["live_running"] = True
    if stop_btn:
        st.session_state["live_running"] = False

    progress_ph = st.empty()
    kpi_ph = st.empty()
    chart_ph = st.empty()
    alert_ph = st.empty()

    total_rows = len(df_2017)

    if st.session_state["live_running"]:
        history_ticks: list[dict] = []
        max_ticks = min(60, int(np.ceil(total_rows / batch_size)))
        for tick in range(1, max_ticks + 1):
            end_idx = min(tick * batch_size, total_rows)
            slice_df = df_2017.iloc[:end_idx]
            last_dt = slice_df["Order Date"].iloc[-1].strftime("%m-%d")
            history_ticks.append(
                {
                    "Tick_Label": f"#{tick} ({last_dt})",
                    "Cum_Sales": float(slice_df["Sales"].sum()),
                    "Cum_Profit": float(slice_df["Profit"].sum()),
                }
            )
            progress_ph.progress(
                end_idx / total_rows,
                text=f"🔴 ĐANG PHÁT LIVE — Nhịp {tick}/{max_ticks} ({end_idx:,}/{total_rows:,} dòng đơn hàng năm 2017)",
            )
            _render_live_snapshot(slice_df, history_ticks, kpi_ph, chart_ph, alert_ph, total_rows)
            time.sleep(speed)
            if end_idx >= total_rows:
                break
        st.session_state["live_running"] = False
        st.success("✅ Hoàn tất phiên phát trực tiếp luồng đơn hàng năm 2017!")
    else:
        # Hiển thị ảnh chụp khởi tạo (3 nhịp đầu) khi chưa bấm phát Live
        init_ticks = []
        for tick in range(1, 4):
            end_idx = min(tick * batch_size, total_rows)
            s_df = df_2017.iloc[:end_idx]
            init_ticks.append(
                {
                    "Tick_Label": f"#{tick} ({s_df['Order Date'].iloc[-1].strftime('%m-%d')})",
                    "Cum_Sales": float(s_df["Sales"].sum()),
                    "Cum_Profit": float(s_df["Profit"].sum()),
                }
            )
        init_slice = df_2017.iloc[: min(3 * batch_size, total_rows)]
        progress_ph.info("⏸️ Trạng thái chờ: Nhấn **▶️ Bắt đầu phát Live** để mô phỏng đơn hàng năm 2017 đổ về theo thời gian thực.")
        _render_live_snapshot(init_slice, init_ticks, kpi_ph, chart_ph, alert_ph, total_rows)


def render_tab_us_map(df: pd.DataFrame) -> None:
    st.subheader("🗺️ Bản đồ Lợi nhuận Hoa Kỳ Đổi màu Động theo Quý (2014Q1 – 2017Q4)")
    st.caption("Màu xanh lá biểu thị bang có lãi, màu đỏ cảnh báo ổ lỗ. Nhấn ▶️ Play để theo dõi sự dịch chuyển lợi nhuận qua 49 bang.")

    map_df = build_us_map_data(df)
    p_cap = float(np.percentile(np.abs(map_df["Profit"].to_numpy(dtype=float)), 98))
    p_cap = max(p_cap, 1000.0)

    fig_map = px.choropleth(
        map_df,
        locations="State_Code",
        locationmode="USA-states",
        color="Profit",
        hover_name="State",
        hover_data={"State_Code": True, "Sales": ":,.2f", "Profit": ":,.2f", "Orders": True},
        scope="usa",
        animation_frame="Year_Quarter",
        color_continuous_scale="RdYlGn",
        color_continuous_midpoint=0,
        range_color=[-p_cap, p_cap],
        title="Biến động Lợi nhuận (USD) theo 49 Bang Hoa Kỳ qua từng Quý",
    )
    fig_map.update_layout(
        template="plotly_white",
        height=580,
        margin=dict(l=10, r=10, t=55, b=10),
        coloraxis_colorbar=dict(title="Lợi nhuận (USD)"),
    )
    if fig_map.layout.updatemenus:
        fig_map.layout.updatemenus[0].buttons[0].args[1]["frame"]["duration"] = 700
    st.plotly_chart(fig_map, use_container_width=True)

    # Tóm tắt nhanh Top 5 bang lãi nhất & lỗ nặng nhất toàn giai đoạn
    state_tot = (
        map_df.groupby(["State", "State_Code"], as_index=False)
        .agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"))
    )
    col_a, col_b = st.columns(2)
    with col_a:
        st.markdown("##### 🟢 Top 5 Bang sinh lời cao nhất (2014–2017)")
        st.dataframe(
            state_tot.nlargest(5, "Profit").style.format({"Sales": "${:,.2f}", "Profit": "${:,.2f}"}),
            use_container_width=True,
            hide_index=True,
        )
    with col_b:
        st.markdown("##### 🔴 Top 5 Bang lỗ nặng nhất (2014–2017)")
        st.dataframe(
            state_tot.nsmallest(5, "Profit").style.format({"Sales": "${:,.2f}", "Profit": "${:,.2f}"}),
            use_container_width=True,
            hide_index=True,
        )


def render_tab_monte_carlo(df: pd.DataFrame) -> None:
    st.subheader("🎲 Mô phỏng Rủi ro Động Monte Carlo cho Năm 2018 (100% NumPy Vectorized)")

    c_s1, c_s2, c_s3, c_s4 = st.columns(4)
    with c_s1:
        n_sims = st.slider("Số kịch bản mô phỏng", min_value=200, max_value=2000, value=1000, step=100)
    with c_s2:
        volatility = st.slider("Độ biến động thị trường (x)", min_value=0.5, max_value=2.0, value=1.0, step=0.1)
    with c_s3:
        target_profit = st.slider("Mục tiêu Lợi nhuận 2018 ($)", min_value=20_000, max_value=250_000, value=100_000, step=5_000)
    with c_s4:
        policy_boost = st.slider("Áp trần giảm giá (+Biên LN %)", min_value=0, max_value=30, value=0, step=1)

    t0 = time.perf_counter()
    res = run_monte_carlo(
        df=df,
        n_sims=n_sims,
        volatility=volatility,
        target_profit=float(target_profit),
        policy_boost_pct=float(policy_boost),
    )
    elapsed_ms = (time.perf_counter() - t0) * 1000.0

    st.caption(
        f"⚡ NumPy mô phỏng {n_sims:,} kịch bản × 12 tháng trong **{elapsed_ms:.2f} ms** | "
        f"Lịch sử 2014–2017: Mean = **${res['hist_mean']:,.2f}/tháng**, Std = **${res['hist_std']:,.2f}/tháng** | "
        f"Sau điều chỉnh chính sách: Mean = **${res['adj_mean']:,.2f}/tháng**, Std = **${res['adj_std']:,.2f}/tháng**."
    )

    p5_end = float(res["p5"][-1])
    p50_end = float(res["p50"][-1])
    p95_end = float(res["p95"][-1])
    prob = float(res["prob_hit_target"])

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        v_prob = "profit-pos" if prob >= 50 else "loss-warn"
        st.markdown(
            render_kpi_card("Xác Suất Đạt Mục Tiêu", f"{prob:.1f}%", f"Mục tiêu: ${target_profit:,.0f}", v_prob),
            unsafe_allow_html=True,
        )
    with k2:
        st.markdown(
            render_kpi_card("Lợi Nhuận Trung Vị (P50)", f"${p50_end:,.0f}", "Kịch bản kỳ vọng cuối 2018", "profit-pos"),
            unsafe_allow_html=True,
        )
    with k3:
        st.markdown(
            render_kpi_card("Kịch Bản Xấu Nhất (P5)", f"${p5_end:,.0f}", "Ngưỡng rủi ro 5% thấp nhất", "loss-warn"),
            unsafe_allow_html=True,
        )
    with k4:
        st.markdown(
            render_kpi_card("Kịch Bản Tốt Nhất (P95)", f"${p95_end:,.0f}", "Ngưỡng lạc quan 5% cao nhất"),
            unsafe_allow_html=True,
        )

    st.markdown("<br>", unsafe_allow_html=True)

    # 1. Fan Chart (Plotly)
    months_2018 = [f"2018-{m:02d}" for m in range(1, 13)]
    fig_fan = go.Figure()

    # 40 đường kịch bản ngẫu nhiên mờ làm nền
    n_sample_paths = min(40, n_sims)
    for i in range(n_sample_paths):
        fig_fan.add_trace(
            go.Scatter(
                x=months_2018,
                y=res["sim_cum"][i],
                mode="lines",
                line=dict(color="rgba(30, 96, 145, 0.14)", width=1),
                showlegend=False,
                hoverinfo="skip",
            )
        )

    # Dải tin cậy P5 - P95
    fig_fan.add_trace(
        go.Scatter(
            x=months_2018,
            y=res["p95"],
            mode="lines",
            line=dict(color="#2A9D8F", width=1.8, dash="dot"),
            name="P95 (Kịch bản tốt nhất)",
        )
    )
    fig_fan.add_trace(
        go.Scatter(
            x=months_2018,
            y=res["p5"],
            mode="lines",
            line=dict(color="#E63946", width=1.8, dash="dot"),
            fill="tonexty",
            fillcolor="rgba(42, 157, 143, 0.16)",
            name="P5 (Kịch bản xấu nhất) & Dải tin cậy 90%",
        )
    )
    # Đường trung vị P50 nổi bật
    fig_fan.add_trace(
        go.Scatter(
            x=months_2018,
            y=res["p50"],
            mode="lines+markers",
            line=dict(color="#0F2942", width=3.5),
            marker=dict(size=6),
            name="P50 (Trung vị kỳ vọng)",
        )
    )
    fig_fan.add_hline(
        y=target_profit,
        line_dash="dash",
        line_color="#E63946",
        line_width=2,
        annotation_text=f"Mục tiêu 2018: ${target_profit:,.0f}",
        annotation_position="top left",
        annotation_font_color="#E63946",
    )
    fig_fan.update_layout(
        title="🌀 Biểu đồ Quạt (Fan Chart): Dự báo Lợi nhuận Lũy kế 12 Tháng Năm 2018",
        xaxis_title="Tháng dự báo (Năm 2018)",
        yaxis_title="Lợi nhuận lũy kế (USD)",
        template="plotly_white",
        hovermode="x unified",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        height=440,
    )
    st.plotly_chart(fig_fan, use_container_width=True)

    # 2. Histogram phân phối lợi nhuận cuối năm 2018
    fig_hist = px.histogram(
        x=res["final_profits"],
        nbins=40,
        color_discrete_sequence=["#1E6091"],
        opacity=0.82,
        labels={"x": "Lợi nhuận cuối năm 2018 (USD)", "y": "Số kịch bản"},
        title="📊 Phân phối Xác suất Tổng Lợi nhuận Cuối năm 2018",
    )
    fig_hist.add_vline(
        x=target_profit,
        line_dash="dash",
        line_color="#E63946",
        line_width=2.5,
        annotation_text=f"Mục tiêu: ${target_profit:,.0f} (Đạt: {prob:.1f}%)",
        annotation_position="top right",
        annotation_font_color="#E63946",
    )
    fig_hist.add_vline(
        x=p50_end,
        line_dash="dot",
        line_color="#2A9D8F",
        line_width=2,
        annotation_text=f"P50: ${p50_end:,.0f}",
        annotation_position="top left",
        annotation_font_color="#0F2942",
    )
    fig_hist.update_layout(
        yaxis_title="Tần suất (Số kịch bản)",
        template="plotly_white",
        height=390,
    )
    st.plotly_chart(fig_hist, use_container_width=True)


def render_dynamic_models_mode(df: pd.DataFrame, source_note: str) -> None:
    st.sidebar.header("⚡ Trung tâm Mô phỏng Động")
    st.sidebar.caption(f"Nguồn dữ liệu: `{source_note}`")
    st.sidebar.info(
        "Chế độ này sử dụng trực tiếp toàn bộ tập dữ liệu Superstore (9.994 dòng, 2014–2017) "
        "để chạy 4 mô hình phân tích động: Racing/Bubble Charts, Live Streaming 2017, "
        "Bản đồ Choropleth Hoa Kỳ và Mô phỏng Rủi ro Monte Carlo bằng NumPy."
    )

    t1, t2, t3, t4 = st.tabs(
        [
            "🏁 Biểu đồ Đua Top & Bong bóng",
            "🔴 Live Streaming Thời gian thực",
            "🗺️ Bản đồ Lợi nhuận Hoa Kỳ",
            "🎲 Mô phỏng Rủi ro Monte Carlo",
        ]
    )
    with t1:
        render_tab_animated_charts(df)
    with t2:
        render_tab_live_streaming(df)
    with t3:
        render_tab_us_map(df)
    with t4:
        render_tab_monte_carlo(df)


def main() -> None:
    try:
        df, source_note = load_data()
    except Exception as exc:
        st.error(f"Lỗi tải dữ liệu: {exc}")
        st.stop()

    # Header
    st.markdown(
        """
        <div class="main-header">
            <h1>📊 SUPERSTORE EXECUTIVE & DYNAMIC MODELS DASHBOARD (2014 – 2017)</h1>
            <p>Đề tài 1: Phân tích dữ liệu bán hàng, đánh giá hiệu quả kinh doanh & mô phỏng động chuỗi cửa hàng Superstore</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Khu vực điều hướng 2 chế độ ngay đầu trang
    mode = st.radio(
        "Chọn chế độ hiển thị:",
        ["📊 Phân tích Tổng quan", "⚡ Trung tâm Mô phỏng Động (Dynamic Models)"],
        horizontal=True,
        label_visibility="collapsed",
    )
    st.markdown("---")

    if mode == "📊 Phân tích Tổng quan":
        render_overview_mode(df, source_note)
    else:
        render_dynamic_models_mode(df, source_note)


if __name__ == "__main__":
    main()
