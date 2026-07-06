import streamlit as st
import pandas as pd
from datetime import timedelta
import time
import plotly.express as px
import io

# =========================
# PAGE CONFIG
# =========================
st.set_page_config(page_title="Sales Dashboard", layout="wide")

# =========================
# LOADING ANIMATION
# =========================
with st.spinner("Loading Dashboard..."):
    time.sleep(1)

st.title("📊 Sales Dashboard Pro")

# =========================
# FILE UPLOAD
# =========================
uploaded_file = st.file_uploader("Upload Excel File", type=["xlsx"])

if uploaded_file:

    df = pd.read_excel(uploaded_file)
    df.columns = df.columns.str.strip()

    df["BillDate"] = pd.to_datetime(df["BillDate"], errors="coerce")
    df = df.dropna(subset=["BillDate"])

    st.success("Data Loaded Successfully ✅")

    # =========================
    # FILTER LOCATION
    # =========================
    locations = ["All Locations"] + sorted(df["Location"].dropna().unique())
    selected_location = st.selectbox("Select Outlet", locations)

    if selected_location != "All Locations":
        df = df[df["Location"] == selected_location]

    # =========================
    # 📅 DATE LOGIC
    # =========================
    latest_date = df["BillDate"].dt.date.max()

    today = latest_date
    yesterday = today - timedelta(days=1)

    today_sales = df[df["BillDate"].dt.date == today]["NetAmount"].sum()
    yesterday_sales = df[df["BillDate"].dt.date == yesterday]["NetAmount"].sum()
    overall_sales = df["NetAmount"].sum()
    total_qty = df["Qty"].sum()

    # =========================
    # 📊 KPI DASHBOARD
    # =========================
    st.subheader("📊 KPI Dashboard")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("🟢 Today Sales", f"{today_sales:,.0f}")
    col2.metric("🔵 Yesterday Sales", f"{yesterday_sales:,.0f}")
    col3.metric("🏆 Overall Sales", f"{overall_sales:,.0f}")
    col4.metric("📦 Total Qty", f"{total_qty:,.0f}")

    st.divider()

    # =========================
    # 🔎 SEARCH DESIGN NO
    # =========================
    st.subheader("🔎 Search Design No")

    search = st.text_input("Type Design No (e.g. D, 101)")

    if search:
        search_df = df[df["DesignNo"].astype(str).str.contains(search, case=False, na=False)]
        st.dataframe(search_df, use_container_width=True)

    # =========================
    # 🎯 DESIGN + SIZE REPORT
    # =========================
    st.subheader("🎯 Design + Size Wise Sales Report")

    design_size = df.groupby(["DesignNo", "Sizes"]).agg(
        TotalQty=("Qty", "sum"),
        TotalSales=("NetAmount", "sum")
    ).reset_index()

    design_size = design_size.sort_values("TotalSales", ascending=False).reset_index(drop=True)
    design_size.insert(0, "S.No", range(1, len(design_size) + 1))

    st.dataframe(design_size, use_container_width=True)

    # =========================
    # 🔥 TOP 5 PRODUCTS
    # =========================
    st.subheader("🔥 Top 5 Selling Products")

    top5 = df.groupby("DesignNo").agg(
        TotalQty=("Qty", "sum"),
        TotalSales=("NetAmount", "sum")
    ).reset_index()

    top5 = top5.sort_values("TotalQty", ascending=False).head(5)

    fig = px.bar(
        top5,
        x="DesignNo",
        y="TotalQty",
        text="TotalQty",
        title="Top 5 Products by Quantity"
    )

    st.plotly_chart(fig, use_container_width=True)

    # =========================
    # 📍 LOCATION PIE CHART
    # =========================
    st.subheader("📍 Location Wise Sales")

    location_sales = df.groupby("Location")["NetAmount"].sum().reset_index()

    fig2 = px.pie(
        location_sales,
        names="Location",
        values="NetAmount",
        title="Sales Distribution by Location"
    )

    st.plotly_chart(fig2, use_container_width=True)

    # =========================
    # ⬇️ DOWNLOAD REPORT
    # =========================
    st.subheader("⬇️ Download Full Report")

    output = io.BytesIO()

    with pd.ExcelWriter(output, engine="xlsxwriter") as writer:
        df.to_excel(writer, sheet_name="Raw Data", index=False)
        design_size.to_excel(writer, sheet_name="Design_Size_Report", index=False)
        top5.to_excel(writer, sheet_name="Top5_Products", index=False)
        location_sales.to_excel(writer, sheet_name="Location_Sales", index=False)

    st.download_button(
        label="Download Excel Report 📥",
        data=output.getvalue(),
        file_name="sales_dashboard_final.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )

else:
    st.info("👆 Upload Excel file to generate dashboard")