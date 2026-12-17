# Khảo sát tính năng nâng cao: Visual Try-On (U10) và Recommendation (U11)

- **Phụ trách:** Phan Hoàng Quân (bản do leader soạn ngày 17/12/2026 để bù hạn CP0; Quân đọc lại và nhận)
- **Trạng thái:** Recommendation **đã chốt** (16/12, hợp đồng D). Try-On: **đã chốt hướng B** (17/12, leader duyệt); các câu hỏi T1–T4 ở mục 2.3 chốt khi bắt đầu U10 (CP4, 21/12)
- **Liên quan:** [module-contracts.md](design/module-contracts.md) (D, U10), `POST /try-on` và `GET /recommendations` trong [openapi.yaml](api/openapi.yaml), VisualTryOnPanel trong [component-tree.md](design/component-tree.md), TC-U10, TC-U11 trong [test-cases.md](design/test-cases.md)

## 1. Ràng buộc chung

| Ràng buộc | Nguồn | Ảnh hưởng |
|---|---|---|
| Try-On trả ảnh preview trong ≤ 10 giây | NFR 3.5 (hiệu năng) | Loại phương án cần nhiều thời gian xử lý |
| Ảnh người dùng chỉ dùng để tạo preview, không lưu, không chia sẻ khi chưa đồng ý | NFR 3.5 (bảo mật) | Xử lý trong bộ nhớ; hạn chế gửi ảnh sang bên thứ ba |
| Gợi ý hiển thị trong ≤ 2 giây | NFR 3.5 (hiệu năng) | Truy vấn đơn giản, có index |
| Chạy trong Docker trên máy cá nhân và máy chủ deploy, không có GPU | ADR 001, CP5 | Phương án phải chạy được trên CPU |
| Một người làm, khoảng 1 ngày cho mỗi tính năng (CP4) | plan.md | Ưu tiên phương án ít rủi ro, dùng thư viện có sẵn |
| Backend Python 3.12 + FastAPI, API đã chốt ở CP1 | ADR 001, openapi.yaml | Thư viện xử lý ảnh Python dùng trực tiếp được trong backend |

## 2. Visual Try-On (U10)

### 2.1. Các phương án

| | A. Ghép ảnh 2D thủ công | B. Ghép ảnh 2D tự động theo dáng người | C. Mô hình AI sinh ảnh thử đồ | D. Dịch vụ try-on bên thứ ba |
|---|---|---|---|---|
| Cách làm | Người dùng tự kéo, phóng to, xoay ảnh áo lên ảnh của mình; server chỉ ghép theo toạ độ gửi lên | Server tìm điểm vai, hông trên ảnh người (pose estimation), co giãn và đặt ảnh áo nền trong suốt vào đúng vị trí, ghép bằng Pillow | Mô hình khuếch tán (diffusion) chuyên cho virtual try-on, ví dụ các mô hình mã nguồn mở IDM-VTON, OOTDiffusion | Gửi ảnh người và ảnh sản phẩm tới API của nhà cung cấp, nhận ảnh kết quả |
| Độ chân thực | Thấp, phụ thuộc người dùng | Trung bình: áo đặt đúng vị trí và cỡ, không theo nếp gấp cơ thể | Cao | Cao |
| Thời gian | < 1 giây | Khoảng 1–2 giây trên CPU (ước lượng, đo lại khi làm) | Cần GPU mạnh; trên CPU không đạt 10 giây | Phụ thuộc mạng và nhà cung cấp |
| Quyền riêng tư (NFR) | Đạt | Đạt: xử lý trong bộ nhớ server | Đạt nếu tự chạy mô hình | **Không đạt** nếu không có màn hình xin đồng ý: ảnh rời khỏi hệ thống |
| Chi phí | Không | Không (thư viện mã nguồn mở) | Máy có GPU | Trả theo lượt hoặc gói |
| Khớp API `POST /try-on` | Phải thêm toạ độ vào request (đổi API) | Khớp, không đổi API | Khớp | Khớp |
| Rủi ro cho CP4 | Thấp | Trung bình | Rất cao | Trung bình: đăng ký, khoá API, giới hạn lượt |

Kết luận: C và D không đáp ứng ràng buộc (không có GPU; quyền riêng tư và chi phí). A đơn giản nhất nhưng phải đổi API sau design freeze và trải nghiệm kém.

### 2.2. Đã chốt: phương án B, có đường lui (17/12/2026)

Luồng xử lý trong `POST /try-on` (`backend/app/services/try_on_service.py`):

1. Kiểm tra file: chỉ `.jpg`, `.png`, ≤ 5 MB; mở bằng Pillow để chắc là ảnh thật (`INVALID_IMAGE`, `IMAGE_TOO_LARGE`).
2. Ghi `try_on_session` trạng thái `PROCESSING`.
3. Đọc ảnh vào bộ nhớ (`io.BytesIO`), thu cạnh dài về khoảng 1024 px để xử lý nhanh.
4. Tìm điểm vai trái, vai phải, hông bằng **MediaPipe Pose** (chạy trên CPU).
5. Lấy ảnh áo nền trong suốt của sản phẩm (màu đang chọn), co giãn theo khoảng cách hai vai, xoay theo độ nghiêng vai, đặt sao cho cổ áo nằm giữa hai vai.
6. Ghép bằng Pillow (`Image.alpha_composite`), xuất PNG, trả data URL base64. Đổi session thành `COMPLETED`.
7. Toàn bộ bước 3–6 chạy trong thread với hạn 10 giây; quá hạn thì trả 504 `TRYON_TIMEOUT`, lỗi khác thì trả 502 `TRYON_FAILED`, và session ghi `FAILED`.

**Đường lui:** không tìm được dáng người (ảnh không có người, chụp nghiêng, bị che) thì không đoán mò mà trả 400 `INVALID_IMAGE` với thông báo "Hãy dùng ảnh chụp thẳng, thấy rõ vai". Nếu MediaPipe không cài được trong Docker, đặt áo theo tỉ lệ cố định ở giữa nửa trên ảnh. Kết quả kém hơn nhưng vẫn đạt API và thời gian.

Đảm bảo không lưu ảnh (TC-U10-04):
- Không ghi file ra đĩa, kể cả thư mục tạm: mọi thứ nằm trong `BytesIO`.
- Không log nội dung ảnh hay data URL; log chỉ ghi `session_id`, `product_id`, thời gian xử lý, trạng thái.
- Response có header `Cache-Control: no-store`.
- Biến ảnh bị bỏ ngay sau khi trả response (không giữ trong cache hay biến toàn cục).

### 2.3. Câu hỏi phải chốt ở CP4

| # | Câu hỏi | Đề xuất | Người liên quan |
|---|---|---|---|
| T1 | Ảnh áo nền trong suốt lấy từ đâu? | Staff tải thêm một ảnh PNG nền trong suốt cho mỗi màu khi tạo sản phẩm; lưu trong mảng `images` hiện có (thêm khoá `tryOn`), không đổi bảng | Trần Ngọc Tuấn (A1) |
| T2 | Danh mục nào được thử? | Chỉ áo (áo thun, sơ mi, áo khoác). Sản phẩm không có ảnh `tryOn` thì ẩn nút "Thử đồ ảo" | Trần Ngọc Tuấn, Phan Hoàng Quân |
| T3 | Giới hạn số lần gọi (429) | 10 lần mỗi phút cho mỗi cookie `vid` hoặc user | Trần Quốc Tuấn (rate limit CP4) |
| T4 | Thư viện cụ thể | `mediapipe` và `pillow`, thêm vào `requirements.txt` khi bắt đầu U10; thử cài trong Docker image `python:3.12-slim` ngay từ đầu CP4 để có thời gian chuyển sang đường lui | Phan Hoàng Quân |

## 3. Recommendation (U11)

### 3.1. Các phương án

| | A. Chấm điểm theo danh mục (rule-based) | B. Content-based theo thuộc tính | C. Collaborative filtering | D. Thư viện hoặc dịch vụ ML |
|---|---|---|---|---|
| Cách làm | Cộng trọng số hoạt động (xem, thêm giỏ, mua) theo danh mục, gợi ý sản phẩm cùng danh mục điểm cao | So khớp thuộc tính sản phẩm (danh mục, màu, giá, chất liệu) với sản phẩm đã tương tác | Gợi ý theo người dùng có hành vi giống nhau | Huấn luyện mô hình gợi ý (ví dụ ma trận phân rã) |
| Dữ liệu cần | Ít, dùng ngay với dữ liệu demo | Thuộc tính sản phẩm đầy đủ | Nhiều người dùng và tương tác | Nhiều; cần huấn luyện lại định kỳ |
| Khách mới (cold start) | Fallback bán chạy | Fallback bán chạy | Không gợi ý được | Không gợi ý được |
| Thời gian phản hồi | 1–2 câu SQL có index | Tính khoảng cách, cần cache | Cần tính trước | Cần dịch vụ riêng |
| Giải thích được khi demo | Rõ ràng | Khá rõ | Khó | Khó |
| Công sức | Thấp | Trung bình | Cao | Cao |

### 3.2. Đã chốt: phương án A (16/12/2026)

Công thức đầy đủ ở [module-contracts.md, mục D](design/module-contracts.md):
- Hoạt động 90 ngày, trọng số `VIEW` 1, `ADD_TO_CART` 3, `PURCHASE` 5, cộng theo danh mục.
- Chỉ gợi ý sản phẩm `ACTIVE` còn hàng, bỏ sản phẩm đã mua và sản phẩm đang xem.
- Không có hoạt động thì trả sản phẩm bán chạy 30 ngày (`BEST_SELLERS`), chưa có lượt mua thì trả sản phẩm mới nhất.
- Guest được nhận diện bằng cookie `vid`.

Đảm bảo ≤ 2 giây (TC-U11-05): dùng các index `(user_id, created_at)`, `(visitor_id, created_at)`, `(activity_type, created_at, product_id)` của bảng `customer_activity`; đo bằng dữ liệu giả ≥ 10.000 dòng hoạt động (xem [test-plan.md](test-plan.md), mục 5).

Hướng mở rộng (ghi vào Part 5 – Future Work): thêm điểm theo thuộc tính (phương án B) khi có đủ thuộc tính sản phẩm; collaborative filtering khi có đủ dữ liệu người dùng thật.

## 4. Kết luận

| Tính năng | Lựa chọn | Trạng thái |
|---|---|---|
| Visual Try-On | B: ghép ảnh 2D tự động theo dáng người (MediaPipe Pose + Pillow), xử lý trong bộ nhớ; đường lui là đặt theo tỉ lệ cố định | Đã chốt hướng B (17/12); T1–T4 chốt khi bắt đầu U10 (CP4) |
| Recommendation | A: chấm điểm theo danh mục + fallback bán chạy | Đã chốt (hợp đồng D) |
