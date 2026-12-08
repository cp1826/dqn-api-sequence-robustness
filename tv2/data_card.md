# TV2 · Data card cho bộ phát hiện

Phần TV2 chuẩn bị dữ liệu và đánh giá hai bộ phát hiện ngoại tuyến, Random Forest (RF) và GRU. [Nhật ký nghiên cứu của nhóm](../docs/nhat-ky-nghien-cuu.md).

[Hồ sơ bàn giao TV2 cuối ngày 5](ban-giao-ngay-05.md).

## Dữ liệu và cách chia

Nguồn là bộ đặc trưng chuỗi API được mô tả bởi Zhang, Qi và Wang. Mỗi trace là một chuỗi vector 102 chiều đã qua feature hashing. Nhãn `0` là lành tính và `1` là mã độc. Tái lập thí nghiệm cần bản dữ liệu mà tác giả cấp quyền sử dụng. [Bài báo về dữ liệu và biểu diễn đặc trưng](https://arxiv.org/abs/1907.07352).

| Tập | Đợt thu thập | Lành tính | Mã độc | Tổng |
| --- | --- | ---: | ---: | ---: |
| `detector_train` | Tháng 4/2017 | 3.154 | 4.846 | 8.000 |
| `detector_val` | Tháng 4/2017 | 789 | 1.211 | 2.000 |
| `detector_test_may` | Tháng 5/2017 | 2.500 | 2.500 | 5.000 |

Tổng **15.000 mẫu** được xác nhận qua bảng kiểm tra và báo cáo tiền xử lý. Danh sách chia tập được tạo với seed `0`. Tiền xử lý giữ tối đa 200 dòng đầu, ước lượng tham số chuẩn hóa trên các dòng thực của tập train rồi đệm 0 ở cuối. Chiều dài sau khi cắt được lưu để bỏ qua phần đệm khi huấn luyện. Nguồn nhãn hiện có phục vụ phân tích theo hai lớp. Phân tích theo họ mã độc cần bảng ánh xạ đã xác minh. [Bảng kiểm tra chia tập](day1_verify.txt) · [Báo cáo tiền xử lý](audit.json).

## Kết quả validation

| Mô hình | Accuracy | Recall mã độc | FPR | ROC-AUC |
| --- | ---: | ---: | ---: | ---: |
| RF | 94,50% | 96,61% | 8,75% | 0,9889 |
| GRU | 90,35% | 91,82% | 11,91% | 0,9625 |

Cả hai báo cáo sử dụng cùng 2.000 mẫu validation tháng 4 và cùng manifest. Tập 5.000 mẫu tháng 5 dành cho đánh giá theo thời gian. [Báo cáo RF](rf_val_report.json) · [Báo cáo GRU](gru_val_report.json).

## Mã nguồn

- Ngày 1 và 2 tạo danh sách chia tập rồi tiền xử lý. [Chia tập](day1_split.py) · [Tiền xử lý](day2_preprocess.py).
- Ngày 3 và 4 huấn luyện và đánh giá bộ phát hiện trên validation. [Random Forest](day3_train_rf.py) · [GRU](day4_train_gru.py).
- Các phiên bản thư viện được ghi trong [requirements.txt](requirements.txt). Chạy từ thư mục `tv2/` với dữ liệu đầu vào tại đường dẫn tương đối mà mã nguồn sử dụng.
