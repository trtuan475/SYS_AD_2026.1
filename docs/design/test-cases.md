# Test case (16 use case)

> Hạn: CP1 (16/12/2026). Mỗi người viết test case cho use case của mình. Phan Hoàng Quân gộp vào Test Plan tổng.
>
> Nguồn: luồng chính trong mục 3.2 và các nhánh lỗi trong activity diagram mục 3.3 của [báo cáo](../report/SYSAD_Report_Part1-4.md).

**Quy ước:**
- **Mã test case:** `TC-<use case>-<số>`, ví dụ `TC-U7-03`.
- **Loại:** `Chính` (luồng chính), `Lỗi` (nhánh lỗi hoặc ngoại lệ), `Quyền` (truy cập sai role), `NFR` (hiệu năng, bảo mật).
- **Mức độ:** `Critical` (chặn luồng mua hàng hoặc bảo mật), `High`, `Medium`, `Low`. CP5 yêu cầu 100% test case Critical đạt.
- **Tối thiểu** mỗi use case có 1 test case `Chính` và 1 test case `Lỗi`.
- **Kết quả:** để trống đến CP5. Khi chạy thì ghi `Đạt`, `Lỗi` hoặc `Chặn`, kèm link issue nếu lỗi.

## Tổng quan

| Use case | Người phụ trách | Số test case | Đã đủ Chính + Lỗi |
|---|---|:--:|:--:|
| U1 Register | Trần Quốc Tuấn | | ☐ |
| U2 Log in | Trần Quốc Tuấn | | ☐ |
| U3 Log out | Trần Quốc Tuấn | | ☐ |
| U4 Update profile | Trần Quốc Tuấn | | ☐ |
| U5 Browse and search product | Trần Ngọc Tuấn | | 3 | | ☑ |
| U6 Manage shopping cart | Nguyễn Thế Châu | | ☐ |
| U7 Place order and make payment | Nguyễn Thế Châu | | ☐ |
| U8 Track order | Nguyễn Thế Châu | | ☐ |
| U9 Submit product review | Lê Hoàng Việt | | ☐ |
| U10 Visual Try-On | Phan Hoàng Quân | | ☐ |
| U11 Receive personalized product recommendation | Phan Hoàng Quân | | ☐ |
| A1 Manage products | Trần Ngọc Tuấn | | 4 | | ☑ |
| A2 Manage inventory | Trần Ngọc Tuấn | | 4 | | ☑ |
| A3 Process orders | Nguyễn Thế Châu | | ☐ |
| A4 Manage promotions | Lê Hoàng Việt | | ☐ |
| A5 View sales reports | Lê Hoàng Việt | | ☐ |

## U1: Register

**Người phụ trách:** Trần Quốc Tuấn

| Mã | Loại | Mức độ | Tiền điều kiện | Các bước | Dữ liệu | Kết quả mong đợi | Kết quả |
|---|---|---|---|---|---|---|---|
| TC-U1-01 | Chính | Critical | Email chưa đăng ký | 1. Vào `/register`<br>2. Nhập thông tin hợp lệ<br>3. Bấm Đăng ký | email `new@test.vn`, mật khẩu `Abc@12345` | Tạo tài khoản role CUSTOMER, mật khẩu lưu dạng hash; hiện thông báo thành công và chuyển tới `/login` | |
| TC-U1-02 | Lỗi | High | Email đã tồn tại | Đăng ký với email đã có | email `customer@test.vn` | Báo lỗi email đã được dùng (409 `EMAIL_TAKEN`), không tạo tài khoản | |
| TC-U1-03 | Lỗi | Medium | — | Bỏ trống trường bắt buộc hoặc nhập email sai định dạng | email `abc` | Báo lỗi tại từng trường (400), không gửi request tạo tài khoản | |

## U2: Log in

**Người phụ trách:** Trần Quốc Tuấn

| Mã | Loại | Mức độ | Tiền điều kiện | Các bước | Dữ liệu | Kết quả mong đợi | Kết quả |
|---|---|---|---|---|---|---|---|
| TC-U2-01 | Chính | | | | | | |
| TC-U2-02 | Lỗi | | | | | | |

## U3: Log out

**Người phụ trách:** Trần Quốc Tuấn

| Mã | Loại | Mức độ | Tiền điều kiện | Các bước | Dữ liệu | Kết quả mong đợi | Kết quả |
|---|---|---|---|---|---|---|---|
| TC-U3-01 | Chính | | | | | | |
| TC-U3-02 | Lỗi | | | | | | |

## U4: Update profile

**Người phụ trách:** Trần Quốc Tuấn

| Mã | Loại | Mức độ | Tiền điều kiện | Các bước | Dữ liệu | Kết quả mong đợi | Kết quả |
|---|---|---|---|---|---|---|---|
| TC-U4-01 | Chính | | | | | | |
| TC-U4-02 | Lỗi | | | | | | |

## U5: Browse and search product

**Người phụ trách:** Trần Ngọc Tuấn

| Mã | Loại | Mức độ | Tiền điều kiện | Các bước | Dữ liệu | Kết quả mong đợi | Kết quả |
|---|---|---|---|---|---|---|---|
| TC-U5-01 | Chính | Critical | DB có sản phẩm `ACTIVE` | 1. Vào `/products`<br>2. Nhập từ khoá tiếng Việt và lọc giá, size | `q="áo"`, `size=M`, `minPrice=100000`, `maxPrice=500000` | Trả về `200 OK`, đúng các sản phẩm `ACTIVE` khớp điều kiện (tìm được từ 2 ký tự `"áo"` nhờ ngram) | |
| TC-U5-02 | Lỗi | Medium | — | Gửi khoảng giá không hợp lệ | `minPrice=500000`, `maxPrice=100000` | Trả về `400 Bad Request` (`VALIDATION_ERROR`), không query DB | |
| TC-U5-03 | NFR | High | DB có ≥ 30 sản phẩm | Đo thời gian phản hồi `GET /api/v1/products` có filter + search | 100 request đồng thời | 95% request phản hồi ≤ 2 giây | |

## U6: Manage shopping cart

**Người phụ trách:** Nguyễn Thế Châu

| Mã | Loại | Mức độ | Tiền điều kiện | Các bước | Dữ liệu | Kết quả mong đợi | Kết quả |
|---|---|---|---|---|---|---|---|
| TC-U6-01 | Chính | | | | | | |
| TC-U6-02 | Lỗi | | | | | | |

## U7: Place order and make payment

**Người phụ trách:** Nguyễn Thế Châu

| Mã | Loại | Mức độ | Tiền điều kiện | Các bước | Dữ liệu | Kết quả mong đợi | Kết quả |
|---|---|---|---|---|---|---|---|
| TC-U7-01 | Chính | | | | | | |
| TC-U7-02 | Lỗi | | | | | | |

## U8: Track order

**Người phụ trách:** Nguyễn Thế Châu

| Mã | Loại | Mức độ | Tiền điều kiện | Các bước | Dữ liệu | Kết quả mong đợi | Kết quả |
|---|---|---|---|---|---|---|---|
| TC-U8-01 | Chính | | | | | | |
| TC-U8-02 | Lỗi | | | | | | |

## U9: Submit product review

**Người phụ trách:** Lê Hoàng Việt

| Mã | Loại | Mức độ | Tiền điều kiện | Các bước | Dữ liệu | Kết quả mong đợi | Kết quả |
|---|---|---|---|---|---|---|---|
| TC-U9-01 | Chính | | | | | | |
| TC-U9-02 | Lỗi | | | | | | |

## U10: Visual Try-On

**Người phụ trách:** Phan Hoàng Quân

| Mã | Loại | Mức độ | Tiền điều kiện | Các bước | Dữ liệu | Kết quả mong đợi | Kết quả |
|---|---|---|---|---|---|---|---|
| TC-U10-01 | Chính | | | | | | |
| TC-U10-02 | Lỗi | | | | | | |

## U11: Receive personalized product recommendation

**Người phụ trách:** Phan Hoàng Quân

| Mã | Loại | Mức độ | Tiền điều kiện | Các bước | Dữ liệu | Kết quả mong đợi | Kết quả |
|---|---|---|---|---|---|---|---|
| TC-U11-01 | Chính | | | | | | |
| TC-U11-02 | Lỗi | | | | | | |

## A1: Manage products

**Người phụ trách:** Trần Ngọc Tuấn

| Mã | Loại | Mức độ | Tiền điều kiện | Các bước | Dữ liệu | Kết quả mong đợi | Kết quả |
|---|---|---|---|---|---|---|---|
| TC-A1-01 | Chính | Critical | Đăng nhập tài khoản `STAFF` | 1. Vào `/manage/products`<br>2. Bấm Thêm sản phẩm, nhập thông tin + 2 biến thể<br>3. Lưu | Tên `"Áo sơ mi trắng"`, 2 variant `(M, Trắng)`, `(L, Trắng)` | `201 Created`; tạo sản phẩm, 2 variant và 2 bản ghi `inventory` tương ứng | |
| TC-A1-02 | Lỗi | High | Đăng nhập `STAFF` | Tạo sản phẩm có 2 biến thể trùng `(size, color)` | 2 dòng đều `(M, Đen)` | `409 Conflict` hoặc `400 Bad Request`, không lưu dữ liệu dở dang | |
| TC-A1-03 | Quyền | Critical | Đăng nhập `CUSTOMER` | Gọi `POST /api/v1/products` hoặc truy cập `/manage/products` | Payload sản phẩm hợp lệ | API trả `403 Forbidden`; giao diện hiển thị trang 403 | |
| TC-A1-04 | Chính | High | Có sản phẩm `ACTIVE` | Bấm Ẩn sản phẩm (`PATCH /products/:id/deactivate`) | `productId = 10` | `200 OK`, `status = INACTIVE`, không còn xuất hiện trên `/products` công khai | |

## A2: Manage inventory

**Người phụ trách:** Trần Ngọc Tuấn

| Mã | Loại | Mức độ | Tiền điều kiện | Các bước | Dữ liệu | Kết quả mong đợi | Kết quả |
|---|---|---|---|---|---|---|---|
| TC-A2-01 | Chính | Critical | Đăng nhập `STAFF`, variant có `reserved = 2` | Vào `/manage/inventory`, cập nhật `quantity` mới | `quantity = 50` | `200 OK`, `quantity = 50`, `availableQuantity = 48`, cập nhật ngay ở `GET /products/:id` | |
| TC-A2-02 | Lỗi | High | Đăng nhập `STAFF` | Cập nhật `quantity` là số âm | `quantity = -5` | `400 Bad Request` (`VALIDATION_ERROR`), tồn kho không đổi | |
| TC-A2-03 | Lỗi | Critical | Variant đang có `reserved_quantity = 5` | Cập nhật `quantity` thấp hơn số đang giữ | `quantity = 3` | `409 Conflict`, chặn cập nhật để không vi phạm `reserved_quantity <= quantity` | |
| TC-A2-04 | NFR | Critical | Variant có `quantity = 1, reserved = 0` | 2 transaction gọi đồng thời `reserveStock(conn, [{ variantId, quantity: 1 }])` | 2 đơn đặt cùng lúc món cuối cùng | Đúng 1 đơn thành công (`reserved = 1`); đơn còn lại nhận `409 OUT_OF_STOCK`, không âm kho | |

## A3: Process orders

**Người phụ trách:** Nguyễn Thế Châu

| Mã | Loại | Mức độ | Tiền điều kiện | Các bước | Dữ liệu | Kết quả mong đợi | Kết quả |
|---|---|---|---|---|---|---|---|
| TC-A3-01 | Chính | | | | | | |
| TC-A3-02 | Lỗi | | | | | | |

## A4: Manage promotions

**Người phụ trách:** Lê Hoàng Việt

| Mã | Loại | Mức độ | Tiền điều kiện | Các bước | Dữ liệu | Kết quả mong đợi | Kết quả |
|---|---|---|---|---|---|---|---|
| TC-A4-01 | Chính | | | | | | |
| TC-A4-02 | Lỗi | | | | | | |

## A5: View sales reports

**Người phụ trách:** Lê Hoàng Việt

| Mã | Loại | Mức độ | Tiền điều kiện | Các bước | Dữ liệu | Kết quả mong đợi | Kết quả |
|---|---|---|---|---|---|---|---|
| TC-A5-01 | Chính | | | | | | |
| TC-A5-02 | Lỗi | | | | | | |
