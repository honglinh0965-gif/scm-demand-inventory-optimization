# Hướng dẫn dữ liệu (Data Guide)

- **Dataset:** DataCo Smart Supply Chain for Big Data Analysis
- **File gốc:** `DataCoSupplyChainDataset.csv` (180.519 dòng | 01/01/2015 – 31/01/2018 | 65.752 đơn | 118 SKU | 50 ngành hàng)
- **Lưu ý:** File gốc không đẩy lên GitHub (đã chặn trong `.gitignore`). Để tái lập, tải từ Kaggle và đặt vào `data/raw/DataCoSupplyChainDataset.csv`.

## Các cột chính được sử dụng
| Tên cột gốc | Ý nghĩa nghiệp vụ |
| :--- | :--- |
| `order date (DateOrders)` | Ngày đặt hàng (trục thời gian dự báo) |
| `Order Id` | Mã đơn hàng duy nhất |
| `Product Card Id` / `Product Name` | Mã và tên SKU |
| `Category Name` | Nhóm ngành hàng |
| `Order Item Quantity` | Số lượng đặt mua (nhu cầu) |
| `Sales` / `Order Item Total` | Doanh thu dòng hàng (phân loại ABC) |
| `Days for shipping (real)` | Lead Time giao hàng thực tế |
| `Days for shipment (scheduled)` | Lead Time dự kiến theo cam kết |
| `Late_delivery_risk` | Cờ trễ hạn (`1` = trễ, `0` = đúng hạn) |
| `Market` / `Order Region` | Khu vực thị trường |
