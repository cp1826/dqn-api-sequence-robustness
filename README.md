# dqn-api-sequence-robustness

[Kế hoạch nghiên cứu 14 ngày bản v2](docs/ke-hoach-14-ngay-v2.md)

Đồ án NT230, nhóm R15. Nhóm đánh giá độ bền của bộ phát hiện dựa trên chuỗi API bằng dữ liệu mô phỏng. Câu hỏi chính là độ chính xác và tỷ lệ báo động giả thay đổi thế nào khi nhật ký bị mất sự kiện, lặp sự kiện hoặc bị cắt ngắn. Phần DQN minh họa học tăng cường trên chuỗi sự kiện giả lập.

[Nhật ký nghiên cứu 14 ngày](docs/nhat-ky-nghien-cuu.md) · [Mã nguồn và kết quả TV2](tv2/data_card.md)

## Nguồn dữ liệu

| Nguồn | Mục đích |
| --- | --- |
| **Loghub HDFS_v1** | Nhật ký Hadoop có nhãn bình thường hoặc bất thường. Dùng để kiểm tra pipeline phân nhóm sự kiện, chia tập và tính chỉ số phát hiện. Kết luận trên nguồn này giới hạn ở nhật ký vận hành Hadoop. [Tải HDFS_v1.zip từ Zenodo](https://zenodo.org/records/8196385/files/HDFS_v1.zip?download=1) · [Mô tả bộ dữ liệu](https://github.com/logpai/loghub/tree/master/HDFS#hdfs_v1) |
| **Chuỗi sự kiện mô phỏng** | Dữ liệu do nhóm tạo, dùng token giả lập và nhãn theo quy tắc sinh. Lưu mã chuỗi, nhãn, phiên bản bộ sinh và seed để có thể tạo lại đúng tập dữ liệu. |
| **Zhang, Qi và Wang** | Nguồn tham khảo cho biểu diễn chuỗi đặc trưng API. Google Doc của nhóm mô tả bản dữ liệu gồm các vector 102 chiều từ hai đợt thu thập. Nhóm cần xác minh nguồn gói đang có, phiên bản và quyền sử dụng trước khi ghi nhận kết quả. [Bài báo về biểu diễn chuỗi API](https://arxiv.org/abs/1907.07352) |

**Quy mô đã xác nhận cho bộ phát hiện.** Manifest thực tế gồm 15.000 mẫu, chia thành 8.000 train, 2.000 validation và 5.000 test theo thời gian. Xem phân bố nhãn và bằng chứng trong [data card TV2](tv2/data_card.md).

## Phương án đánh giá

1. Khóa tập train, validation và test theo ID chuỗi. Với HDFS_v1, gom theo ID khối trước khi chia để mọi sự kiện của cùng một khối nằm trong cùng một tập. Chỉ ước lượng tham số tiền xử lý từ tập train.
2. Dùng Random Forest và GRU làm mô hình đối chứng. Đo trên dữ liệu gốc và trên các kịch bản lỗi ghi log được định trước. Giữ cùng tập test và cùng kịch bản cho mọi mô hình.
3. Báo cáo macro-F1, recall cho lớp bất thường, tỷ lệ báo động giả và ma trận nhầm lẫn. Ghi rõ số lượng mẫu của từng lớp và ngưỡng phân loại.
4. Với phần DQN trên dữ liệu mô phỏng, lưu đường hội tụ và cấu hình từng lần chạy. Ghi rõ giả định và các trường hợp mô phỏng cho kết quả khó diễn giải.

## Thông tin để tái lập

- Ghi nguồn, phiên bản, điều khoản sử dụng, định nghĩa nhãn, cách chia tập và giới hạn của mỗi nguồn dữ liệu.
- Lưu commit, cấu hình, seed và phiên bản dữ liệu kèm mỗi bảng hoặc biểu đồ.
- Lưu bảng chỉ số và biểu đồ tổng hợp trong kho. Giữ gói dữ liệu gốc trong bộ lưu trữ có quyền truy cập phù hợp.
