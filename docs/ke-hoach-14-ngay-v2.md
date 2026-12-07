# Kế hoạch nghiên cứu 14 ngày bản v2

Đồ án NT230, nhóm R15. Nhóm đánh giá độ bền của bộ phát hiện chuỗi API trước lỗi ghi nhận sự kiện và minh họa Deep Q-Learning (DQN) trên một tác vụ giả lập có hành động rời rạc. Tiến độ thực tế, quyết định và bằng chứng được ghi trong [nhật ký nghiên cứu](nhat-ky-nghien-cuu.md).

## Phương pháp và phạm vi

| Nội dung | GAME-RL | Phạm vi đồ án |
| --- | --- | --- |
| Thuật toán | PPO cập nhật chính sách từ dữ liệu thu được trong quá trình tương tác. | DQN ước lượng giá trị hành động bằng Bellman target, replay buffer và target network theo yêu cầu môn học. |
| Biểu diễn hành động | Chính sách tự hồi quy mô hình hóa sự phụ thuộc giữa các thành phần của hành động. | Trong tác vụ giả lập, nhóm so sánh đầu ra Q điều kiện hóa với đầu ra Q độc lập cho hai thành phần hành động. Ví dụ là chọn hướng và độ dài bước trong một lưới. |
| Đánh giá | Đọc thiết kế thí nghiệm và giới hạn của bài báo để làm nền lý thuyết. | Đánh giá RF và GRU trên chuỗi gốc và trên các kịch bản lỗi log định trước. Đánh giá DQN bằng mức hoàn thành tác vụ, số bước và độ ổn định qua các seed. |

Tập đánh giá của từng thí nghiệm được khóa trước khi chạy so sánh. TV2 xác nhận nguồn, quyền sử dụng, định nghĩa nhãn, cách chia tập và giới hạn của các trường đặc trưng. Bộ đếm và báo cáo validation hiện có được mô tả trong [data card TV2](../tv2/data_card.md).

## Công việc theo ngày

TV1 phụ trách lý thuyết, báo cáo và slide trong cả 14 ngày. TV2 phụ trách giai đoạn ngày 1–5, TV3 phụ trách ngày 6–10 và TV4 phụ trách ngày 11–14. Nhóm cập nhật tiến độ, issue và bằng chứng sau mỗi buổi làm việc.

| Ngày | TV1 | Việc thực nghiệm và đầu ra dự kiến |
| --- | --- | --- |
| 1 | Đọc GAME-RL và chốt câu hỏi nghiên cứu. | **TV2** kiểm kê nguồn, phiên bản và số lượng mẫu theo nhãn. |
| 2 | Lập dàn ý và bảng so sánh với bài báo. | **TV2** kiểm tra trùng mẫu và chốt tập train, validation, test cho bộ phát hiện. |
| 3 | Viết phần khác biệt giữa PPO và DQN. | **TV2** kiểm tra định dạng chuỗi và tiền xử lý. Ước lượng tham số chuẩn hóa từ train. |
| 4 | Viết mô tả tác vụ DQN giả lập và chỉ số đánh giá. | **TV2** chạy smoke test cho dữ liệu và tác vụ giả lập. Ghi kết quả cùng cấu hình. |
| 5 | Chốt bản nháp phương pháp và bố cục slide. | **TV2** tóm tắt RF và GRU trên validation rồi bàn giao G1. |
| 6 | Hoàn thành bản thảo lý thuyết đầu tiên. | **TV3** chạy lại smoke test, triển khai DQN và kiểm tra cập nhật Q trên tác vụ giả lập. |
| 7 | Chuẩn bị slide giữa kỳ. | **TV3** thực hiện lượt huấn luyện ngắn và ghi loss, kết quả tập thử, seed và cấu hình. |
| 8 | Viết giả định và giới hạn của mô phỏng. | **TV3** xác nhận khả năng lưu, tải lại checkpoint và tiếp tục huấn luyện. |
| 9 | Tích hợp kết quả sơ bộ có log đối chiếu. | **TV3** chạy nhiều seed và đối chiếu hai cách biểu diễn đầu ra Q trên cùng tác vụ. |
| 10 | Cập nhật slide và nhãn cho số liệu sơ bộ. | **TV3** lưu đường hội tụ, checkpoint, cấu hình và các lần chạy lỗi. Bàn giao G2. |
| 11 | Soạn phần thực nghiệm của báo cáo. | **TV4** đánh giá bộ phát hiện trên tập test đã khóa. Báo cáo macro-F1, recall, FPR và ma trận nhầm lẫn. |
| 12 | Viết cách đọc bảng kết quả và giới hạn. | **TV4** phân tích lỗi và chạy ablation, mỗi lần thay một yếu tố. Đối chiếu RF và GRU trên cùng kịch bản lỗi log. |
| 13 | Tích hợp bảng, đồ thị và ghi chú thực nghiệm. | **TV4** chạy lại một cấu hình đã chốt từ môi trường sạch, ghi sai lệch nếu có và bàn giao G3. |
| 14 | Rà lại báo cáo, slide và demo. | **TV1 và TV4** đối chiếu số liệu với log, đóng gói và chốt G4. |

## Mốc bàn giao

| Mốc | Người giao → người nhận | Điều kiện hoàn thành |
| --- | --- | --- |
| G1 · Ngày 5 | TV2 → TV3 | Data card, danh sách chia tập, báo cáo RF/GRU, kết quả smoke test và ghi chú bàn giao. |
| G2 · Ngày 10 | TV3 → TV4 | Checkpoint và đường hội tụ DQN trên tác vụ giả lập. Có cấu hình, seed, log và ghi chú lỗi. |
| G3 · Ngày 13 | TV4 → TV1 | Bảng đánh giá, ablation, phân tích lỗi và log chạy lại từ môi trường sạch. |
| G4 · Ngày 14 | TV1 và TV4 → giảng viên | Báo cáo, slide, demo, mã nguồn và bảng kế hoạch. |

## Hồ sơ tái lập

Với mỗi lần chạy, lưu commit, phiên bản dữ liệu, tập sử dụng, cấu hình, seed, log và đường dẫn tới kết quả. Ghi số lượt chạy và cách tổng hợp nếu báo cáo trung bình hoặc khoảng tin cậy. Báo cáo cuối có mục riêng giải thích lựa chọn DQN và so sánh với PPO ở mức phương pháp.
