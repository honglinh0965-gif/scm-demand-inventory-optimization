# End-to-End Supply Chain: Demand Forecasting & Inventory Optimization

Dự án cá nhân xây dựng luồng phân tích **End-to-End** trên bộ dữ liệu **DataCo Smart Supply Chain** (118 SKU, 65.752 đơn hàng, 37 tháng), kết nối **Excel → Python → Power BI**.

## 1. Tài liệu & Cấu trúc dự án
- Bài toán & KPI Tree: [docs/project_charter.md](docs/project_charter.md)
- Nhật ký giả định chi phí & CSL: [docs/assumptions.md](docs/assumptions.md)
- Hướng dẫn dữ liệu: [data/README.md](data/README.md)
- File phân tích Excel (Power Query, EDA, ABC–XYZ): `excel/scm_eda_abc_xyz.xlsx`
- Script Python (Forecasting & Inventory Optimization): `python/02_demand_forecasting.py`, `python/03_inventory_optimization.py`
- Dashboard Power BI: `powerbi/scm_control_tower.pbix`

## 2. Kết quả chính (Backtesting 6 tháng Test: Before vs. After)

So sánh chính sách cũ **Baseline (tồn kho an toàn cố định 14 ngày)** với chính sách mới **Proposed (Dynamic Safety Stock phân tầng Target CSL theo ABC–XYZ)**:

| Chỉ số | Baseline (14 ngày cố định) | Proposed (Dynamic ABC–XYZ) | Chênh lệch |
| :--- | ---: | ---: | ---: |
| **Tổng vốn tồn kho TB / tháng (USD)** | $501,473 | $787,970 | **+57.13%** |
| **Chi phí lưu kho 6 tháng (USD)** | $55,162 | $86,677 | **+57.13%** |
| **Tổng sản lượng thiếu hàng (Units)** | 8,350 | 6,357 | **-23.86%** |
| **Fill Rate (%)** | 71.26% | 78.11% | **+6.86 điểm %** *(+9.63%)* |

### Key Insights
- **Phân tầng ABC–XYZ:** Chỉ **9 SKU nhóm X** đã đóng góp ~**88%** tổng doanh thu (không có mã `AZ`), trong khi **64 SKU nhóm Z** chiếm ~54% số lượng mã nhưng chỉ tạo ra ~8% doanh thu — cho thấy nguồn lực dự báo và tồn kho an toàn cần tập trung mạnh vào nhóm `AX`/`BX`.
- **Biến động nhu cầu kỳ Test:** Từ `2017-09` đến `2018-01`, sản lượng thực tế giảm mạnh khiến mô hình chuỗi thời gian cơ bản (`ETS`/`SES`) giữ mức dự báo cao (kéo WAPE/Bias tăng). Đây là lý do thực tế cần kết hợp theo dõi Bias định kỳ và kịch bản mô phỏng thay vì tự động hóa hoàn toàn.
- **Đánh đổi Chi phí – Dịch vụ (Cost–Service Trade-off):** Chính sách Baseline trông ít tốn vốn vì đang chịu mức thiếu hàng cao (`Fill Rate` chỉ 71.26%). Mô hình đề xuất giúp giảm gần **24% lượng hàng thiếu** (~1,993 sản phẩm), đồng thời trang **What-if Simulator** cho phép điều chỉnh hệ số nhân Safety Stock và tỷ lệ chi phí lưu kho để tìm điểm cân bằng ngân sách phù hợp.

## 3. Xem trước Dashboard (Power BI Control Tower)

### Executive Overview
![Executive Overview](powerbi/screenshots/01_overview.png)

### Forecast Performance
![Forecast Performance](powerbi/screenshots/02_forecast.png)

### Inventory Action List
![Inventory Action List](powerbi/screenshots/03_action_list.png)

### What-if Simulator
![What-if Simulator](powerbi/screenshots/04_whatif.png)

## 4. Giả định chính
- Giá vốn hàng bán (`COGS`): **70%** doanh thu
- Chi phí lưu kho hàng năm (`Holding Cost Rate`): **22%** giá vốn / năm
- Chi phí đặt hàng (`Ordering Cost`): **$50** / đơn hàng
- Mục tiêu mức phục vụ (`Target CSL`): phân tầng theo ma trận **ABC–XYZ** (`AX`: 98% → `CZ`: 85%)

## 5. Tiến độ thực hiện
- [x] **Tuần 1:** Khởi tạo GitHub, kiểm tra DataCo, hoàn thành Project Charter, Data Guide & Assumptions.
- [x] **Tuần 2:** Làm sạch dữ liệu bằng Power Query, EDA & phân loại ABC–XYZ bằng Excel.
- [x] **Tuần 3:** Dự báo nhu cầu (MA3, Seasonal Naive, ETS/SES) bằng Python & đánh giá WAPE/Bias/RMSE.
- [x] **Tuần 4:** Tối ưu Dynamic Safety Stock, ROP, EOQ & Backtesting 6 tháng bằng Python.
- [x] **Tuần 5:** Dựng Power BI Control Tower (Star Schema, DAX & What-if Simulator).
- [x] **Tuần 6:** Đối chiếu số liệu, nhúng ảnh dashboard & đóng gói portfolio hoàn chỉnh.
