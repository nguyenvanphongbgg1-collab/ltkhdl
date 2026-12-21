"""
Script chuẩn hóa dữ liệu gốc Sample - Superstore.csv thành 4 bảng quan hệ:
1. orders_2014_2015.csv
2. orders_2016_2017.csv
3. customers.csv
4. products.xlsx

Kiểm chứng toàn vẹn số liệu sau khi tái ghép bảng (concat + left merge).
"""

from pathlib import Path
import pandas as pd


def main() -> None:
    base_dir = Path(__file__).resolve().parent.parent
    data_dir = base_dir / "data"
    raw_path = data_dir / "Sample - Superstore.csv"

    if not raw_path.exists():
        raise FileNotFoundError(f"Không tìm thấy file dữ liệu gốc: {raw_path}")

    print(f"[1/4] Đang đọc dữ liệu gốc từ: {raw_path} (encoding='latin1')")
    df_raw = pd.read_csv(raw_path, encoding="latin1")
    print(f"      Kích thước gốc: {df_raw.shape[0]:,} dòng x {df_raw.shape[1]} cột")

    # 1. Tạo bảng customers.csv (TUYỆT ĐỐI KHÔNG đưa Region/State/City/Postal Code vào)
    customer_cols = ["Customer ID", "Customer Name", "Segment"]
    df_customers = (
        df_raw[customer_cols]
        .drop_duplicates(subset=["Customer ID"], keep="first")
        .sort_values("Customer ID")
        .reset_index(drop=True)
    )
    customers_path = data_dir / "customers.csv"
    df_customers.to_csv(customers_path, index=False, encoding="utf-8-sig")
    print(f"[2/4] Đã lưu {customers_path.name}: {len(df_customers):,} khách hàng duy nhất")

    # 2. Tạo bảng products.xlsx (khử trùng theo Product ID)
    product_cols = ["Product ID", "Category", "Sub-Category", "Product Name"]
    df_products = (
        df_raw[product_cols]
        .drop_duplicates(subset=["Product ID"], keep="first")
        .sort_values("Product ID")
        .reset_index(drop=True)
    )
    products_path = data_dir / "products.xlsx"
    df_products.to_excel(products_path, index=False, engine="openpyxl")
    print(f"[3/4] Đã lưu {products_path.name}: {len(df_products):,} sản phẩm duy nhất")

    # 3. Tách bảng đơn hàng theo giai đoạn 2014-2015 và 2016-2017
    order_cols = [
        "Row ID",
        "Order ID",
        "Order Date",
        "Ship Date",
        "Ship Mode",
        "Customer ID",
        "Product ID",
        "Country",
        "City",
        "State",
        "Postal Code",
        "Region",
        "Sales",
        "Quantity",
        "Discount",
        "Profit",
    ]
    order_years = pd.to_datetime(df_raw["Order Date"], format="mixed").dt.year

    df_orders_14_15 = df_raw.loc[order_years.isin([2014, 2015]), order_cols].copy()
    df_orders_16_17 = df_raw.loc[order_years.isin([2016, 2017]), order_cols].copy()

    orders_14_15_path = data_dir / "orders_2014_2015.csv"
    orders_16_17_path = data_dir / "orders_2016_2017.csv"

    df_orders_14_15.to_csv(orders_14_15_path, index=False, encoding="utf-8-sig")
    df_orders_16_17.to_csv(orders_16_17_path, index=False, encoding="utf-8-sig")
    print(
        f"[4/4] Đã lưu {orders_14_15_path.name} ({len(df_orders_14_15):,} dòng) "
        f"và {orders_16_17_path.name} ({len(df_orders_16_17):,} dòng)"
    )

    # 4. Kiểm chứng toàn vẹn dữ liệu bằng cách đọc lại 4 bảng và tái ghép
    print("\n[KIỂM CHỨNG TOÀN VẸN DỮ LIỆU]")
    o1 = pd.read_csv(orders_14_15_path, encoding="utf-8-sig")
    o2 = pd.read_csv(orders_16_17_path, encoding="utf-8-sig")
    cust = pd.read_csv(customers_path, encoding="utf-8-sig")
    prod = pd.read_excel(products_path, engine="openpyxl")

    orders_all = pd.concat([o1, o2], ignore_index=True)
    merged = orders_all.merge(cust, on="Customer ID", how="left").merge(
        prod, on="Product ID", how="left"
    )

    total_rows = len(merged)
    unique_orders = merged["Order ID"].nunique()
    total_sales = float(merged["Sales"].sum())
    total_profit = float(merged["Profit"].sum())
    profit_margin = (total_profit / total_sales) * 100

    print(f" - Tổng số dòng sau ghép: {total_rows:,}")
    print(f" - Số đơn hàng duy nhất (Unique Orders): {unique_orders:,}")
    print(f" - Tổng Doanh thu (Sales): ${total_sales:,.2f}")
    print(f" - Tổng Lợi nhuận (Profit): ${total_profit:,.2f}")
    print(f" - Biên lợi nhuận chung: {profit_margin:.2f}%")

    assert total_rows == 9994, f"Expected 9994 rows, got {total_rows}"
    assert unique_orders == 5009, f"Expected 5009 orders, got {unique_orders}"
    assert abs(total_sales - 2297200.86) < 0.05, f"Sales mismatch: {total_sales}"
    assert abs(total_profit - 286397.02) < 0.05, f"Profit mismatch: {total_profit}"
    assert abs(profit_margin - 12.47) < 0.05, f"Margin mismatch: {profit_margin}"
    print(" => TẤT CẢ KIỂM CHỨNG TOÀN VẸN ĐỀU ĐẠT 100%!")


if __name__ == "__main__":
    main()
