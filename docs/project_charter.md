# Project Charter — End-to-End Demand Forecasting & Inventory Optimization

**Dataset:** DataCo Smart Supply Chain for Big Data Analysis  
**Tools:** Excel (Power Query, Pivot, ABC–XYZ) → Python (Forecasting, Safety Stock/ROP, Backtest) → Power BI (Star Schema & What-if Control Tower)

## 1. Bối cảnh (Context)
Bộ dữ liệu **DataCo Smart Supply Chain** ghi nhận **37 tháng giao dịch** (01/01/2015 – 31/01/2018) với **180.519 dòng chi tiết đơn hàng**, tương ứng **65.752 đơn hàng duy nhất** (`Order Id`), **118 SKU** (`Product Card Id`) thuộc **50 ngành hàng** (`Category Name`).

Dữ liệu cung cấp đồng thời nhu cầu lịch sử (`Order Item Quantity`, `Sales`) và hiệu suất giao hàng (`Days for shipping (real)`, `Days for shipment (scheduled)`, `Late_delivery_risk`). Tuy nhiên, doanh nghiệp chưa có cơ chế kết nối giữa sai số dự báo nhu cầu, biến động lead time và mức tồn kho an toàn (Safety Stock).

## 2. Vấn đề cốt lõi (Problem Statement)
Chính sách tồn kho cố định (rule-of-thumb) và bỏ qua độ lệch lead time thực tế dẫn đến:
1. **Rủi ro đứt hàng (Stockout):** Ở các SKU bán chạy hoặc biến động mạnh khi giao trễ (`Late_delivery_risk = 1`).
2. **Đọng vốn lưu động (Overstock):** Ở các SKU bán chậm hoặc nhu cầu ổn định, làm tăng chi phí lưu kho.
3. **Thiếu công cụ mô phỏng:** Quản lý chưa thử nghiệm được kịch bản thay đổi Service Level hoặc Lead Time trước khi đặt hàng.

## 3. Mục tiêu (Objectives)
1. **Excel:** Làm sạch dữ liệu, EDA sơ bộ và phân loại 118 SKU theo ma trận **ABC–XYZ**.
2. **Python:** Xây dựng mô hình dự báo nhu cầu (Baseline vs. nâng cao) theo chuỗi thời gian.
3. **Python:** Tính Dynamic Safety Stock & ROP có tính sai số dự báo + biến động lead time; chạy *backtesting* so sánh trước/sau.
4. **Power BI:** Dựng Control Tower (Star Schema) kèm thanh trượt **What-if**.

## 4. KPI Tree
- **Demand Planning:** WAPE, Forecast Bias, RMSE
- **Service Performance:** On-Time Delivery (OTD), Lead Time Variance (`real - scheduled`), Cycle Service Level (CSL), Fill Rate
- **Inventory & Financial Impact:** Inventory Value, Days of Supply (DOS), Holding Cost, Total Relevant Inventory Cost
