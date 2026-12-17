# Test Plan tổng

- **Phụ trách:** Phan Hoàng Quân (bản do leader soạn ngày 17/12/2026 để bù hạn CP1; Quân đọc lại, nhận và cập nhật khi chạy)
- **Áp dụng:** CP2 → CP5 (18/12 → 22/12/2026)
- **Liên quan:** 86 test case trong [test-cases.md](design/test-cases.md), NFR mục 3.5 của [báo cáo](report/SYSAD_Report_Part1-4.md), [rbac-matrix.md](design/rbac-matrix.md), [plan.md](../plan.md)

## 1. Mục tiêu và phạm vi

Kiểm chứng 16 use case (U1–U11, A1–A5) chạy đúng thiết kế đã chốt ở CP1 và các NFR mục 3.5 đạt. Đây là căn cứ chấm điểm checkpoint và phần kết quả kiểm thử trong báo cáo cuối.

**Trong phạm vi:** API backend, 16 màn hình frontend, luồng mua hàng và xử lý đơn từ đầu đến cuối, phân quyền, bảo mật, hiệu năng các thao tác có NFR, quyền riêng tư của Try-On, tranh chấp tồn kho, sandbox thanh toán.

**Ngoài phạm vi** (ghi rõ trong báo cáo, không đo):
- Uptime 99,5%/tháng và 1.000 người dùng đồng thời ở quy mô thật: dự án chỉ chạy vài ngày trên một máy chủ. Thay bằng kiểm thử tải nhỏ (mục 5) và mô tả cách mở rộng.
- Email/SMS notification: đã bỏ khỏi phạm vi (17/12).
- Cổng thanh toán thật: chỉ kiểm thử sandbox VNPay/MoMo và mock (`DEV_MOCK_PAYMENTS`).

## 2. Cấp độ kiểm thử và công cụ

| Cấp | Kiểm tra gì | Công cụ | Ai viết | Chạy ở đâu |
|---|---|---|---|---|
| Unit / service | Hàm nghiệp vụ, câu SQL, hàm dùng chéo module (C2–C4, D) | pytest, fixture `db_conn` | Người phụ trách module | Máy dev, CI |
| API (tích hợp) | Mỗi endpoint trong openapi.yaml: dữ liệu đúng schema, mã lỗi, phân quyền | pytest + `TestClient`, fixture `db_client`, helper `login_as` | Người phụ trách module | Máy dev, CI |
| Phân quyền (tự động) | Mọi dòng của rbac-matrix.md: đúng role 2xx, sai role 403, chưa đăng nhập 401 | pytest, sinh test từ bảng RBAC | Phan Hoàng Quân | CI |
| E2E (giao diện) | 2 luồng chính chạy qua trình duyệt thật (mục 4) | Playwright (bản Python, `pytest-playwright`), đã chốt 17/12 | Phan Hoàng Quân | Máy dev, Docker |
| Thủ công | 86 test case theo test-cases.md; giao diện trên mobile 375 px và desktop; Chrome, Safari, Firefox, Edge | Trình duyệt, DevTools | Người phụ trách use case | Docker local, bản deploy |
| Hiệu năng | Tìm kiếm, gợi ý, đặt hàng, Try-On (mục 5) | Locust (Python), đã chốt 17/12; đo thời gian trong log server | Trần Ngọc Tuấn (search), Phan Hoàng Quân (còn lại) | Docker local với dữ liệu lớn |
| Bảo mật | Mục 6 | Thủ công, pytest, DevTools | Trần Quốc Tuấn, Phan Hoàng Quân | Docker local, bản deploy |
| Accessibility | WCAG 2.1 cơ bản: tương phản, nhãn form, điều hướng bàn phím | Lighthouse trong Chrome | Trần Ngọc Tuấn | Bản deploy |

Test tự động backend đặt trong `backend/tests/`. Test E2E đặt trong thư mục `e2e/` ở gốc repo, có `requirements.txt` riêng, để CI backend không phải cài trình duyệt.

## 3. Môi trường và dữ liệu

| Môi trường | Dùng cho | Dữ liệu |
|---|---|---|
| Docker local (`docker compose up --build`) | Dev, test thủ công, E2E, hiệu năng | Migration + seed của các module |
| CI (GitHub Actions, MySQL 8.4) | Unit, API, phân quyền; mỗi PR và mỗi push lên `main` | `python -m app.dbtool reset` (migration + seed) |
| Bản deploy (CP5) | Kiểm thử chấp nhận, HTTPS, accessibility, demo | Seed demo, **không** có tài khoản test có mật khẩu mặc định |

**Dữ liệu seed** (`backend/db/seeds/`, chạy lại được, id cố định để test tham chiếu):

| Module | Tối thiểu | Người làm | Hạn |
|---|---|---|---|
| Auth | `customer1`, `staff1`, `admin1`, `customer2` (bị khoá) | Trần Quốc Tuấn | Đã có |
| Catalog, Inventory | ≥ 30 sản phẩm thuộc ≥ 4 danh mục, mỗi sản phẩm vài size/màu; có biến thể hết hàng và biến thể còn đúng 1 cái (TC-A2-04) | Trần Ngọc Tuấn | CP2 |
| Order | Đơn mẫu ở đủ 5 trạng thái cho `customer1`, có đơn `DELIVERED` để test review | Nguyễn Thế Châu | CP2 |
| Promotion, Review | Mã đang chạy, mã hết hạn, mã chưa bắt đầu, mã bị tắt, mã chỉ áp cho một sản phẩm | Lê Hoàng Việt | CP2 |
| Activity | Vài hoạt động của `customer1` để trang chủ ra `PERSONALIZED` | Phan Hoàng Quân | CP2 |

**Dữ liệu lớn cho hiệu năng:** script riêng `backend/scripts/generate_perf_data.py` (Phan Hoàng Quân, CP4) sinh ≥ 1.000 sản phẩm và ≥ 10.000 dòng `customer_activity`. Chỉ chạy trên DB local, không đưa vào seed.

## 4. Kịch bản E2E

| Mã | Luồng | Test case liên quan |
|---|---|---|
| E2E-01 | Khách: đăng ký → đăng nhập → tìm sản phẩm → xem chi tiết → thêm giỏ → áp mã giảm giá → đặt hàng → thanh toán mock thành công → theo dõi đơn → (Staff giao xong) → viết đánh giá | TC-U1-01, TC-U2-01, TC-U5-01, TC-U6-01, TC-U7-01, TC-U8-01, TC-U9-01 |
| E2E-02 | Staff: đăng nhập → xem đơn mới → xác nhận → giao hàng → hoàn tất; Admin xem báo cáo doanh thu có đơn vừa hoàn tất | TC-A3-01, TC-A5-01 |
| E2E-03 | Route guard: Customer vào `/manage/*`, Staff vào trang khuyến mãi và báo cáo, Guest vào `/profile` | TC-A1-03, TC-A4-06, TC-A5-05, TC-U4-06 |

## 5. Kiểm thử hiệu năng

Máy đo ghi rõ cấu hình trong báo cáo. Mỗi phép đo chạy sau khi đã gọi thử vài lần (khởi động).

| Mã | Yêu cầu (NFR 3.5) | Cách đo | Đạt khi |
|---|---|---|---|
| PERF-01 | Danh sách, tìm kiếm, lọc ≤ 2 giây cho 95% request | Locust: 50 người dùng ảo gọi `GET /products` với từ khoá và bộ lọc ngẫu nhiên trong 2 phút, DB ≥ 1.000 sản phẩm | p95 ≤ 2 giây (TC-U5-03) |
| PERF-02 | Gợi ý ≤ 2 giây | Gọi `GET /recommendations` cho user có lịch sử và cho Guest, DB ≥ 10.000 dòng hoạt động | p95 ≤ 2 giây (TC-U11-05) |
| PERF-03 | Đặt hàng, cập nhật trạng thái thanh toán ≤ 5 giây (không tính thời gian cổng thanh toán) | Đo `POST /orders` và xử lý IPN mock, 20 lần | Mọi lần ≤ 5 giây |
| PERF-04 | Try-On ≤ 10 giây | Gửi 10 ảnh khác nhau (1–5 MB) tới `POST /try-on` | Mọi lần ≤ 10 giây; quá hạn phải trả 504 (TC-U10-01, TC-U10-03) |
| PERF-05 | Tải đồng thời (thay cho 1.000 người dùng thật) | Locust: tăng dần tới 200 người dùng ảo duyệt và tìm kiếm trong 5 phút | Không có lỗi 5xx; p95 của PERF-01 vẫn đạt. Ghi lại số người dùng tối đa đạt yêu cầu |

## 6. Kiểm thử bảo mật

| Mã | Yêu cầu (NFR 3.5) | Cách kiểm tra | Test case |
|---|---|---|---|
| SEC-01 | Mật khẩu hash bằng bcrypt | Xem bảng `user`: `password_hash` bắt đầu bằng `$2b$`; không API nào trả hash | TC-U2-08 |
| SEC-02 | Session hết hạn khi không hoạt động, huỷ hẳn khi đăng xuất | Đặt `expiry_time` về quá khứ → 401 `SESSION_EXPIRED`; dùng lại cookie sau khi đăng xuất → 401 | TC-U3-03 |
| SEC-03 | Phân quyền Customer, Staff, Admin | Test phân quyền tự động theo rbac-matrix.md; xem tài nguyên của người khác trả 404 | TC-U1-07, TC-U4-05, TC-U8-03, TC-A1-03, TC-A3-05, TC-A4-06, TC-A5-05 |
| SEC-04 | Kiểm tra input ở server, chống SQL injection và XSS | Gửi `' OR 1=1 --` vào ô tìm kiếm, đăng nhập; gửi `<script>` vào đánh giá, họ tên, địa chỉ; rà code không có SQL nối chuỗi | TC-U1-06, TC-U9-05 |
| SEC-05 | Không lưu thông tin thẻ, tài khoản ngân hàng | Rà bảng `payment` và log: chỉ có mã giao dịch của cổng thanh toán | — |
| SEC-06 | Ảnh Try-On không bị lưu | Sau khi thử đồ: không có file mới trong `uploads/` và thư mục tạm, không có ảnh trong DB và log | TC-U10-04 |
| SEC-07 | HTTPS | Bản deploy: HTTP chuyển sang HTTPS; cookie `sid` có `Secure` | — (CP5) |
| SEC-08 | Chống chuyển hướng ra trang ngoài sau đăng nhập | `?redirect=//evil.com` → về `/` | TC-U2-07 |
| SEC-09 | Không bán vượt tồn kho | Hai đơn đồng thời cùng mua món cuối (pytest với 2 connection, 2 thread) | TC-A2-04 |

## 7. Các NFR còn lại

| Yêu cầu (NFR 3.5) | Cách kiểm tra | Ai | Khi nào |
|---|---|---|---|
| Tồn kho cập nhật ngay sau đơn, thanh toán, điều chỉnh | Đặt hàng rồi mở lại trang sản phẩm ở tab khác: số còn bán giảm ngay | Trần Ngọc Tuấn | CP3 |
| Giao diện responsive, hỗ trợ trình duyệt phổ biến | Chạy E2E-01 bằng tay ở 375 px và 1440 px trên 4 trình duyệt | Mỗi người với màn hình của mình | CP3 |
| Docker, backup DB hằng ngày | Khôi phục được DB từ file backup vào một container mới | Trần Quốc Tuấn | CP5 |
| Tiếng Việt và tiếng Anh, giá VND, định dạng ngày và số điện thoại | Đổi ngôn ngữ trên mọi màn hình; giá hiển thị dạng `350.000 ₫` | Trần Ngọc Tuấn | CP4 |
| Bảng size | Có bảng size ở ProductPage | Trần Ngọc Tuấn | CP4 |
| Hiển thị điều khoản, chính sách trước khi thanh toán | Checkout có link Điều khoản, Chính sách bảo mật, Đổi trả | Nguyễn Thế Châu | CP3 |
| WCAG 2.1 cơ bản | Lighthouse Accessibility ≥ 90 ở Trang chủ, Catalog, ProductPage, Checkout | Trần Ngọc Tuấn | CP5 |

## 8. Tiêu chí vào và ra theo checkpoint

| CP | Điều kiện để bắt đầu kiểm thử | Đạt khi |
|---|---|---|
| CP2 (18/12) | Mỗi module có API và test trong PR | CI xanh; mọi endpoint trong openapi.yaml có ít nhất 1 test API; coverage `app/` ≥ 60% (`pytest --cov`); seed đủ như mục 3 |
| CP3 (20/12) | 16 màn hình đã nối API | E2E-01, E2E-02, E2E-03 đạt; test thủ công mọi test case `Chính` đạt |
| CP4 (21/12) | Try-On, Recommendation, Promotion, Report xong | 16/16 use case demo được; không còn issue `critical` hoặc `high` đang mở; PERF-01 đến PERF-04 đã đo |
| CP5 (22/12) | Bản deploy chạy được | **100% test case Critical đạt**; bảng NFR (mục 5–7) có kết quả; báo cáo kiểm thử có trong report |

Một lỗi Critical chưa sửa thì checkpoint chưa đạt, dù các tiêu chí khác đã đủ.

## 9. Quản lý lỗi

- Ghi lỗi bằng **GitHub Issues**, mỗi lỗi một issue. Tiêu đề: `[TC-U7-03] Mô tả ngắn` (hoặc mã PERF, SEC, E2E).
- Nội dung: các bước tái hiện, kết quả mong đợi, kết quả thực tế, ảnh chụp hoặc log, môi trường (local, CI, deploy).
- Nhãn: `bug`, một nhãn mức độ (`critical`, `high`, `medium`, `low`, cùng nghĩa với cột Mức độ trong test-cases.md), một nhãn module (`auth`, `catalog`, `order`...).
- Giao cho người phụ trách module. Lỗi `critical` sửa trong ngày; `high` sửa trước checkpoint kế tiếp.
- PR sửa lỗi ghi `Fixes #<số issue>` để issue tự đóng khi merge. Người báo lỗi kiểm tra lại, rồi ghi `Đạt` vào cột Kết quả của test case.

## 10. Ghi kết quả và báo cáo

- Kết quả test thủ công ghi vào cột **Kết quả** của test-cases.md (`Đạt`, `Lỗi` kèm link issue, `Chặn`), ghi ngày chạy.
- Kết quả tự động: link lần chạy CI cuối trên `main`, kèm bảng coverage.
- CP5: Phan Hoàng Quân viết `docs/test-report.md`, gồm:
  - Tổng số test case theo mức độ và kết quả.
  - Bảng NFR: yêu cầu, cách đo, kết quả, đạt hay không.
  - Lỗi còn mở và lý do chấp nhận.
  - Giới hạn của kiểm thử (mục 1).

  Lê Hoàng Việt đưa nội dung này vào báo cáo cuối.
