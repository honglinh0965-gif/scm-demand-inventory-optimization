# End-to-End Supply Chain: Demand Forecasting & Inventory Optimization

Đây là dự án cá nhân mình xây dựng luồng phân tích trọn gói từ đầu đến cuối trên bộ dữ liệu DataCo Smart Supply Chain (118 SKU, 65.752 đơn hàng trong 37 tháng), kết nối qua 3 công cụ: Excel, Python và Power BI.

## 1. Tài liệu và cấu trúc dự án
- Bài toán và KPI Tree: [docs/project_charter.md](docs/project_charter.md)
- Nhật ký giả định chi phí và CSL: [docs/assumptions.md](docs/assumptions.md)
- Hướng dẫn dữ liệu: [data/README.md](data/README.md)
- File phân tích Excel (Power Query, EDA, ABC-XYZ): excel/scm_eda_abc_xyz.xlsx
- Code Python (dự báo và tối ưu tồn kho): python/02_demand_forecasting.py, python/03_inventory_optimization.py
- Dashboard Power BI: powerbi/scm_control_tower.pbix

## 2. Kết quả chính (Backtesting 6 tháng kiểm thử)

Mình so sánh chính sách cũ Baseline (giữ tồn kho an toàn cố định 14 ngày) với chính sách đề xuất Proposed (tính Dynamic Safety Stock và phân tầng Target CSL theo ma trận ABC-XYZ):

| Chỉ số | Baseline (14 ngày cố định) | Proposed (Dynamic ABC-XYZ) | Chênh lệch |
| :--- | ---: | ---: | ---: |
| Tổng vốn tồn kho TB / tháng (USD) | $501,473 | $787,970 | +57.13% |
| Chi phí lưu kho 6 tháng (USD) | $55,162 | $86,677 | +57.13% |
| Tổng sản lượng thiếu hàng (Units) | 8,350 | 6,357 | -23.86% |
| Fill Rate (%) | 71.26% | 78.11% | +6.86 điểm % (+9.63%) |

### Các nhận xét chính
- Phân tầng ABC-XYZ: Chỉ có 9 SKU nhóm X nhưng đã đóng góp khoảng 88% tổng doanh thu (không có mã nào rơi vào nhóm AZ). Ngược lại, 64 SKU nhóm Z chiếm khoảng 54% số lượng mã nhưng chỉ tạo ra khoảng 8% doanh thu. Do đó, nguồn lực dự báo và tồn kho an toàn cần được dồn vào nhóm AX và BX thay vì dàn trải cho toàn bộ danh mục.
- Biến động nhu cầu kỳ kiểm thử: Từ tháng 9/2017 đến tháng 1/2018, sản lượng thực tế giảm mạnh khiến mô hình chuỗi thời gian cơ bản (ETS/SES) vẫn giữ mức dự báo cao, kéo sai số WAPE và Bias tăng lên. Điều này cho thấy trong thực tế không thể để mô hình chạy tự động hoàn toàn mà cần theo dõi Bias định kỳ và kết hợp thông tin thị trường.
- Đánh đổi giữa chi phí và dịch vụ: Chính sách Baseline nhìn có vẻ ít tốn vốn nhưng thực chất đang gánh mức thiếu hàng rất cao (Fill Rate chỉ đạt 71.26%). Mô hình đề xuất giúp giảm gần 24% lượng hàng thiếu (khoảng 1.993 sản phẩm). Ở trang What-if Simulator, người dùng có thể tự điều chỉnh hệ số nhân Safety Stock và tỷ lệ chi phí lưu kho để tìm điểm cân bằng phù hợp với ngân sách.

## 3. Xem trước Dashboard (Power BI Control Tower)

### Executive Overview
![Executive Overview](powerbi/screenshots/Executive%20Overview.png)

### Forecast Performance
![Forecast Performance](powerbi/screenshots/Forecast%20Performance.png)

### Inventory Action List
![Inventory Action List](powerbi/screenshots/Inventory%20Action%20List.png)

### What-if Simulator
![What-if Simulator](powerbi/screenshots/What-if%20Simulator.png)

## 4. Giả định chính
- Giá vốn hàng bán (COGS): 70% doanh thu
- Chi phí lưu kho hàng năm (Holding Cost Rate): 22% giá vốn / năm
- Chi phí đặt hàng (Ordering Cost): $50 / đơn hàng
- Mục tiêu mức phục vụ (Target CSL): phân tầng theo ma trận ABC-XYZ (AX: 98%, giảm dần đến CZ: 85%)

## 5. Tiến độ thực hiện
- [x] Tuần 1: Khởi tạo GitHub, kiểm tra dữ liệu DataCo, hoàn thành Project Charter, Data Guide và Assumptions.
- [x] Tuần 2: Làm sạch dữ liệu bằng Power Query, phân tích EDA và phân loại ABC-XYZ bằng Excel.
- [x] Tuần 3: Dự báo nhu cầu (MA3, Seasonal Naive, ETS/SES) bằng Python và đánh giá WAPE, Bias, RMSE.
- [x] Tuần 4: Tối ưu Dynamic Safety Stock, ROP, EOQ và chạy Backtesting 6 tháng bằng Python.
- [x] Tuần 5: Dựng Power BI Control Tower với mô hình Star Schema, DAX và What-if Simulator.
- [x] Tuần 6: Đối chiếu số liệu, chèn ảnh dashboard và hoàn thiện hồ sơ dự án.