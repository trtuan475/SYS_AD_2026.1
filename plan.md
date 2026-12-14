# Kế hoạch thiết kế & hiện thực hệ thống — Online Clothing Shop Management System

> Căn cứ: *SYSAD_Report_Part 1-4 (Introduction, Planning, Analysis and Design)*.
> Ngày lập: 14/12/2026 · Nhóm 5 thành viên (xem [team.md](team.md)).

## 0. Hiện trạng và mục tiêu

Báo cáo Part 1–4 đã có:

| Hạng mục | Nội dung đã có |
|---|---|
| Use case | 11 use case User/Customer (U1–U11), 5 use case Staff/Admin (A1–A5), kèm activity và sequence diagram |
| NFR | Hiệu năng, vận hành, bảo mật, văn hoá (mục 3.5) |
| Kiến trúc | MVC, package diagram (mục 4.1) |
| Class | 19 Model (M_), 17 View (V_), 13 Controller (C_) (mục 4.2) |
| Dữ liệu | 17 bảng (mục 4.3) |
| Giao diện | 16 màn hình, đặc tả giao diện và screen flow có route guard (mục 4.4) |

**Mục tiêu giai đoạn này:** biến thiết kế mức phân tích thành **thiết kế chi tiết có thể code được** (tech stack, API, DDL, component UI), rồi hiện thực, kiểm thử, triển khai và viết phần 5 (Conclusion & Future Work).

**Nguyên tắc chia việc:** chia **theo module dọc (vertical slice)**. Mỗi thành viên sở hữu trọn một nhóm use case, gồm Model, Controller, View, bảng DB, API, màn hình và test. Cách này giảm xung đột và mỗi người có trách nhiệm rõ ràng.

---

## 1. Phân công module

| TV | Module | Use case | Model | Controller | View / Màn hình | Bảng DB |
|:--:|---|---|---|---|---|---|
| **1. Trần Quốc Tuấn** (Leader, Architect) | Kiến trúc, Auth & User, tích hợp | U1, U2, U3, U4 | M_User, M_Customer, M_Staff, M_Admin, M_UserSession | C_Registration, C_Authentication, C_Session, C_Profile | V_RegistrationForm, V_LoginForm, V_LogoutConfirmationDialog, V_ProfileForm; RegisterPage, LoginPage, ProfilePage, Logout modal, **HomePage layout** | user, user_session |
| **2.** | Catalog & Inventory | U5, A1, A2 | M_Category, M_Product, M_ProductVariant, M_Inventory | C_Product, C_Inventory | V_ProductCatalogView, V_ProductDetailView, V_ProductManagementForm, V_InventoryManagementView; ProductCatalogPage, ProductPage, ProductManagementPage, InventoryManagementPage | category, product, product_variant, inventory |
| **3.** | Cart, Order, Payment, Shipping | U6, U7, U8, A3 | M_ShoppingCart, M_CartItem, M_Order, M_OrderItem, M_Payment, M_Shipment | C_Cart, C_Order | V_ShoppingCartView, V_CheckoutForm, V_OrderTrackingView, V_OrderManagementView; ShoppingCartPage, CheckoutPage, OrderTrackingPage, OrderManagementPage | shopping_cart, cart_item, orders, order_item, payment, shipment |
| **4.** | Promotion, Review, Report | U9, A4, A5 | M_Promotion, M_Review | C_Review, C_Promotion, C_Report | V_ProductReviewForm, V_PromotionManagementForm, V_SalesReportView; ProductReviewPage, PromotionManagementPage, SalesReportPage | promotion, promotion_product, review |
| **5.** | Advanced features & QA | U10, U11 | M_TryOnSession, M_CustomerActivity | C_TryOn, C_Recommendation | V_VisualTryOnView, V_RecommendationSection (nhúng vào ProductPage, HomePage) | try_on_session, customer_activity |

### Vai trò ngang (cross-cutting)

| Vai trò | Người phụ trách | Nội dung |
|---|---|---|
| Kiến trúc, repo, Docker, CI | TV1 | Khung dự án, docker-compose, lint, CI chạy test, merge PR |
| RBAC & route guard | TV1 | Middleware phân quyền Customer/Staff/Admin, guard theo mục 4.4.3 |
| Design system UI | TV2 | Bộ component dùng chung (Button, Form, Table, ProductCard), responsive, i18n VI/EN, format VND |
| Tích hợp bên thứ ba | TV3 | Cổng thanh toán (VNPay/MoMo sandbox), email/notification |
| Test plan & NFR | TV5 | Kế hoạch kiểm thử, test E2E, kiểm tra hiệu năng (2s search, 5s order), bảo mật (XSS, SQLi) |
| Báo cáo & tài liệu | TV4 | Gộp tài liệu, cập nhật report, viết Part 5 (có đóng góp của cả nhóm) |

### Điểm phụ thuộc giữa module (cần chốt interface sớm)

| Giao điểm | Bên cung cấp → Bên dùng | Nội dung cần chốt |
|---|---|---|
| Xác thực | TV1 → tất cả | Định dạng token/session, cách lấy `currentUser`, role |
| Giữ hàng (reserve stock) | TV2 → TV3 | Hàm `reserveStock` / `releaseStock` / `commitStock` chạy trong **một transaction** khi tạo đơn (NFR chống oversell) |
| Áp mã giảm giá | TV4 → TV3 | `validatePromotion(code, cart)` trả về số tiền giảm |
| Quyền đánh giá | TV3 → TV4 | Chỉ review khi đơn `DELIVERED` có chứa sản phẩm đó |
| Dữ liệu báo cáo | TV3 → TV4 | Truy vấn đơn và thanh toán `PAID` để tổng hợp doanh thu |
| Hoạt động khách hàng | TV2, TV3 → TV5 | Ghi `customer_activity` khi view, add-to-cart, purchase |
| Dữ liệu sản phẩm | TV2 → TV4, TV5 | API lấy sản phẩm/biến thể dùng cho promotion, recommendation, try-on |

---

## 2. Lộ trình và checkpoint

**Hạn hoàn thiện dự án: 22/12/2026.** Tổng cộng 9 ngày (14/12 → 22/12). Mỗi checkpoint có buổi họp review (khoảng 30–45 phút) vào **tối ngày checkpoint**. Một checkpoint chỉ được tính là đạt khi **toàn bộ tiêu chí** trong mục 3 được tích.

| Checkpoint | Hạn | Giai đoạn | Kết quả chính |
|:--:|:--:|---|---|
| **CP0** | 15/12/2026 (T3) | Khởi động & chốt kỹ thuật | Tech stack, repo, quy ước, docker-compose chạy được |
| **CP1** | 16/12/2026 (T4) | **Thiết kế chi tiết (design freeze)** | OpenAPI, DDL, component tree, cập nhật class/sequence diagram |
| **CP2** | 18/12/2026 (T6) | Backend lõi | DB migration, Model + Controller + API của mọi module, unit test |
| **CP3** | 20/12/2026 (CN) | Frontend & tích hợp | 16 màn hình nối API, luồng mua hàng E2E chạy được |
| **CP4** | 21/12/2026 (T2) | Tính năng nâng cao | Try-On, Recommendation, Promotion, Report hoàn chỉnh |
| **CP5** | 22/12/2026 (T3) | Kiểm thử, triển khai, báo cáo | Test đạt, NFR được kiểm tra, demo, báo cáo cuối |

---

## 3. Chi tiết từng checkpoint

### CP0: Khởi động & chốt kỹ thuật (14/12 → 15/12)

**Cả nhóm**
- [ ] Chốt tech stack (ghi thành ADR). Đề xuất: **React + Vite** (FE), **Node.js/Express** hoặc **Spring Boot** (BE), **MySQL 8** (khớp MySQL Workbench trong mục 2.4.2), Docker Compose.
- [ ] Chốt quy ước: đặt tên API (`/api/v1/...`), format lỗi chung, quy tắc branch (`feature/<module>-<mô tả>`), PR cần 1 người review.
- [ ] Tạo board Trello/Jira theo bảng phân công ở mục 1.

| TV | Việc riêng | Deliverable |
|:--:|---|---|
| 1 | Dựng repo monorepo `frontend/`, `backend/`, `docs/`; docker-compose (app, db); CI chạy lint + test | `docker compose up` chạy được trang Hello trên máy mọi người |
| 2 | Khảo sát thư viện UI; nháp design token (màu, font, spacing) dựa trên prototype 4.4.1 | `docs/ui-guidelines.md` |
| 3 | Khảo sát VNPay/MoMo sandbox: luồng redirect, IPN callback, chữ ký | `docs/payment-integration.md` |
| 4 | Chuyển báo cáo Part 1–4 vào `docs/`; lập template tài liệu thiết kế chi tiết | `docs/report/` + template |
| 5 | Khảo sát giải pháp Try-On (thư viện/API overlay ảnh) và thuật toán recommendation (content-based theo category/tag + lịch sử) | `docs/advanced-features-research.md` có kết luận lựa chọn |

**Tiêu chí đạt CP0:** ADR đã được chốt · repo chạy được trên cả 5 máy · board đã có task · 3 tài liệu khảo sát đã merge.

---

### CP1: Thiết kế chi tiết, design freeze (16/12)

Đây là checkpoint quan trọng nhất của phần **thiết kế hệ thống**. Mỗi TV làm 5 sản phẩm cho module của mình:

1. **DDL / migration**: bảng của module (PK, FK, index, ràng buộc, enum status) bám theo mục 4.3.2.
2. **API spec (OpenAPI/Swagger)**: mỗi phương thức public của Controller ứng với một endpoint, gồm request/response, mã lỗi và role được phép.
3. **Đối chiếu class ↔ sequence diagram**: mọi message trong sequence diagram (3.4) phải có method tương ứng trong class (4.2); bổ sung nếu thiếu.
4. **Component tree FE**: mỗi màn hình được tách thành component, state, API gọi tới, route (khớp 4.4.3).
5. **Danh sách test case**: luồng chính và luồng lỗi của từng use case (lấy từ activity diagram 3.3).

| TV | Trọng tâm riêng |
|:--:|---|
| 1 | Thiết kế auth: hash bcrypt, session hết hạn khi inactive, invalidate khi logout; ma trận RBAC route × role; **gộp ERD tổng** của 17 bảng và kiểm tra FK xuyên module |
| 2 | Chiến lược search/filter (index theo category, price, size, color để đạt NFR ≤ 2s); mô hình `available` / `reserved` trong inventory; API upload ảnh sản phẩm |
| 3 | State machine đơn hàng `PENDING → CONFIRMED → SHIPPING → DELIVERED / CANCELLED` (hành động hợp lệ ở mỗi trạng thái, ai được làm); sequence thanh toán có callback và timeout; thiết kế transaction giữ hàng (cùng TV2) |
| 4 | Quy tắc promotion (loại %, số tiền cố định, thời hạn, sản phẩm áp dụng, giới hạn lượt dùng); các truy vấn báo cáo (doanh thu theo ngày/tháng, top sản phẩm, tồn kho thấp); quy trình duyệt review |
| 5 | Luồng Try-On **không lưu ảnh** (NFR privacy) và giới hạn 10s; công thức recommendation và fallback khi chưa có lịch sử (best-seller); **viết Test Plan tổng** (phạm vi, môi trường, tiêu chí pass) |

**Review chéo (bắt buộc trước buổi họp CP1):**

| Người viết | Người review | Lý do ghép cặp |
|:--:|:--:|---|
| TV1 | TV5 | Bảo mật ↔ test bảo mật |
| TV2 | TV3 | Inventory ↔ Order (transaction giữ hàng) |
| TV3 | TV4 | Order ↔ Promotion, Report |
| TV4 | TV2 | Promotion ↔ Product |
| TV5 | TV1 | Activity tracking ↔ auth/session của guest |

**Tiêu chí đạt CP1:**
- [ ] `docs/api/openapi.yaml` đầy đủ endpoint cho 13 Controller, mỗi endpoint ghi role.
- [ ] Migration tạo đủ 17 bảng chạy không lỗi; ERD tổng có trong `docs/`.
- [ ] Bảng đối chiếu sequence ↔ class không còn method thiếu.
- [ ] Component tree đủ 16 màn hình.
- [ ] Test case đủ 16 use case (tối thiểu 1 luồng chính và 1 luồng lỗi cho mỗi use case).
- [ ] Mọi điểm phụ thuộc ở mục 1 đã có chữ ký hàm/API được 2 bên đồng ý.
- [ ] Mọi thay đổi so với Part 4 đã ghi vào `docs/design-changelog.md`.

> Sau CP1, **thay đổi API/DB phải qua PR và được TV1 cùng module liên quan duyệt.**

---

### CP2: Backend lõi (17/12 → 18/12)

| TV | Deliverable |
|:--:|---|
| 1 | API đăng ký, đăng nhập, đăng xuất, profile; middleware auth và RBAC; seed tài khoản 3 role; validate input phía server dùng chung |
| 2 | CRUD category, product, variant; API search/filter có phân trang; API inventory (điều chỉnh, giữ hàng, nhả hàng) |
| 3 | API cart; tạo đơn có transaction giữ hàng; tích hợp sandbox thanh toán (callback cập nhật payment và order); API cập nhật trạng thái đơn cho Staff |
| 4 | CRUD promotion, hàm validate mã; API gửi review có kiểm tra điều kiện; API báo cáo (truy vấn tổng hợp) |
| 5 | API ghi activity; API recommendation bản đầu (rule-based); khung C_TryOn; dựng bộ test API (Postman/Jest) chạy được trong CI |

**Tiêu chí đạt CP2:** toàn bộ endpoint trong OpenAPI trả về đúng schema · unit test cho Model/Controller đạt **≥ 60% coverage** module lõi · CI xanh · seed data đủ demo (≥ 30 sản phẩm, 3 role, vài đơn mẫu).

---

### CP3: Frontend & tích hợp (19/12 → 20/12)

| TV | Deliverable |
|:--:|---|
| 1 | Layout chung, HomePage, Register/Login/Profile/Logout; route guard; tích hợp nhánh hằng ngày và xử lý conflict |
| 2 | Design system hoàn chỉnh; Catalog, ProductPage; trang quản lý Product và Inventory |
| 3 | Cart, Checkout (redirect sang cổng thanh toán và quay về), OrderTracking, OrderManagement |
| 4 | ProductReviewPage; khung PromotionManagementPage và SalesReportPage |
| 5 | Nhúng RecommendationSection vào HomePage và ProductPage; viết **E2E test** cho luồng: đăng ký → tìm → thêm giỏ → thanh toán → theo dõi đơn → review |

**Tiêu chí đạt CP3:** demo trực tiếp luồng mua hàng hoàn chỉnh với tài khoản Customer, và luồng xử lý đơn với Staff · guard chặn đúng (Customer không vào được `/manage/*`, Staff không vào được promotions/reports) · giao diện hiển thị đúng trên mobile (375px) và desktop.

---

### CP4: Tính năng nâng cao (21/12)

| TV | Deliverable |
|:--:|---|
| 1 | Hardening bảo mật: HTTPS ở môi trường deploy, cookie flags, rate-limit login; review code toàn bộ |
| 2 | Hoàn thiện i18n VI/EN, bảng size, cảnh báo tồn kho thấp |
| 3 | Notification (email/in-app) khi đổi trạng thái đơn; huỷ hoặc sửa đơn theo trạng thái; xử lý thanh toán thất bại hoặc timeout |
| 4 | Promotion áp vào checkout chạy đầy đủ; dashboard báo cáo có biểu đồ; duyệt review |
| 5 | **Visual Try-On** hoạt động (≤ 10s, không lưu ảnh); recommendation dùng lịch sử thật (≤ 2s) |

**Tiêu chí đạt CP4:** 16/16 use case demo được · không còn bug mức Critical/High trên board.

---

### CP5: Kiểm thử, triển khai, báo cáo (22/12)

| TV | Deliverable |
|:--:|---|
| 1 | Deploy (cloud hoặc VPS bằng Docker); script backup DB hằng ngày; README cài đặt |
| 2 | Kiểm tra hiệu năng search/filter (đạt 95% request ≤ 2s); kiểm tra accessibility cơ bản (WCAG) |
| 3 | Kiểm thử luồng thanh toán: thành công, thất bại, huỷ, tranh chấp tồn kho (2 người mua món cuối cùng) |
| 4 | Viết **Part 5 Conclusion & Future Work**, gộp báo cáo cuối, references; slide thuyết trình |
| 5 | Chạy toàn bộ test plan; báo cáo kết quả test và kiểm tra NFR (bảng NFR ↔ cách đo ↔ kết quả) |

**Tiêu chí đạt CP5:**
- [ ] Bản deploy truy cập được; demo script 10 phút đã tập.
- [ ] 100% test case mức Critical đạt; báo cáo test có trong report.
- [ ] Báo cáo cuối có Part 1–5 và phần ghi đóng góp của từng thành viên.

---

## 4. Quy trình làm việc

- **Họp ngắn** mỗi sáng (15 phút): mỗi người báo đã làm gì, sẽ làm gì, đang vướng gì.
- **Họp checkpoint** tối ngày checkpoint: demo, tích tiêu chí, ghi biên bản vào `docs/meetings/`.
- **Trễ checkpoint:** báo ngay trong ngày; Leader điều chuyển người hỗ trợ để giữ đủ phạm vi đã thiết kế.
- **Definition of Done của một task:** code đã merge, có test, cập nhật OpenAPI/tài liệu nếu đổi, được 1 người review.

## 5. Rủi ro chính

| Rủi ro | Ảnh hưởng | Giảm thiểu |
|---|---|---|
| Visual Try-On phức tạp | Trễ CP4 | Khảo sát từ CP0; phương án dự phòng là overlay ảnh 2D đơn giản |
| Oversell khi đặt hàng đồng thời | Sai tồn kho | Transaction và khoá hàng, thiết kế từ CP1, test ở CP5 |
| Sandbox thanh toán khó tích hợp | Chặn luồng U7 | Mock payment service làm phương án dự phòng |
| Lệch interface giữa module | Tích hợp chậm | Design freeze ở CP1; thay đổi phải qua PR |
| Thành viên quá tải | Trễ | Board theo dõi hằng ngày; Leader cân bằng lại việc |
