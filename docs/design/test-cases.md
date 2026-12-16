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
| U5 Browse and search product | Trần Ngọc Tuấn | | ☐ |
| U6 Manage shopping cart | Nguyễn Thế Châu | 4 | ☑ |
| U7 Place order and make payment | Nguyễn Thế Châu | 6 | ☑ |
| U8 Track order | Nguyễn Thế Châu | 4 | ☑ |
| U9 Submit product review | Lê Hoàng Việt | | ☐ |
| U10 Visual Try-On | Phan Hoàng Quân | | ☐ |
| U11 Receive personalized product recommendation | Phan Hoàng Quân | | ☐ |
| A1 Manage products | Trần Ngọc Tuấn | | ☐ |
| A2 Manage inventory | Trần Ngọc Tuấn | | ☐ |
| A3 Process orders | Nguyễn Thế Châu | 5 | ☑ |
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
| TC-U5-01 | Chính | | | | | | |
| TC-U5-02 | Lỗi | | | | | | |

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
| TC-A1-01 | Chính | | | | | | |
| TC-A1-02 | Lỗi | | | | | | |

## A2: Manage inventory

**Người phụ trách:** Trần Ngọc Tuấn

| Mã | Loại | Mức độ | Tiền điều kiện | Các bước | Dữ liệu | Kết quả mong đợi | Kết quả |
|---|---|---|---|---|---|---|---|
| TC-A2-01 | Chính | | | | | | |
| TC-A2-02 | Lỗi | | | | | | |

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
