# Nhật ký giả định (Assumptions Log)

Bộ dữ liệu **DataCo** không có sẵn giá vốn, chi phí lưu kho hay chi phí đặt hàng thực tế. Các tham số dưới đây được thiết lập minh bạch và sẽ kiểm tra độ nhạy bằng **What-if Simulator** trên Power BI.

| Tham số | Giá trị giả định | Ghi chú áp dụng |
| :--- | :--- | :--- |
| **COGS Rate** | `70%` × `Sales` | Quy đổi giá trị tồn kho về giá vốn |
| **Holding Cost Rate** | `20% – 25%` / năm (mặc định `22%`) | Bao gồm chi phí vốn, kho bãi, bảo hiểm, rủi ro hư hỏng |
| **Ordering Cost (S)** | Cố định theo mỗi lần đặt | Cấu hình thành tham số trong Python ở Tuần 4 |
| **Lead Time (L)** | Lấy từ `Days for shipping (real)` | Dùng trung bình và độ lệch chuẩn thực tế |
| **Target CSL (theo ABC–XYZ)** | AX/AY: `95%–98%` · BX/BY: `92%–95%` · CZ: `85%–90%` | Ưu tiên vốn cho nhóm doanh thu cao / nhu cầu ổn định |
| **Baseline Policy** | Tồn kho an toàn cố định (rule-of-thumb) | Làm mốc đối chứng trước/sau khi chạy backtesting |
