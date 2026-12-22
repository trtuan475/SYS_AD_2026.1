# Test case (16 use case)

> Hạn: CP1 (16/12/2026). Mỗi người viết test case cho use case của mình. Trần Quốc Tuấn gộp vào [Test Plan tổng](../test-plan.md) (cấp độ kiểm thử, NFR, tiêu chí đạt, quản lý lỗi).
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
| U1 Register | Trần Quốc Tuấn | 7 | ☑ |
| U2 Log in | Trần Quốc Tuấn | 10 | ☑ |
| U3 Log out | Trần Quốc Tuấn | 6 | ☑ |
| U4 Update profile | Trần Quốc Tuấn | 7 | ☑ |
| U5 Browse and search product | Trần Ngọc Tuấn | 3 | ☑ |
| U6 Manage shopping cart | Nguyễn Thế Châu | 4 | ☑ |
| U7 Place order and make payment | Nguyễn Thế Châu | 6 | ☑ |
| U8 Track order | Nguyễn Thế Châu | 4 | ☑ |
| U9 Submit product review | Lê Hoàng Việt | 10 | ☑ |
| U10 Visual Try-On | Trần Quốc Tuấn | 4 | ☑ |
| U11 Receive personalized product recommendation | Trần Quốc Tuấn | 5 | ☑ |
| A1 Manage products | Trần Ngọc Tuấn | 4 | ☑ |
| A2 Manage inventory | Trần Ngọc Tuấn | 4 | ☑ |
| A3 Process orders | Nguyễn Thế Châu | 5 | ☑ |
| A4 Manage promotions | Lê Hoàng Việt | 11 | ☑ |
| A5 View sales reports | Lê Hoàng Việt | 6 | ☑ |

## U1: Register

**Người phụ trách:** Trần Quốc Tuấn

| Mã | Loại | Mức độ | Tiền điều kiện | Các bước | Dữ liệu | Kết quả mong đợi | Kết quả |
|---|---|---|---|---|---|---|---|
| TC-U1-01 | Chính | Critical | Chưa có tài khoản với email, username này | 1. Vào `/register`<br>2. Nhập thông tin hợp lệ<br>3. Bấm Đăng ký | username `newuser01`, email `new@test.vn`, mật khẩu `Abc12345`, nhập lại `Abc12345` | 201. Tạo tài khoản role `CUSTOMER`, status `ACTIVE`; `password_hash` bắt đầu bằng `$2b$` (bcrypt), không chứa mật khẩu gốc. Hiện toast thành công, chuyển tới `/login`, ô đăng nhập điền sẵn email | |
| TC-U1-02 | Lỗi | High | Đã có tài khoản email `customer1@test.vn` | Đăng ký với email đã có, viết hoa khác đi | email `Customer1@Test.VN` | 409 `EMAIL_TAKEN`; lỗi hiện dưới ô email; không tạo tài khoản | |
| TC-U1-03 | Lỗi | High | Đã có username `customer1` | Đăng ký với username đã có | username `customer1`, email mới | 409 `USERNAME_TAKEN`; lỗi hiện dưới ô username; không tạo tài khoản | |
| TC-U1-04 | Lỗi | Medium | — | Bỏ trống một trường bắt buộc, hoặc nhập email sai định dạng, rồi bấm Đăng ký | email `abc`; username trống | Báo lỗi ngay tại từng trường; không gửi request (kiểm tra trong tab Network) | |
| TC-U1-05 | Lỗi | Medium | — | Nhập mật khẩu không đủ điều kiện, hoặc ô nhập lại không khớp | `abcdefgh` (thiếu hoa, số); `Abc1234` (7 ký tự); nhập lại `Abc12346` | `PasswordRuleHint` đánh ✗ điều kiện còn thiếu; lỗi "Mật khẩu nhập lại không khớp"; không gửi request | |
| TC-U1-06 | NFR | Critical | — | Gọi thẳng `POST /api/v1/auth/register` (bỏ qua frontend) với dữ liệu sai | username `a b`, mật khẩu `123` | 400 `VALIDATION_ERROR`, `details` có lỗi `username` và `password`: server tự kiểm tra, không dựa vào frontend | |
| TC-U1-07 | Quyền | Critical | — | Gọi thẳng API đăng ký, thêm trường `role` và `status` vào body | `{ ..., "role": "ADMIN", "status": "INACTIVE" }` | 201 nhưng tài khoản tạo ra vẫn là `CUSTOMER`, `ACTIVE`: không ai tự đăng ký thành Admin được | |

## U2: Log in

**Người phụ trách:** Trần Quốc Tuấn

| Mã | Loại | Mức độ | Tiền điều kiện | Các bước | Dữ liệu | Kết quả mong đợi | Kết quả |
|---|---|---|---|---|---|---|---|
| TC-U2-01 | Chính | Critical | Có tài khoản seed `customer1`, `staff1`, `admin1` (mật khẩu trong `backend/.env.example`) | 1. Vào `/login`<br>2. Nhập email và mật khẩu đúng<br>3. Bấm Đăng nhập | `customer1@test.vn` / mật khẩu đúng | 200; cookie `sid` có `HttpOnly`, `SameSite=Lax`; có 1 dòng `user_session` `ACTIVE`, hết hạn sau 30 phút; chuyển tới `/`; Header hiện tên người dùng và giỏ hàng | |
| TC-U2-02 | Chính | High | Có tài khoản seed `customer1`, `staff1`, `admin1` (mật khẩu trong `backend/.env.example`) | Đăng nhập bằng username của Staff, rồi của Admin | `staff1`, `admin1` | Staff vào `/manage/orders`, Admin vào `/manage/reports`; không hiện `CartLink` | |
| TC-U2-03 | Lỗi | Critical | Có tài khoản seed `customer1`, `staff1`, `admin1` (mật khẩu trong `backend/.env.example`) | Đăng nhập sai mật khẩu; lần sau dùng username không tồn tại | `customer1` / `Wrong123`; `khongtontai` / `Abc12345` | Cả hai trả cùng 401 `INVALID_CREDENTIALS` và cùng thông báo (không lộ tài khoản có tồn tại không); ô mật khẩu bị xoá, giữ ô tên đăng nhập; không tạo session | |
| TC-U2-04 | Lỗi | High | Tài khoản `customer2` có `status = 'INACTIVE'` | Đăng nhập với mật khẩu đúng | `customer2` / mật khẩu đúng | 403 `ACCOUNT_INACTIVE`, thông báo "Tài khoản đã bị khoá"; không tạo session | |
| TC-U2-05 | Lỗi | Medium | — | Bấm Đăng nhập khi một hoặc cả hai ô trống (hoặc chỉ có dấu cách) | identifier `   ` | Báo lỗi tại ô trống; không gửi request | |
| TC-U2-06 | Chính | High | Guest, giỏ hàng trống | 1. Mở `/checkout`<br>2. Bị chuyển tới `/login?redirect=/checkout`<br>3. Đăng nhập bằng Customer | `customer1` | Sau khi đăng nhập quay lại đúng `/checkout` | |
| TC-U2-07 | NFR | Critical | Guest | Mở `/login?redirect=//evil.example` rồi đăng nhập | `redirect=//evil.example`, `redirect=https://evil.example` | Không chuyển sang trang ngoài; về `/` (chống open redirect) | |
| TC-U2-08 | NFR | Critical | Đã đăng nhập Customer | 1. Xem bảng `user_session`<br>2. Xem response của `/auth/login` và `/users/me` | — | `session_id` là chuỗi hex 64 ký tự, khác giá trị cookie `sid` (DB chỉ lưu SHA-256); không response nào có `passwordHash` | |
| TC-U2-09 | Lỗi | High | Đã đăng nhập Customer | 1. Sửa `expiry_time` của session thành quá khứ (giả lập 30 phút không hoạt động)<br>2. Bấm vào một trang cần đăng nhập | — | API trả 401 `SESSION_EXPIRED`; session chuyển `EXPIRED`; frontend về `/login` với thông báo "Phiên đăng nhập đã hết hạn" | |
| TC-U2-10 | Chính | Medium | Đã đăng nhập Customer | Gọi `GET /users/me` lúc 0 phút, 20 phút, rồi 45 phút sau khi đăng nhập | — | Cả 3 lần đều 200: mỗi lần hoạt động đẩy hạn session thêm 30 phút | |

## U3: Log out

**Người phụ trách:** Trần Quốc Tuấn

| Mã | Loại | Mức độ | Tiền điều kiện | Các bước | Dữ liệu | Kết quả mong đợi | Kết quả |
|---|---|---|---|---|---|---|---|
| TC-U3-01 | Chính | Critical | Đã đăng nhập Customer | 1. Mở menu tài khoản, chọn Đăng xuất<br>2. Bấm "Đăng xuất" trong hộp thoại | — | 204; session chuyển `INVALIDATED`; cookie `sid` bị xoá; chuyển tới `/login`; Header về trạng thái Guest; toast "Đã đăng xuất" | |
| TC-U3-02 | Lỗi | Medium | Đã đăng nhập | Mở hộp thoại Đăng xuất, bấm "Huỷ" (lần sau nhấn Esc) | — | Hộp thoại đóng, vẫn ở trang cũ, vẫn đăng nhập; không gọi API logout | |
| TC-U3-03 | NFR | Critical | Đã đăng nhập; chép lại giá trị cookie `sid` trước khi đăng xuất | 1. Đăng xuất<br>2. Gọi `GET /api/v1/users/me` kèm cookie `sid` cũ (curl) | cookie `sid` cũ | 401: session đã huỷ ở server, cookie cũ không dùng lại được | |
| TC-U3-04 | Chính | Medium | Cùng tài khoản đăng nhập ở 2 trình duyệt A và B | Đăng xuất ở A | — | A về `/login`; B vẫn dùng bình thường (chỉ huỷ session của A) | |
| TC-U3-05 | Lỗi | Medium | Đã đăng nhập | Tắt mạng (DevTools Offline), bấm "Đăng xuất" | — | Hộp thoại vẫn mở, báo "Không đăng xuất được, thử lại"; frontend vẫn coi là đang đăng nhập | |
| TC-U3-06 | Lỗi | Low | Guest, không có cookie `sid` | Gọi thẳng `POST /api/v1/auth/logout` | — | 204, không lỗi | |

## U4: Update profile

**Người phụ trách:** Trần Quốc Tuấn

| Mã | Loại | Mức độ | Tiền điều kiện | Các bước | Dữ liệu | Kết quả mong đợi | Kết quả |
|---|---|---|---|---|---|---|---|
| TC-U4-01 | Chính | High | Đã đăng nhập Customer | 1. Menu tài khoản → Hồ sơ<br>2. Sửa họ tên, số điện thoại, địa chỉ<br>3. Bấm Lưu thay đổi | `Nguyễn Văn A`, `0912345678`, `1 Đại Cồ Việt, Hà Nội` | Form hiện đúng dữ liệu cũ khi mở; 200; DB cập nhật, `updated_at` đổi; tên mới hiện trên Header; toast "Đã lưu thay đổi" | |
| TC-U4-02 | Lỗi | High | Đang ở `/profile` | Nhập dữ liệu sai rồi bấm Lưu | họ tên `A`; số điện thoại `12345`; địa chỉ 501 ký tự | Lỗi hiện tại từng trường; không gửi request; dữ liệu trong DB không đổi | |
| TC-U4-03 | Chính | Medium | Đang ở `/profile` | Bấm "Đổi ảnh", chọn ảnh hợp lệ | `avatar.png` 500 KB | 200; ảnh mới hiện ở trang hồ sơ và Header; `user.avatar` trỏ tới file mới | |
| TC-U4-04 | Lỗi | Medium | Đang ở `/profile` | Chọn file sai loại hoặc quá lớn; lần sau gọi thẳng API với file `.exe` đổi đuôi thành `.png` | `anh.gif`; `anh.jpg` 3 MB; `virus.png` (thực chất là .exe) | Frontend báo lỗi, không gửi với 2 file đầu; API trả 400 `INVALID_FILE_TYPE` với file thứ ba; ảnh cũ giữ nguyên | |
| TC-U4-05 | Quyền | Critical | Đã đăng nhập Customer A (userId 5); có Customer B (userId 6) | Gọi thẳng `PUT /api/v1/users/me` kèm thêm `userId`, `email`, `role` | `{ "fullName": "Test", "userId": 6, "email": "x@x.vn", "role": "ADMIN" }` | 200 nhưng chỉ hồ sơ của A đổi họ tên; email, role của A giữ nguyên; hồ sơ B không đổi | |
| TC-U4-06 | Quyền | High | Guest | Mở `/profile`; gọi thẳng `GET /api/v1/users/me` | — | Trang chuyển tới `/login?redirect=/profile`; API trả 401 `UNAUTHENTICATED` | |
| TC-U4-07 | Lỗi | Low | Đang ở `/profile` | Thử sửa ô email; không đổi gì rồi xem nút Lưu | — | Ô email chỉ đọc, có chú thích "Không thể thay đổi"; nút Lưu bị khoá khi chưa sửa gì | |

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
| TC-U6-01 | Chính | Critical | Customer đã đăng nhập; biến thể sản phẩm còn hàng | 1. Mở trang sản phẩm. 2. Chọn size/màu và số lượng hợp lệ. 3. Chọn Add to Cart. 4. Mở giỏ hàng. | `variantId=VAR-001`, `quantity=2` | Giỏ hàng có đúng biến thể và số lượng; đơn giá lấy từ giá hiện tại của biến thể; tổng dòng và tổng giỏ được tính chính xác. | |
| TC-U6-02 | Lỗi | High | Customer đã đăng nhập; biến thể không đủ tồn kho | 1. Chọn biến thể. 2. Nhập số lượng lớn hơn tồn kho. 3. Chọn Add to Cart. | Tồn kho `3`, yêu cầu `5` | Hệ thống từ chối cập nhật, hiển thị thông báo số lượng khả dụng; dữ liệu giỏ không bị thay đổi. | |
| TC-U6-03 | Chính | High | Giỏ đã có sản phẩm | 1. Mở giỏ. 2. Thay đổi quantity. 3. Lưu thay đổi. | Quantity từ `2` thành `3` | Hệ thống kiểm tra lại tồn kho, lưu số lượng mới và tính lại line total/cart total. | |
| TC-U6-04 | Lỗi | Medium | Customer A đã đăng nhập; cart thuộc Customer B | Gửi request sửa cart item của Customer B bằng ID đoán được. | `cartItemId` của người khác | Backend từ chối truy cập (403 hoặc 404 theo quy ước API); cart của Customer B không thay đổi. | |


## U7: Place order and make payment

**Người phụ trách:** Nguyễn Thế Châu

| Mã | Loại | Mức độ | Tiền điều kiện | Các bước | Dữ liệu | Kết quả mong đợi | Kết quả |
|---|---|---|---|---|---|---|---|
| TC-U7-01 | Chính | Critical | Customer đăng nhập; cart hợp lệ; tồn kho đủ; gateway được cấu hình | 1. Vào Checkout. 2. Nhập địa chỉ giao hàng. 3. Chọn VNPay hoặc MoMo. 4. Xác nhận đặt hàng. 5. Hoàn tất thanh toán trên sandbox. 6. Backend nhận IPN hợp lệ. | Cart có 2 items; địa chỉ hợp lệ; payment gateway `VNPAY` | Tạo order `PENDING`, reserve stock; lưu payment attempt và merchant reference. Sau IPN hợp lệ, payment thành `SUCCESS`, order thành `CONFIRMED`, reserved stock được commit và cart được xóa trong transaction. | |
| TC-U7-02 | Lỗi | Critical | Customer đăng nhập; cart có item vượt tồn kho hiện tại | Thực hiện checkout với cart không còn đủ stock. | Cart quantity `4`, available stock `2` | Checkout bị từ chối; không tạo order/payment attempt và không giữ stock một phần. | |
| TC-U7-03 | Lỗi | Critical | Order đang `PENDING`; payment gateway trả kết quả thất bại đã xác minh | Thực hiện thanh toán và để gateway gửi IPN thất bại hợp lệ. | Gateway `MOMO`; result `FAILED` | Payment attempt thành `FAILED`; order vẫn `PENDING` trong thời hạn cho phép retry; cart không bị xóa và reserved stock vẫn được giữ theo chính sách timeout. | |
| TC-U7-04 | Lỗi | Critical | Có payment attempt hợp lệ; IPN signature không hợp lệ | Gửi IPN với chữ ký sai hoặc amount không khớp. | Sai HMAC hoặc amount khác order amount | Backend từ chối callback; không đổi payment/order status; không commit stock; ghi log phục vụ điều tra. | |
| TC-U7-05 | Lỗi | High | Một IPN `SUCCESS` đã được xử lý | Gửi lại cùng IPN nhiều lần. | Cùng merchant reference/provider transaction reference | Xử lý idempotent; không tạo payment trùng, không commit stock hoặc xóa cart lần thứ hai. | |
| TC-U7-06 | Lỗi | High | Order đã hết hạn và đã bị hủy/release stock | Gửi IPN `SUCCESS` đến muộn cho order đã hết hạn. | Expired order + late success callback | Không tự chuyển order về `CONFIRMED`; ghi nhận giao dịch thành công để reconciliation/refund theo quy trình riêng. | |


## U8: Track order

**Người phụ trách:** Nguyễn Thế Châu

| Mã | Loại | Mức độ | Tiền điều kiện | Các bước | Dữ liệu | Kết quả mong đợi | Kết quả |
|---|---|---|---|---|---|---|---|
| TC-U8-01 | Chính | High | Customer đã đăng nhập và có order của mình | 1. Mở My Orders. 2. Chọn một order. 3. Mở Track Order. | `orderId` thuộc Customer hiện tại | Hiển thị order status, shipment status, carrier, tracking number và ETA nếu dữ liệu có sẵn. | |
| TC-U8-02 | Lỗi | High | Customer đã đăng nhập nhưng order ID không tồn tại | Mở trang tracking với order ID không hợp lệ. | `orderId=NOT-FOUND` | Backend trả lỗi not found phù hợp; giao diện hiển thị thông báo không tìm thấy đơn. | |
| TC-U8-03 | Quyền | Critical | Customer A và Customer B đều có tài khoản; order thuộc Customer B | Customer A gọi API tracking với order ID của Customer B. | `orderId` của Customer B | Backend từ chối truy cập (403 hoặc 404 theo quy ước bảo mật); không tiết lộ thông tin đơn hoặc địa chỉ giao hàng. | |
| TC-U8-04 | Chính | Medium | Order đã được chuyển sang `SHIPPING`; shipment có tracking data | Staff cập nhật tracking; Customer tải lại trang tracking. | Carrier, tracking number, shipment status | Trang hiển thị thông tin tracking mới nhất; khi shipment `DELIVERED`, hiển thị thời điểm giao hàng nếu có. | |


## U9: Submit product review

**Người phụ trách:** Lê Hoàng Việt (đã kiểm tra lại 17/12/2026)

| Mã | Loại | Mức độ | Tiền điều kiện | Các bước | Dữ liệu | Kết quả mong đợi | Kết quả |
|---|---|---|---|---|---|---|---|
| TC-U9-01 | Chính | Critical | `customer1` có đơn `DELIVERED` chứa sản phẩm P, chưa đánh giá P | 1. Vào `/orders/:id/review`<br>2. Bấm "Viết đánh giá" ở P<br>3. Chọn 4 sao, nhập nhận xét<br>4. Bấm Gửi | rating 4, comment `Vải đẹp, đúng size` | 201; review lưu với `status = APPROVED`; dòng P chuyển "Đã đánh giá"; review hiện ở ProductReviewList của P, điểm trung bình cập nhật | |
| TC-U9-02 | Lỗi | High | Đơn chứa P đang `SHIPPING` | Gọi thẳng `POST /api/v1/reviews` cho P | `{ productId: P, rating: 5 }` | 409 `REVIEW_NOT_ELIGIBLE`; không tạo review. Trên giao diện dòng P hiện "Chỉ đánh giá được khi đơn đã giao" | |
| TC-U9-03 | Lỗi | Medium | Như TC-U9-01, đã đánh giá P một lần | Gửi đánh giá P lần nữa | rating 5 | 409 `REVIEW_ALREADY_EXISTS`; vẫn chỉ có 1 review của `customer1` cho P | |
| TC-U9-04 | Lỗi | Medium | Như TC-U9-01 | 1. Không chọn sao, bấm Gửi<br>2. Gọi thẳng API với rating ngoài 1–5 hoặc comment > 1.000 ký tự | rating `0`, `6`; comment 1.001 ký tự | Bước 1: lỗi "Vui lòng chọn số sao", không gửi request. Bước 2: 400 `VALIDATION_ERROR` | |
| TC-U9-05 | NFR | Critical | Như TC-U9-01 | Gửi comment chứa mã HTML, rồi mở ProductPage của P | `<b>Đẹp</b><script>alert(1)</script>` | Không có hộp alert ở ProductPage hay trang nào khác; comment lưu không còn thẻ HTML (không còn `<b>` hay `<script>`) | |
| TC-U9-06 | Quyền | High | `customer2` không mua P; `staff1` đã đăng nhập | 1. `customer2` mở `/orders/<đơn của customer1>/review`<br>2. `staff1` gọi `POST /api/v1/reviews` | — | Bước 1: 404 (không lộ đơn của người khác). Bước 2: 403 `FORBIDDEN` | |
| TC-U9-07 | Quyền | High | Chưa đăng nhập | Gọi `POST /api/v1/reviews` và `GET /api/v1/reviews/eligibility?orderId=1` | `{ productId: 1, rating: 5 }` | Cả hai trả 401 `UNAUTHENTICATED`; không tạo review | |
| TC-U9-08 | Chính | High | Sản phẩm P có 12 review `APPROVED` (6 review 5 sao, 4 review 4 sao, 2 review 3 sao) và 1 review `REJECTED` | Guest mở `/products/:id` của P, xem ProductReviewList, sang trang 2 | — | Điểm trung bình 4,3 và "(12 đánh giá)"; các thanh tỉ lệ khớp `ratingCounts`; mỗi trang 10 review, trang 2 có 2 review; review `REJECTED` không hiện; response chỉ có `authorName`, không có email | |
| TC-U9-09 | Lỗi | Medium | Như TC-U9-01 | Gửi 2 request `POST /api/v1/reviews` cùng lúc cho P | rating 5 | Một request 201, request còn lại 409 `REVIEW_ALREADY_EXISTS` (ràng buộc UNIQUE `user_id, product_id`); không có lỗi 500; DB chỉ có 1 review | |
| TC-U9-10 | Chính | Low | `customer1` có đơn A `DELIVERED` và đơn B `PENDING` đều chứa P, chưa đánh giá P | 1. Mở `/orders/<B>/review`<br>2. Gọi `POST /api/v1/reviews` cho P | rating 5 | Bước 1: dòng P hiện "Chỉ đánh giá được khi đơn đã giao" (`ORDER_NOT_DELIVERED`). Bước 2: 201, vì khách có đơn `DELIVERED` khác chứa P (hợp đồng C4 kiểm tra theo sản phẩm) | |

## U10: Visual Try-On

**Người phụ trách:** Trần Quốc Tuấn

| Mã | Loại | Mức độ | Tiền điều kiện | Các bước | Dữ liệu | Kết quả mong đợi | Kết quả |
|---|---|---|---|---|---|---|---|
| TC-U10-01 | Chính | Critical | Guest hoặc Customer ở `/products/:id` | 1. Bấm "Thử đồ ảo"<br>2. Chọn ảnh hợp lệ<br>3. Bấm "Tạo ảnh thử" | ảnh chân dung `.jpg` 1 MB | Hiện ảnh preview trong ≤ 10 giây; bảng `try_on_session` có 1 dòng `COMPLETED` (user_id NULL nếu là Guest) | |
| TC-U10-02 | Lỗi | High | Như TC-U10-01 | Chọn file sai loại hoặc quá lớn | `.gif`; `.jpg` 6 MB | Báo lỗi ngay ở trình duyệt (`showUploadError`), không gửi request. Gọi thẳng API: 400 `INVALID_IMAGE` / `IMAGE_TOO_LARGE` | |
| TC-U10-03 | Lỗi | High | Dịch vụ tạo ảnh lỗi hoặc chậm (giả lập) | Tạo ảnh thử | — | Sau tối đa 10 giây hiện lỗi và nút "Thử lại"; `try_on_session` ghi `FAILED`; trang vẫn dùng được | |
| TC-U10-04 | NFR | Critical | Đã tạo ảnh thử thành công | Kiểm tra DB, thư mục upload và log server | — | Không có ảnh người dùng hay ảnh preview nào được lưu (bảng, thư mục `uploads/`, log); chỉ có dòng `try_on_session` | |

## U11: Receive personalized product recommendation

**Người phụ trách:** Trần Quốc Tuấn

| Mã | Loại | Mức độ | Tiền điều kiện | Các bước | Dữ liệu | Kết quả mong đợi | Kết quả |
|---|---|---|---|---|---|---|---|
| TC-U11-01 | Chính | Critical | `customer1` đã xem 3 sản phẩm danh mục Áo thun, mua 1 sản phẩm danh mục Quần jean trong 90 ngày | Vào `/` | — | `source = PERSONALIZED`; danh sách ưu tiên Áo thun và Quần jean; không có sản phẩm `customer1` đã mua; chỉ sản phẩm ACTIVE còn hàng | |
| TC-U11-02 | Chính | High | Guest mới, chưa có cookie `vid` | Vào `/` | — | Server đặt cookie `vid` (HttpOnly); `source = BEST_SELLERS`, tiêu đề "Sản phẩm bán chạy" | |
| TC-U11-03 | Chính | Medium | Guest có cookie `vid` | 1. Mở 2 trang sản phẩm danh mục Áo khoác<br>2. Quay lại `/` | — | Mỗi lần mở ProductPage ghi 1 dòng `VIEW` với `visitor_id`; trang chủ chuyển sang `PERSONALIZED`, có Áo khoác | |
| TC-U11-04 | Lỗi | High | Recommendation API lỗi 500 hoặc trả chậm hơn 2 giây (giả lập) | Vào `/` | — | Ẩn RecommendationSection; HeroBanner và danh mục vẫn hiển thị bình thường | |
| TC-U11-05 | NFR | High | DB có ≥ 10.000 dòng `customer_activity` | Gọi `GET /api/v1/recommendations` 20 lần | — | Thời gian phản hồi p95 ≤ 2 giây (NFR 3.5) | |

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
| TC-A3-01 | Chính | High | Staff đã đăng nhập và có quyền xử lý đơn; tồn tại các order | 1. Mở Order Management. 2. Xem danh sách order. 3. Chọn một order. 4. Xem chi tiết. | Filter status `CONFIRMED` | Hiển thị danh sách và chi tiết order phù hợp; thông tin khách hàng, items, tổng tiền và trạng thái chính xác theo quyền. | |
| TC-A3-02 | Chính | Critical | Order có trạng thái `CONFIRMED`; Staff có quyền cập nhật; shipment chưa tồn tại | 1. Chọn order. 2. Cập nhật trạng thái sang `SHIPPING`. 3. Nhập carrier/tracking nếu có. | `CONFIRMED → SHIPPING`, carrier và tracking number | Backend kiểm tra transition, cập nhật trạng thái và tạo shipment trong cùng transaction; chỉ có một shipment cho mỗi order. | |
| TC-A3-03 | Chính | High | Order đang `SHIPPING`; shipment tồn tại | Staff cập nhật trạng thái giao hàng thành `DELIVERED`. | `shipmentStatus=DELIVERED` | Shipment được cập nhật; `delivered_at` được ghi nhận; trạng thái order được đồng bộ theo state machine. | |
| TC-A3-04 | Lỗi | High | Order đang `PENDING` vì khách chưa thanh toán thành công | Staff cố chuyển trực tiếp order sang `SHIPPING` hoặc `CONFIRMED`. | `PENDING → SHIPPING` | Backend từ chối transition (409); order và shipment không thay đổi. Order chỉ được xác nhận qua payment callback hợp lệ. | |
| TC-A3-05 | Quyền | Critical | Customer đã đăng nhập; tồn tại order | Customer gọi endpoint quản trị cập nhật order status. | Role `CUSTOMER` | Backend trả 403; không cập nhật order/shipment và không tạo shipment. | |


## A4: Manage promotions

**Người phụ trách:** Lê Hoàng Việt (đã kiểm tra lại 17/12/2026)

| Mã | Loại | Mức độ | Tiền điều kiện | Các bước | Dữ liệu | Kết quả mong đợi | Kết quả |
|---|---|---|---|---|---|---|---|
| TC-A4-01 | Chính | Critical | `admin1` đã đăng nhập | 1. Vào `/manage/promotions`<br>2. Bấm "+ Tạo khuyến mãi"<br>3. Nhập thông tin hợp lệ, bấm Lưu | mã `sale10` (tự thành `SALE10`), 10%, đơn tối thiểu 200.000 ₫, hôm nay → +7 ngày, áp dụng mọi sản phẩm | 201; khuyến mãi hiện trong bảng với trạng thái `RUNNING`; Customer có giỏ từ 200.000 ₫ dùng `SALE10` ở Checkout được giảm 10% | |
| TC-A4-02 | Lỗi | High | Như TC-A4-01 | Nhập khoảng ngày hoặc giá trị sai, bấm Lưu | endDate trước startDate; PERCENTAGE 150; mã `AB` | Lỗi hiện dưới từng trường (`displayErrors`), không lưu. Gọi thẳng API: 400 `VALIDATION_ERROR` | |
| TC-A4-03 | Lỗi | Medium | Đã có mã `SALE10` | Tạo khuyến mãi mới với mã `SALE10` | — | 409 `PROMO_CODE_TAKEN`, lỗi dưới ô mã | |
| TC-A4-04 | Chính | High | `SALE10` đang chạy | Gạt Switch tắt `SALE10`, rồi Customer áp mã ở Checkout | — | Trạng thái thành `INACTIVE`; áp mã trả 400 `PROMO_INACTIVE`; đơn đã đặt trước đó giữ nguyên số tiền giảm | |
| TC-A4-05 | Chính | High | Khuyến mãi `JEAN50K` chỉ áp dụng sản phẩm Quần jean, FIXED_AMOUNT 50.000 ₫ | Customer có giỏ chỉ gồm Áo thun áp mã `JEAN50K`; sau đó thêm Quần jean rồi áp lại | — | Lần 1: 400 `PROMO_NOT_APPLICABLE`. Lần 2: giảm 50.000 ₫ (không quá tổng tiền Quần jean trong giỏ) | |
| TC-A4-06 | Quyền | Critical | `staff1` đã đăng nhập | 1. Mở `/manage/promotions`<br>2. Gọi thẳng `POST /api/v1/admin/promotions` | — | Bước 1: ForbiddenPage, OpsSidebar không có mục Khuyến mãi. Bước 2: 403 `FORBIDDEN` | |
| TC-A4-07 | Chính | Medium | `SALE10` đang chạy (đơn tối thiểu 200.000 ₫); giỏ của `customer1` từ 200.000 ₫ | `customer1` nhập ` sale10 ` (chữ thường, có khoảng trắng đầu cuối) ở Checkout, bấm "Áp dụng" | ` sale10 ` | 200; áp dụng như `SALE10` (so khớp không phân biệt hoa thường, bỏ khoảng trắng đầu cuối) | |
| TC-A4-08 | Lỗi | High | `SALE10` có đơn tối thiểu 200.000 ₫; giỏ của `customer1` 150.000 ₫ | Áp `SALE10` ở Checkout | — | 400 `PROMO_MIN_ORDER` kèm `minOrderValue = 200000`, `subtotal = 150000`; không giảm giá | |
| TC-A4-09 | Lỗi | High | `OLD10` có `endDate` hôm qua, `NEW10` có `startDate` ngày mai, cả hai đang bật | Customer lần lượt áp `OLD10` rồi `NEW10` | — | `OLD10`: 400 `PROMO_EXPIRED`. `NEW10`: 400 `PROMO_NOT_STARTED`. Bảng quản lý hiện `EXPIRED` và `SCHEDULED` tương ứng | |
| TC-A4-10 | Chính | Medium | `SALE10` (10%) đang chạy, không có đơn tối thiểu | Giỏ 3 sản phẩm giá 111.111 ₫ (tổng 333.333 ₫), áp `SALE10`, đặt hàng | — | `discountAmount = 33.333` (làm tròn xuống, không phải 33.334); đơn lưu `discount_amount = 33.333`; phí vận chuyển không bị giảm | |
| TC-A4-11 | Chính | Medium | `JEAN50K` đang áp dụng cho sản phẩm Quần jean | 1. `admin1` bấm Sửa `JEAN50K`, bỏ hết sản phẩm trong ProductMultiSelect, bấm Lưu<br>2. Customer có giỏ chỉ gồm Áo thun áp `JEAN50K` | — | Bước 1: 200, `productIds = []`. Bước 2: áp thành công (mã áp cho mọi sản phẩm nên không còn `PROMO_NOT_APPLICABLE`) | |

## A5: View sales reports

**Người phụ trách:** Lê Hoàng Việt (đã kiểm tra lại 17/12/2026)

| Mã | Loại | Mức độ | Tiền điều kiện | Các bước | Dữ liệu | Kết quả mong đợi | Kết quả |
|---|---|---|---|---|---|---|---|
| TC-A5-01 | Chính | Critical | Seed: 3 đơn `DELIVERED`/`CONFIRMED` tổng 1.500.000 ₫ và 1 đơn `CANCELLED` 400.000 ₫ trong 01–07/12/2026 | 1. `admin1` vào `/manage/reports`<br>2. Chọn REVENUE_SUMMARY, 01/12–07/12<br>3. Bấm "Tạo báo cáo" | — | Doanh thu 1.500.000 ₫, 3 đơn, giá trị TB 500.000 ₫; đơn huỷ không được tính; biểu đồ có đủ 7 ngày (ngày không có đơn là 0) | |
| TC-A5-02 | Lỗi | High | Như TC-A5-01 | Chọn startDate sau endDate, hoặc khoảng hơn 366 ngày | 07/12 → 01/12 | Lỗi dưới DateRangePicker, không gửi request. Gọi thẳng API: 400 `VALIDATION_ERROR` | |
| TC-A5-03 | Chính | High | Một đơn `CONFIRMED` gồm áo 60.000 ₫ và quần 40.000 ₫, giảm 10.000 ₫, phí giao hàng 30.000 ₫ | Tạo lần lượt REVENUE_SUMMARY, TOP_PRODUCTS, CATEGORY_BREAKDOWN | — | Doanh thu thuần hàng hóa 90.000 ₫, phí giao hàng 30.000 ₫, tổng giá trị đơn 120.000 ₫; áo 54.000 ₫, quần 36.000 ₫; TOP_PRODUCTS xếp theo số lượng bán giảm dần; tổng theo danh mục bằng 90.000 ₫, tỷ trọng xấp xỉ 100% (lệch do làm tròn, tối đa 0,1 mỗi dòng) | |
| TC-A5-04 | Lỗi | Medium | Không có đơn đã thanh toán trong khoảng chọn | Tạo báo cáo 01/01–02/01/2026 | — | Hiện EmptyState "Không có đơn đã thanh toán trong khoảng này", không lỗi | |
| TC-A5-05 | Quyền | Critical | `staff1` đã đăng nhập | 1. Mở `/manage/reports`<br>2. Gọi thẳng `GET /api/v1/admin/reports/sales`<br>3. Chưa đăng nhập, gọi thẳng cùng API | — | Bước 1: ForbiddenPage. Bước 2: 403 `FORBIDDEN`. Bước 3: 401 `UNAUTHENTICATED` | |
| TC-A5-06 | Chính | High | Đơn X tạo lúc 23:30 giờ Việt Nam ngày 07/12/2026 (16:30 UTC) và đơn Y tạo lúc 00:30 giờ Việt Nam ngày 08/12/2026 (17:30 UTC ngày 07/12), cả hai `CONFIRMED`, mỗi đơn 100.000 ₫ | Tạo REVENUE_SUMMARY cho 07/12–07/12 | — | Chỉ đơn X được tính (1 đơn, 100.000 ₫); đơn Y thuộc ngày 08/12 theo giờ Việt Nam dù vẫn là ngày 07/12 theo UTC | |
