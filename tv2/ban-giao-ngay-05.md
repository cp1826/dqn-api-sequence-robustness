# Bàn giao TV2 cuối ngày 5

Mốc G1 của [kế hoạch 14 ngày](../docs/ke-hoach-14-ngay-v2.md). Hồ sơ này ghi nhận tình trạng dữ liệu và hai bộ phát hiện ngoại tuyến khi TV2 bàn giao cho TV3.

| Hạng mục | Kết quả đã ghi nhận | Bằng chứng |
| --- | --- | --- |
| Chia tập | 15.000 mẫu duy nhất, gồm 8.000 train, 2.000 validation và 5.000 test tháng 5. Tập validation gồm 789 mẫu lành tính và 1.211 mẫu mã độc. | [Bảng kiểm tra](day1_verify.txt) · [Mã chia tập](day1_split.py) |
| Tiền xử lý | Thống kê chuẩn hóa được ước lượng từ 1.319.865 dòng thực của tập train. Báo cáo lưu mã băm của manifest. | [Báo cáo tiền xử lý](audit.json) · [Mã tiền xử lý](day2_preprocess.py) |
| Random Forest | Accuracy 94,50%, recall mã độc 96,61% và FPR 8,75% trên validation. Báo cáo xác nhận đã kiểm tra việc nạp lại checkpoint. | [Báo cáo RF](rf_val_report.json) · [Mã RF](day3_train_rf.py) |
| GRU | Accuracy 90,35%, recall mã độc 91,82% và FPR 11,91% trên cùng tập validation. Báo cáo xác nhận đã kiểm tra việc nạp lại checkpoint. | [Báo cáo GRU](gru_val_report.json) · [Mã GRU](day4_train_gru.py) |

Hai báo cáo validation dùng cùng manifest và scaler. Tập 5.000 mẫu tháng 5 dành cho đánh giá theo thời gian. Kết quả hiện có được ghi theo tập validation tháng 4.

TV3 có thể đối chiếu phiên bản dữ liệu, cấu hình và số liệu đầu vào qua [data card](data_card.md). Nhóm cần ghi log riêng khi chạy thử hoặc thu kết quả mới.
