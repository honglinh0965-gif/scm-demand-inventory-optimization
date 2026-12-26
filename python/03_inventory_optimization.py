# -*- coding: utf-8 -*-
"""
Created on Sat Dec 26 16:13:48 2026

@author: DELL
"""

import os
import numpy as np
import pandas as pd
from scipy.stats import norm

# ==========================================
# 1. CẤU HÌNH & THAM SỐ GIẢ ĐỊNH (KHỚP docs/assumptions.md)
# ==========================================
BASE_DIR = r"D:\github\scm-demand-inventory-optimization"
RAW_PATH = os.path.join(BASE_DIR, "data", "raw", "DataCoSupplyChainDataset.csv")
PROC_DIR = os.path.join(BASE_DIR, "data", "processed")

COGS_RATE = 0.70          # Giá vốn = 70% doanh thu
HOLDING_RATE = 0.22       # Chi phí lưu kho = 22% giá vốn / năm
ORDERING_COST = 50.0      # Chi phí đặt hàng giả định = $50 / lần đặt
DAYS_PER_MONTH = 30.0
BASELINE_SS_DAYS = 14.0   # Chính sách cũ: giữ cố định 14 ngày tồn kho an toàn

# Target CSL phân tầng theo ABC-XYZ
CSL_MAP = {
    "AX": 0.98, "AY": 0.96, "AZ": 0.95,
    "BX": 0.95, "BY": 0.92, "BZ": 0.88,
    "CX": 0.90, "CY": 0.88, "CZ": 0.85,
}

# ==========================================
# 2. ĐỌC DỮ LIỆU ĐẦU VÀO
# ==========================================
raw = pd.read_csv(RAW_PATH, encoding="latin1")
raw = raw[~raw["Order Status"].isin(["CANCELED", "SUSPECTED_FRAUD"])]
raw = raw.dropna(subset=[
    "order date (DateOrders)", "Order Id", "Product Card Id",
    "Order Item Quantity", "Sales", "Days for shipping (real)"
])
raw = raw[
    (raw["Order Item Quantity"] > 0) &
    (raw["Sales"] > 0) &
    (raw["Days for shipping (real)"] >= 0)
]

sku_dim = pd.read_csv(os.path.join(PROC_DIR, "dim_sku_abc_xyz.csv"))
fcst = pd.read_csv(os.path.join(PROC_DIR, "fact_forecast_test.csv"))
fcst["YearMonth"] = pd.to_datetime(fcst["YearMonth"])

# ==========================================
# 3. TÍNH LEAD TIME, ĐƠN GIÁ VỐN & SAI SỐ DỰ BÁO THEO SKU
# ==========================================
# Lead time trung bình & độ lệch chuẩn thực tế (đơn vị: ngày)
lt_stats = (
    raw.groupby("Product Card Id", as_index=False)["Days for shipping (real)"]
    .agg(LT_Mean_Days="mean", LT_Std_Days="std")
)
lt_stats["LT_Std_Days"] = lt_stats["LT_Std_Days"].fillna(0)

# Đơn giá bán & giá vốn trung bình theo SKU
price_stats = (
    raw.groupby("Product Card Id", as_index=False)
    .agg(Total_Sales=("Sales", "sum"), Total_Qty=("Order Item Quantity", "sum"))
)
price_stats["Unit_Price"] = price_stats["Total_Sales"] / price_stats["Total_Qty"]
price_stats["Unit_COGS"] = price_stats["Unit_Price"] * COGS_RATE

# Sai số dự báo ETS (quy đổi về theo ngày) từ tập Test 6 tháng
fcst["Err_Monthly"] = fcst["Actual_Qty"] - fcst["Pred_ETS"]
err_stats = (
    fcst.groupby("Product Card Id", as_index=False)
    .agg(
        Avg_Fcst_Monthly=("Pred_ETS", "mean"),
        RMSE_Monthly=("Err_Monthly", lambda s: np.sqrt(np.mean(s ** 2)))
    )
)
err_stats["Fcst_Daily"] = err_stats["Avg_Fcst_Monthly"] / DAYS_PER_MONTH
err_stats["Sigma_D_Daily"] = err_stats["RMSE_Monthly"] / np.sqrt(DAYS_PER_MONTH)

# Gộp thành bảng chính sách dim_sku_policy
policy = (
    sku_dim[["Product Card Id", "ABC", "XYZ", "ABC_XYZ", "Total_Sales", "Total_Qty", "mean", "std", "CV"]]
    .merge(lt_stats, on="Product Card Id", how="left")
    .merge(price_stats[["Product Card Id", "Unit_Price", "Unit_COGS"]], on="Product Card Id", how="left")
    .merge(err_stats[["Product Card Id", "Fcst_Daily", "Sigma_D_Daily"]], on="Product Card Id", how="left")
)

policy["Target_CSL"] = policy["ABC_XYZ"].map(CSL_MAP).fillna(0.85)
policy["Z_Score"] = norm.ppf(policy["Target_CSL"])

# ==========================================
# 4. TÍNH DYNAMIC SAFETY STOCK, ROP & EOQ
# ==========================================
# Công thức chuẩn kết hợp biến động nhu cầu và biến động Lead Time:
# SS = Z * sqrt(LT_Mean * sigma_d^2 + d^2 * sigma_LT^2)
policy["SS_Proposed"] = np.ceil(
    policy["Z_Score"] * np.sqrt(
        policy["LT_Mean_Days"] * (policy["Sigma_D_Daily"] ** 2)
        + (policy["Fcst_Daily"] ** 2) * (policy["LT_Std_Days"] ** 2)
    )
)
policy["ROP_Proposed"] = np.ceil(policy["Fcst_Daily"] * policy["LT_Mean_Days"] + policy["SS_Proposed"])

# EOQ hàng năm: sqrt(2 * D_annual * S / H)
policy["Annual_Demand"] = policy["Fcst_Daily"] * 365.0
policy["Unit_Holding_Cost"] = policy["Unit_COGS"] * HOLDING_RATE
policy["EOQ"] = np.where(
    (policy["Annual_Demand"] > 0) & (policy["Unit_Holding_Cost"] > 0),
    np.ceil(np.sqrt(2 * policy["Annual_Demand"] * ORDERING_COST / policy["Unit_Holding_Cost"])),
    0
)

# Chính sách cũ (Baseline): giữ cố định 14 ngày bán hàng làm Safety Stock
policy["SS_Baseline"] = np.ceil(policy["Fcst_Daily"] * BASELINE_SS_DAYS)
policy["ROP_Baseline"] = np.ceil(policy["Fcst_Daily"] * policy["LT_Mean_Days"] + policy["SS_Baseline"])

# ==========================================
# 5. BACKTESTING 6 THÁNG TEST (SO SÁNH TRƯỚC vs. SAU)
# ==========================================
bt = fcst.merge(
    policy[[
        "Product Card Id", "Unit_COGS", "Unit_Holding_Cost",
        "SS_Baseline", "SS_Proposed", "EOQ", "LT_Mean_Days"
    ]],
    on="Product Card Id",
    how="left"
)

# Chi phí lưu kho Safety Stock trong 6 tháng (nửa năm)
bt["Avg_Inv_Base_Units"] = bt["SS_Baseline"] + bt["EOQ"] / 2.0
bt["Avg_Inv_Prop_Units"] = bt["SS_Proposed"] + bt["EOQ"] / 2.0

bt["Inv_Value_Base"] = bt["Avg_Inv_Base_Units"] * bt["Unit_COGS"]
bt["Inv_Value_Prop"] = bt["Avg_Inv_Prop_Units"] * bt["Unit_COGS"]

bt["Holding_Cost_Base"] = bt["Inv_Value_Base"] * (HOLDING_RATE / 12.0)
bt["Holding_Cost_Prop"] = bt["Inv_Value_Prop"] * (HOLDING_RATE / 12.0)

# Phát hiện tháng có nguy cơ thiếu hàng (Actual vượt quá dự báo + Safety Stock)
bt["Shortage_Base"] = np.maximum(bt["Actual_Qty"] - (bt["Pred_ETS"] + bt["SS_Baseline"]), 0)
bt["Shortage_Prop"] = np.maximum(bt["Actual_Qty"] - (bt["Pred_ETS"] + bt["SS_Proposed"]), 0)

# Tổng hợp toàn danh mục
total_actual = bt["Actual_Qty"].sum()
summary = pd.DataFrame({
    "Chi so": [
        "Tong von ton kho TB / thang (USD)",
        "Chi phi luu kho 6 thang (USD)",
        "Tong san luong thieu hang (Units)",
        "Fill Rate (%)"
    ],
    "Baseline (14 ngay co dinh)": [
        bt.groupby("YearMonth")["Inv_Value_Base"].sum().mean(),
        bt["Holding_Cost_Base"].sum(),
        bt["Shortage_Base"].sum(),
        (1 - bt["Shortage_Base"].sum() / total_actual) * 100
    ],
    "Proposed (Dynamic ABC-XYZ)": [
        bt.groupby("YearMonth")["Inv_Value_Prop"].sum().mean(),
        bt["Holding_Cost_Prop"].sum(),
        bt["Shortage_Prop"].sum(),
        (1 - bt["Shortage_Prop"].sum() / total_actual) * 100
    ]
})
summary["Chenh lech (%)"] = np.where(
    summary["Baseline (14 ngay co dinh)"] != 0,
    (summary["Proposed (Dynamic ABC-XYZ)"] - summary["Baseline (14 ngay co dinh)"])
    / summary["Baseline (14 ngay co dinh)"] * 100,
    0
)

print("=== KET QUA BACKTESTING (6 THANG TEST) ===")
print(summary.to_string(index=False))

# ==========================================
# 6. XUẤT FILE CSV CHO POWER BI (TUẦN 5)
# ==========================================
policy.to_csv(os.path.join(PROC_DIR, "dim_sku_policy.csv"), index=False)
bt.to_csv(os.path.join(PROC_DIR, "fact_backtest_6m.csv"), index=False)
summary.to_csv(os.path.join(PROC_DIR, "backtest_summary.csv"), index=False)

print("\nDa xuat thanh cong 3 file CSV moi vao:", PROC_DIR)