import os
import numpy as np
import pandas as pd

# ==========================================
# 1. CẤU HÌNH ĐƯỜNG DẪN
# ==========================================
BASE_DIR = r"D:\github\scm-demand-inventory-optimization"
RAW_PATH = os.path.join(BASE_DIR, "data", "raw", "DataCoSupplyChainDataset.csv")
OUT_DIR = os.path.join(BASE_DIR, "data", "processed")
os.makedirs(OUT_DIR, exist_ok=True)

# ==========================================
# 2. ĐỌC & LỌC ĐỒNG BỘ VỚI EXCEL
# ==========================================
df = pd.read_csv(RAW_PATH, encoding="latin1")
df["order date (DateOrders)"] = pd.to_datetime(df["order date (DateOrders)"])

df = df[~df["Order Status"].isin(["CANCELED", "SUSPECTED_FRAUD"])]
df = df.dropna(subset=[
    "order date (DateOrders)", "Order Id", "Product Card Id",
    "Order Item Quantity", "Sales", "Days for shipping (real)"
])
df = df[
    (df["Order Item Quantity"] > 0) &
    (df["Sales"] > 0) &
    (df["Days for shipping (real)"] >= 0)
]

df["YearMonth"] = df["order date (DateOrders)"].dt.to_period("M").dt.to_timestamp()

print("So dong sau khi loc:", len(df))
print("So SKU:", df["Product Card Id"].nunique())
print("So thang:", df["YearMonth"].nunique())

# ==========================================
# 3. TẠO MA TRẬN NHU CẦU ĐỦ 37 THÁNG (ĐIỀN 0)
# ==========================================
all_months = pd.date_range(df["YearMonth"].min(), df["YearMonth"].max(), freq="MS")
all_skus = df["Product Card Id"].unique()

monthly = (
    df.groupby(["Product Card Id", "YearMonth"], as_index=False)["Order Item Quantity"]
    .sum()
    .rename(columns={"Order Item Quantity": "Actual_Qty"})
)

full_grid = pd.MultiIndex.from_product(
    [all_skus, all_months], names=["Product Card Id", "YearMonth"]
).to_frame(index=False)

monthly = full_grid.merge(monthly, on=["Product Card Id", "YearMonth"], how="left")
monthly["Actual_Qty"] = monthly["Actual_Qty"].fillna(0)

# Gắn lại nhãn ABC-XYZ để đánh giá theo nhóm
sku_sales = (
    df.groupby("Product Card Id", as_index=False)
    .agg(Total_Sales=("Sales", "sum"), Total_Qty=("Order Item Quantity", "sum"))
    .sort_values("Total_Sales", ascending=False)
)
sku_sales["Sales_Share"] = sku_sales["Total_Sales"] / sku_sales["Total_Sales"].sum()
sku_sales["Cum_Share"] = sku_sales["Sales_Share"].cumsum()
sku_sales["ABC"] = np.where(sku_sales["Cum_Share"] <= 0.80, "A",
                   np.where(sku_sales["Cum_Share"] <= 0.95, "B", "C"))

sku_stats = monthly.groupby("Product Card Id")["Actual_Qty"].agg(["mean", "std"]).reset_index()
sku_stats["CV"] = np.where(sku_stats["mean"] == 0, 0, sku_stats["std"] / sku_stats["mean"])
sku_stats["XYZ"] = np.where(sku_stats["CV"] <= 0.5, "X",
                   np.where(sku_stats["CV"] <= 1.0, "Y", "Z"))

sku_dim = sku_sales.merge(sku_stats[["Product Card Id", "mean", "std", "CV", "XYZ"]], on="Product Card Id")
sku_dim["ABC_XYZ"] = sku_dim["ABC"] + sku_dim["XYZ"]

# ==========================================
# 4. HÀM DỰ BÁO SES THUẦN NUMPY (KHÔNG CẦN statsmodels)
# ==========================================
def ses_forecast(train, h):
    y = np.asarray(train, dtype=float)
    if len(y) == 0:
        return np.zeros(h)
    # SKU bán quá ít -> fallback về MA3
    if len(y) < 3 or np.count_nonzero(y) < 4:
        val = np.mean(y[-3:]) if len(y) >= 3 else np.mean(y)
        return np.full(h, max(float(val), 0.0))

    best_alpha, best_sse = 0.3, np.inf
    for alpha in np.linspace(0.05, 0.95, 19):
        level = y[0]
        sse = 0.0
        for t in range(1, len(y)):
            err = y[t] - level
            sse += err * err
            level = alpha * y[t] + (1.0 - alpha) * level
        if sse < best_sse:
            best_sse = sse
            best_alpha = alpha

    level = y[0]
    for t in range(1, len(y)):
        level = best_alpha * y[t] + (1.0 - best_alpha) * level
    return np.full(h, max(float(level), 0.0))

# ==========================================
# 5. CHIA TRAIN / TEST & CHẠY 3 MÔ HÌNH
# ==========================================
TEST_MONTHS = 6
cutoff_date = all_months[-TEST_MONTHS]
print(f"Train: < {cutoff_date.strftime('%Y-%m')} | Test: >= {cutoff_date.strftime('%Y-%m')} ({TEST_MONTHS} thang)")

records = []
for sku, grp in monthly.sort_values("YearMonth").groupby("Product Card Id"):
    train = grp[grp["YearMonth"] < cutoff_date]["Actual_Qty"].values
    test_df = grp[grp["YearMonth"] >= cutoff_date].copy()
    h = len(test_df)

    # Mô hình 1: Moving Average 3 tháng
    ma3_val = float(np.mean(train[-3:])) if len(train) >= 3 else float(np.mean(train))
    pred_ma3 = np.full(h, max(ma3_val, 0.0))

    # Mô hình 2: Seasonal Naive (cùng kỳ 12 tháng trước)
    if len(train) >= 12:
        pred_snaive = np.array([train[-12 + (i % 12)] for i in range(h)], dtype=float)
    else:
        pred_snaive = np.full(h, max(float(train[-1]), 0.0))

    # Mô hình 3: Simple Exponential Smoothing (SES)
    pred_ets = ses_forecast(train, h)

    test_df["Pred_MA3"] = pred_ma3
    test_df["Pred_SNaive"] = pred_snaive
    test_df["Pred_ETS"] = pred_ets
    records.append(test_df)

fcst = pd.concat(records, ignore_index=True).merge(
    sku_dim[["Product Card Id", "ABC", "XYZ", "ABC_XYZ"]], on="Product Card Id", how="left"
)

# ==========================================
# 6. TÍNH KPI DỰ BÁO: WAPE, BIAS, RMSE
# ==========================================
def calc_metrics(sub_df, pred_col):
    actual = sub_df["Actual_Qty"].values
    pred = sub_df[pred_col].values
    sum_actual = actual.sum()
    if sum_actual == 0:
        return pd.Series({"WAPE": np.nan, "Bias": np.nan, "RMSE": np.sqrt(np.mean((actual - pred) ** 2))})
    wape = np.abs(actual - pred).sum() / sum_actual
    bias = (pred - actual).sum() / sum_actual
    rmse = np.sqrt(np.mean((actual - pred) ** 2))
    return pd.Series({"WAPE": wape, "Bias": bias, "RMSE": rmse})

print("\n=== SO SANH TOAN DANH MUC (6 THANG TEST) ===")
summary = []
for m_name, col in [("MA3 (Baseline)", "Pred_MA3"), ("Seasonal Naive", "Pred_SNaive"), ("ETS (SES)", "Pred_ETS")]:
    res = calc_metrics(fcst, col)
    res["Model"] = m_name
    summary.append(res)
summary_df = pd.DataFrame(summary)[["Model", "WAPE", "Bias", "RMSE"]]
print(summary_df.to_string(index=False))

print("\n=== WAPE THEO NHOM ABC-XYZ ===")
by_grp = fcst.groupby("ABC_XYZ").apply(
    lambda g: pd.Series({
        "SKU_Count": g["Product Card Id"].nunique(),
        "WAPE_MA3": calc_metrics(g, "Pred_MA3")["WAPE"],
        "WAPE_SNaive": calc_metrics(g, "Pred_SNaive")["WAPE"],
        "WAPE_ETS": calc_metrics(g, "Pred_ETS")["WAPE"],
        "Bias_ETS": calc_metrics(g, "Pred_ETS")["Bias"],
    })
).reset_index()
print(by_grp.to_string(index=False))

# ==========================================
# 7. XUẤT FILE SẠCH CHO TUẦN 4 & POWER BI
# ==========================================
sku_dim.to_csv(os.path.join(OUT_DIR, "dim_sku_abc_xyz.csv"), index=False)
monthly.to_csv(os.path.join(OUT_DIR, "fact_monthly_demand.csv"), index=False)
fcst.to_csv(os.path.join(OUT_DIR, "fact_forecast_test.csv"), index=False)
summary_df.to_csv(os.path.join(OUT_DIR, "forecast_model_comparison.csv"), index=False)

print("\nDa xuat thanh cong 4 file CSV vao:", OUT_DIR)