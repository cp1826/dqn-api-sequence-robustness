# Nhật ký nghiên cứu 14 ngày

Đồ án NT230, nhóm R15. Nhật ký ghi các quyết định về dữ liệu, tiến độ triển khai và bằng chứng cho từng kết quả. TV1 phụ trách lý thuyết, báo cáo và slide xuyên suốt. TV2, TV3 và TV4 lần lượt phụ trách nền tảng, huấn luyện DQN trên tác vụ mô phỏng và đánh giá. Phạm vi thí nghiệm và nguồn dữ liệu được ghi trong [README](../README.md).

## Ghi nhận ban đầu

| Nội dung | Ghi nhận | Việc tiếp theo |
| --- | --- | --- |
| Nguồn dữ liệu và phạm vi | README đã ghi nguồn Loghub HDFS_v1 để kiểm tra pipeline trên log Hadoop có nhãn, cùng phạm vi của chuỗi sự kiện mô phỏng. [Commit README](https://github.com/cp1826/dqn-api-sequence-robustness/commit/3b27369481d27813afe0752a6d15a140edbd14e0) | TV2 xác nhận nguồn dùng cho từng thí nghiệm và ghi phiên bản, quyền sử dụng cùng định nghĩa nhãn. |
| Số lượng mẫu | Mục Xử lý Dataset từng ghi 4.500 ở bảng lấy mẫu và 15.000 ở bảng chia tập. Manifest và báo cáo tiền xử lý xác nhận 15.000 mẫu dùng trong thí nghiệm bộ phát hiện. | Đồng bộ con số và phân bố theo tập trong báo cáo. [Data card TV2](../tv2/data_card.md) |

## Tiến độ đã đối chiếu đến ngày 5

Đối chiếu tệp dự án ngày 08/12/2026 theo [kế hoạch v2](ke-hoach-14-ngay-v2.md).

| Mốc | Bằng chứng hiện có | Kết quả ghi nhận |
| --- | --- | --- |
| Ngày 1 · TV2 | [Mã chia tập](../tv2/day1_split.py) và [bảng kiểm tra](../tv2/day1_verify.txt) | 15.000 mẫu trong manifest, gồm 8.000 train, 2.000 validation và 5.000 test theo thời gian. |
| Ngày 2 · TV2 | [Mã tiền xử lý](../tv2/day2_preprocess.py) và [báo cáo tiền xử lý](../tv2/audit.json) | Tham số chuẩn hóa được tính từ tập train. Mã SHA-256 của manifest khớp với báo cáo tiền xử lý và hai báo cáo validation. |
| Ngày 3 · TV2 | [Mã Random Forest](../tv2/day3_train_rf.py) và [báo cáo validation](../tv2/rf_val_report.json) | Accuracy 94,50%, recall mã độc 96,61% và tỷ lệ báo động giả 8,75% trên 2.000 mẫu validation. |
| Ngày 4 · TV2 | [Mã GRU](../tv2/day4_train_gru.py) và [báo cáo validation](../tv2/gru_val_report.json) | Accuracy 90,35%, recall mã độc 91,82% và tỷ lệ báo động giả 11,91% trên cùng tập validation. |
| Ngày 5 · TV2 | [Data card](../tv2/data_card.md) và [hồ sơ bàn giao G1](../tv2/ban-giao-ngay-05.md) | Đã có hồ sơ dữ liệu và hai báo cáo validation. Báo cáo của cả hai bộ phát hiện xác nhận đã kiểm tra việc nạp lại checkpoint. Kết quả trên tập test tháng 5 còn chờ đánh giá. |

## Công việc dự kiến theo ngày

Sau mỗi ngày, ghi kết quả thực tế vào mục Nhật ký theo ngày và gắn link issue, commit hoặc tệp kết quả liên quan.

| Ngày | TV1 · Lý thuyết và báo cáo | Việc thực nghiệm và đầu ra dự kiến |
| --- | --- | --- |
| 1 | Đọc GAME-RL và phác thảo câu hỏi nghiên cứu. | **TV2** kiểm kê nguồn, phiên bản, điều khoản sử dụng và nhãn. Lập bảng đối chiếu số mẫu. |
| 2 | Chốt dàn ý và mô tả đối tượng nghiên cứu ở mức khái niệm. | **TV2** chốt đơn vị chuỗi, quy tắc chia tập và cách phát hiện trùng ID. Ghi vào data card. |
| 3 | Viết phần Q-learning và giải thích vai trò của replay buffer, target network. | **TV2** chuẩn hóa lược đồ chuỗi sự kiện và kiểm tra tiền xử lý trên dữ liệu nhỏ. |
| 4 | Phác sơ đồ pipeline và cách đọc các chỉ số. | **TV2** kiểm tra môi trường mô phỏng bằng dữ liệu nhỏ. Ghi điều kiện chạy, seed và kết quả smoke test. |
| 5 | Hoàn thiện bản nháp phương pháp và bố cục slide. | **TV2** lưu kết quả mô hình đối chứng, cấu hình và log. Bàn giao G1 cho TV3. |
| 6 | Hoàn thành bản thảo lý thuyết đầu tiên. | **TV3** chạy lại kiểm tra từ G1 và thiết lập DQN cho tác vụ mô phỏng. |
| 7 | Chuẩn bị slide giữa kỳ và đánh dấu kết quả sơ bộ. | **TV3** chạy một lượt ngắn. Ghi cấu hình, seed, log và lỗi nếu có. |
| 8 | Bổ sung giả định và giới hạn của mô phỏng. | **TV3** kiểm tra lưu và tải checkpoint. Ghi lại cấu hình dùng cho lượt chạy chính. |
| 9 | Cập nhật diễn giải kết quả sơ bộ. | **TV3** chạy các seed đã chốt, vẽ đường hội tụ và ghi các lượt thất bại. |
| 10 | Cập nhật slide bằng số liệu có log đi kèm. | **TV3** chốt cấu hình, checkpoint và kết quả sơ bộ. Bàn giao G2 cho TV4. |
| 11 | Soạn phần thực nghiệm của báo cáo. | **TV4** chạy đánh giá trên tập test đã khóa. Tổng hợp macro-F1, recall, tỷ lệ báo động giả và ma trận nhầm lẫn. |
| 12 | Viết phần giới hạn và cách đọc bảng kết quả. | **TV4** chạy ablation phù hợp với câu hỏi nghiên cứu, phân tích lỗi và so sánh độ ổn định giữa các mô hình đối chứng trên cùng tập test. |
| 13 | Tích hợp bảng, biểu đồ và ghi chú thực nghiệm. | **TV4** chạy lại một cấu hình đã chốt từ môi trường sạch. Bàn giao G3 cho TV1. |
| 14 | Rà báo cáo, slide và demo. | **TV1 và TV4** đối chiếu số liệu với log, đóng gói mã, cấu hình và hồ sơ nộp. Chốt G4. |

## Mốc bàn giao

| Mốc | Người giao → Người nhận | Bằng chứng cần ghi | Trạng thái |
| --- | --- | --- | --- |
| G1 · Cuối ngày 5 | TV2 → TV3 | Data card, danh sách mẫu theo tập, cấu hình, kết quả smoke test, mô hình đối chứng và ghi chú bàn giao. | Đã ghi nhận phần dữ liệu và bộ phát hiện. Chi tiết bằng chứng có trong [hồ sơ bàn giao](../tv2/ban-giao-ngay-05.md). |
| G2 · Cuối ngày 10 | TV3 → TV4 | Checkpoint DQN trên mô phỏng, cấu hình, seed, log, đường hội tụ và ghi chú về những lần chạy lỗi. | Dự kiến |
| G3 · Cuối ngày 13 | TV4 → TV1 | Bảng đánh giá và ablation, phân tích lỗi, log chạy lại từ môi trường sạch và mô tả thực nghiệm. | Dự kiến |
| G4 · Ngày 14 | TV1 và TV4 → Giảng viên | Báo cáo, slide, gói mã nguồn và bảng kế hoạch. | Dự kiến |

## Nhật ký theo ngày

| Ngày | Người phụ trách | Ghi nhận |
| --- | --- | --- |
| 6 | TV3 | Đã có phần triển khai ban đầu của DQN. Xem [ghi nhận ngày 6](tv3/ngay-06.md) để đối chiếu bằng chứng và việc cần xác nhận. |

Sao chép mẫu sau khi cập nhật. Dùng số ngày theo kế hoạch và ngày thực tế để nhóm dễ đối chiếu khi lịch thay đổi.

~~~markdown
### Ngày [số] · [ngày/tháng/năm] · [TV]

- Việc đã làm
- Quyết định và lý do
- Kết quả hoặc vướng mắc
- Bằng chứng (issue, commit, log hoặc tệp kết quả)
- Bước tiếp theo và người phụ trách

Nếu có thí nghiệm, ghi thêm phiên bản dữ liệu và tập sử dụng, cấu hình, seed,
chỉ số và đường dẫn tới kết quả lần chạy.
~~~
