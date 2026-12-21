# Nghiên cứu tích hợp thanh toán: VNPay và MoMo Sandbox

## 1. Thiết kế tích hợp chung

### 1.1. Luồng checkout đề xuất

1. Khách hàng gửi thông tin checkout và chọn `VNPAY` hoặc `MOMO`.
2. Backend kiểm tra giỏ hàng, giá, thông tin giao hàng và tồn kho.
3. Backend yêu cầu giữ hàng thông qua module quản lý tồn kho do Trần Ngọc Tuấn phụ trách, tạo đơn hàng với trạng thái `PENDING` và tạo bản ghi thanh toán cũng ở trạng thái `PENDING`.
4. Backend tạo mã tham chiếu giao dịch duy nhất của merchant, lưu mã này trước khi chuyển hướng khách hàng và gửi yêu cầu thanh toán có chữ ký.
5. Backend trả URL thanh toán của nhà cung cấp cho frontend.
6. Frontend chuyển hướng trình duyệt đến URL đó.
7. Khách hàng hoàn tất hoặc hủy thanh toán trên trang của nhà cung cấp.
8. Nhà cung cấp gửi IPN trực tiếp đến backend.
9. Backend xác minh chữ ký, kiểm tra mã tham chiếu đơn hàng, số tiền, nhà cung cấp/đơn vị tiền tệ và trạng thái thanh toán hiện tại; sau đó cập nhật payment/order trong một transaction của cơ sở dữ liệu.
10. Trình duyệt được chuyển hướng về trang kết quả. Frontend phải truy vấn backend để lấy trạng thái payment/order thực tế đã được lưu.

```text
Khách hàng     Frontend       FastAPI           Database       VNPay / MoMo
    |              |               |                |                |
    |-- Checkout ->|               |                |                |
    |              |-- POST ------>|                |                |
    |              |               |-- tạo order/payment ----------->|
    |              |               |-- tạo signed request ---------->|
    |              |               |<--------- payUrl ---------------|
    |              |<-- payUrl ----|                |                |
    |<----- Trình duyệt chuyển đến trang thanh toán của provider ---->|
    |              |               |                |                |
    |<---------------- Khách hàng hoàn tất thanh toán -------------->|
    |              |               |<------ IPN callback ------------|
    |              |               |-- xác minh chữ ký và dữ liệu     |
    |              |               |-- cập nhật payment/order ------>|
    |              |<-- redirect --|                |                |
    |              |-- GET trạng thái order ------->|                |
    |              |<-- trạng thái đã lưu ----------|                |
```

### 1.2. Trạng thái cục bộ và quy tắc nhất quán

Các trạng thái payment được sử dụng:

- `PENDING`: yêu cầu thanh toán đã được tạo nhưng chưa có kết quả cuối cùng đã xác minh và xử lý.
- `SUCCESS`: nhà cung cấp xác nhận thanh toán thành công và callback đã vượt qua các bước kiểm tra.
- `FAILED`: nhà cung cấp xác nhận thanh toán thất bại/bị hủy, hoặc lần thử thanh toán được đóng với kết quả không thành công sau khi đối soát.

Bảng `payment` chỉ sử dụng đúng ba trạng thái: `PENDING`, `SUCCESS` và `FAILED`. Checkout hết hạn được xử lý bởi quy trình timeout/hủy đơn hàng, không bổ sung trạng thái payment thứ tư. Hoàn tiền là một nghiệp vụ/bản ghi refund riêng (nếu triển khai), không phải một giá trị mới của `payment.payment_status`.

Các trạng thái order theo thiết kế dự án:

`PENDING → CONFIRMED → SHIPPING → DELIVERED`

`PENDING → CANCELLED`

Khi thanh toán thành công, thông thường order chuyển từ `PENDING` sang `CONFIRMED`. Thanh toán thất bại không được làm order chuyển sang `CONFIRMED`. Nếu state machine đã thống nhất của nhóm quy định chi tiết hơn thì phải tuân theo state machine đó.

**Yêu cầu đảm bảo nhất quán**

- Lưu số tiền dự kiến, mã tham chiếu giao dịch của merchant và mã request của nhà cung cấp (nếu có) trước khi chuyển hướng khách hàng.
- So sánh số tiền trong callback với số tiền dự kiến đã lưu; tuyệt đối không tin số tiền do trình duyệt gửi lên.
- Xác minh chữ ký của nhà cung cấp trước khi thay đổi dữ liệu nghiệp vụ.
- Xử lý callback theo cơ chế idempotent. Callback lặp lại của một giao dịch đã xử lý không được tạo order/payment trùng hoặc commit tồn kho nhiều lần.
- Dùng database transaction và row lock/optimistic version check khi thay đổi trạng thái payment/order.
- Không cho phép callback thất bại đến muộn ghi đè một giao dịch đã được xác nhận thành công.
- Không giải phóng tồn kho đã giữ chỉ vì trình duyệt quay về trang báo thanh toán thất bại. Chỉ áp dụng chính sách timeout/hủy đã thống nhất sau khi đối soát trạng thái provider.
- Lưu mã giao dịch của provider, thời điểm callback và kết quả callback đã được loại bỏ dữ liệu nhạy cảm để phục vụ xử lý sự cố. Không ghi secret key hoặc thông tin xác thực thanh toán nhạy cảm đầy đủ vào log.

## 2. Tích hợp VNPay

### 2.1. Thông tin Sandbox

| Thành phần | Giá trị |
|---|---|
| URL thanh toán Sandbox | `https://sandbox.vnpayment.vn/paymentv2/vpcpay.html` |
| Phiên bản API sử dụng | `2.1.0` |
| Phương thức HTTP khi chuyển hướng thanh toán | `GET` |
| Mã merchant | `vnp_TmnCode` |
| Khóa bí mật ký | `vnp_HashSecret` |
| Thuật toán chữ ký | HMAC-SHA512 (VNPay khuyến nghị cho API 2.1.0) |
| Return URL | URL frontend/backend của merchant được cấu hình trong `vnp_ReturnUrl` |
| IPN URL | Endpoint HTTPS công khai được cấu hình cho merchant |

Merchant cần thông tin kết nối Sandbox (`vnp_TmnCode` và `vnp_HashSecret`). Tài liệu VNPay cung cấp quy trình đăng ký Sandbox. Sử dụng thông tin xác thực được cấp cho dự án/nhóm; không đưa thông tin production vào môi trường development.

### 2.2. Tạo yêu cầu thanh toán và chuyển hướng

Luồng thanh toán tiêu chuẩn của VNPay không yêu cầu merchant gọi một REST endpoint tạo payment trước. Backend merchant tự tạo URL thanh toán gồm các tham số `vnp_*` cần thiết và chữ ký, sau đó chuyển hướng khách hàng đến URL đó.

Các trường request quan trọng:

| Tham số | Ý nghĩa / lưu ý triển khai |
|---|---|
| `vnp_Version` | Sử dụng `2.1.0`. |
| `vnp_Command` | Sử dụng `pay` để thanh toán. |
| `vnp_TmnCode` | Mã terminal của merchant do VNPay cấp. |
| `vnp_Amount` | Số tiền VND nhân 100. Ví dụ 150.000 VND được gửi là `15000000`. |
| `vnp_CurrCode` | `VND`. |
| `vnp_TxnRef` | Mã tham chiếu giao dịch duy nhất do merchant tạo. Không tái sử dụng mã này. |
| `vnp_OrderInfo` | Mô tả ngắn về khoản thanh toán. |
| `vnp_OrderType` | Mã danh mục sản phẩm được VNPay chấp nhận. |
| `vnp_Locale` | `vn` hoặc `en`. |
| `vnp_ReturnUrl` | URL trình duyệt khách hàng quay về. |
| `vnp_IpAddr` | Địa chỉ IP khách hàng theo yêu cầu tích hợp. |
| `vnp_CreateDate` | Thời gian tạo theo định dạng `yyyyMMddHHmmss` (GMT+7). |
| `vnp_ExpireDate` | Thời gian hết hạn theo định dạng `yyyyMMddHHmmss` (GMT+7), nếu sử dụng. |
| `vnp_SecureHash` | Chữ ký HMAC-SHA512 trên chuỗi tham số chuẩn hóa. |

**Quy trình**

1. Tạo và lưu order/payment cục bộ với trạng thái `PENDING`.
2. Tạo mã merchant duy nhất cho `vnp_TxnRef`, lưu vào `payment.merchant_transaction_ref` trước khi chuyển hướng và liên kết mã này với payment/order nội bộ.
3. Tạo các tham số bắt buộc dựa trên số tiền order đã lưu.
4. Sắp xếp tham số theo tên tăng dần và tạo chuỗi ký chính xác theo sample VNPay API 2.1.0.
5. Tính HMAC-SHA512 bằng `vnp_HashSecret`.
6. Thêm chữ ký dạng hexadecimal vào `vnp_SecureHash`.
7. URL-encode query parameters đúng cách và trả URL VNPay hoàn chỉnh cho frontend.
8. Frontend điều hướng trình duyệt đến URL đó.

Không đưa `vnp_SecureHash` hoặc `vnp_SecureHashType` vào tập tham số dùng để tính chữ ký. Với API 2.1.0, tài liệu VNPay nêu rằng `vnp_SecureHashType` không được gửi trong payment request.

### 2.3. Chữ ký VNPay

VNPay sử dụng HMAC có khóa để bảo vệ các tham số thanh toán. Với tích hợp API 2.1.0 được khuyến nghị:

- Thuật toán: `HmacSHA512`
- Khóa: `vnp_HashSecret`
- Message: query string chuẩn hóa từ các tham số `vnp_*` phù hợp, được sắp xếp theo tên tham số.
- Output: digest dạng hexadecimal, gửi trong `vnp_SecureHash`.

Triển khai bằng Python (thư viện có sẵn `hmac`, `hashlib`):

```python
import hashlib
import hmac

signature = hmac.new(
    hash_secret.encode("utf-8"), signing_data.encode("utf-8"), hashlib.sha512
).hexdigest()
```

Khi xác minh callback, so sánh chữ ký theo thời gian hằng định sau khi kiểm tra hai giá trị có cùng độ dài byte:

```python
def safe_hex_equal(expected_hex: str, received_hex: str) -> bool:
    # compare_digest so sánh theo thời gian hằng định; độ dài khác nhau trả False
    return hmac.compare_digest(expected_hex.lower(), received_hex.lower())
```

Đoạn code trên chỉ tính HMAC. Tích hợp VNPay chính xác còn phụ thuộc vào việc tạo `signingData` đúng theo sample API 2.1.0: lọc tham số, sắp xếp tăng dần, mã hóa UTF-8 và quy tắc URL-encoding phải nhất quán. Không ký một JSON serialization tùy ý hoặc toàn bộ URL cuối cùng.

Khi xác minh, tạo lại chuỗi chuẩn hóa từ các tham số VNPay nhận được, loại trừ `vnp_SecureHash` (và `vnp_SecureHashType` nếu xuất hiện), tính lại HMAC rồi so sánh digest dự kiến với digest nhận được bằng phép so sánh constant-time.

### 2.4. VNPay IPN callback

VNPay IPN là thông báo server-to-server. Phương thức IPN tiêu chuẩn được mô tả là `GET`; VNPay gọi IPN URL đã cấu hình của merchant và truyền các tham số thanh toán trong query string. Endpoint IPN phải truy cập được từ VNPay qua HTTPS.

Các trường trả về quan trọng:

| Tham số | Ý nghĩa |
|---|---|
| `vnp_TxnRef` | Mã giao dịch do merchant tạo và gửi trong request ban đầu; đối chiếu với `payment.merchant_transaction_ref`. |
| `vnp_TmnCode` | Mã terminal của merchant. |
| `vnp_Amount` | Số tiền đã thanh toán theo quy ước nhân 100. |
| `vnp_ResponseCode` | Mã phản hồi thanh toán; `00` biểu thị thành công. |
| `vnp_TransactionStatus` | Trạng thái giao dịch từ provider; `00` biểu thị giao dịch thành công. |
| `vnp_TransactionNo` | Mã giao dịch do VNPay tạo; lưu vào `payment.provider_transaction_ref`. |
| `vnp_BankCode` | Mã ngân hàng/phương thức thanh toán nếu được cung cấp. |
| `vnp_PayDate` | Thời điểm thanh toán. |
| `vnp_SecureHash` | Chữ ký dùng để xác minh tính toàn vẹn callback. |

**Thứ tự xử lý IPN đề xuất**

1. Đọc các tham số callback.
2. Xác minh `vnp_SecureHash` trước khi thực hiện nghiệp vụ.
3. Tìm payment nội bộ bằng `vnp_TxnRef`.
4. Kiểm tra giao dịch thuộc merchant đã cấu hình (`vnp_TmnCode`).
5. So sánh số tiền callback với số tiền dự kiến lưu trong database.
6. Kiểm tra payment đã được xử lý trước đó hay chưa.
7. Nếu `vnp_ResponseCode == "00"` và `vnp_TransactionStatus == "00"`, cập nhật payment thành `SUCCESS` và xác nhận order theo state machine của dự án.
8. Nếu không, ghi nhận kết quả thất bại nhưng không xác nhận order.
9. Commit database transaction.
10. Trả JSON response theo yêu cầu của VNPay.

Phản hồi IPN được VNPay mô tả sử dụng các trường JSON `RspCode` và `Message`. Tài liệu có nêu một số mã như sau:

| RspCode | Ý nghĩa / cách xử lý thông thường |
|---|---|
| `00` | Merchant đã ghi nhận kết quả thành công. |
| `01` | Không tìm thấy order. |
| `02` | Order đã được xác nhận/xử lý trước đó. |
| `04` | Số tiền không hợp lệ. |
| `97` | Checksum không hợp lệ. |
| `99` | Lỗi xử lý không xác định. |

Cần đối chiếu ý nghĩa chính xác của response code với tài liệu và sample VNPay hiện hành. VNPay mô tả cơ chế gửi lại IPN trong một số trường hợp phản hồi không thành công hoặc timeout; vì vậy handler IPN phải idempotent và phân biệt giao dịch đã xử lý với giao dịch mới.

### 2.5. Phân biệt VNPay Return URL và IPN

Hai endpoint này có mục đích khác nhau:

- **Return URL:** trình duyệt khách hàng được chuyển hướng sau khi hoàn tất hoặc rời trang thanh toán. Dùng để hiển thị trang “đang xử lý/kết quả” và để frontend truy vấn backend lấy trạng thái order đã lưu.
- **IPN URL:** thông báo server-to-server dùng để cập nhật bản ghi payment/order của merchant. Đây là nơi đáng tin cậy để xử lý kết quả thanh toán.

Khách hàng có thể đóng trình duyệt trước khi Return URL được gọi, nhưng IPN vẫn có thể đến backend. Ngược lại, trình duyệt có thể được chuyển hướng với query parameters chưa được xác minh. Không đánh dấu order đã thanh toán chỉ vì người dùng truy cập Return URL.

## 3. Tích hợp MoMo

### 3.1. Thông tin Sandbox

| Thành phần | Giá trị |
|---|---|
| Domain API Sandbox | `https://test-payment.momo.vn` |
| Endpoint tạo thanh toán | `POST https://test-payment.momo.vn/v2/gateway/api/create` |
| Content-Type | `application/json; charset=UTF-8` |
| Loại request thanh toán | `captureWallet` cho luồng ví điện tử một lần được mô tả trong tài liệu này |
| Thông tin xác thực | `partnerCode`, `accessKey`, `secretKey` (và thông tin khác nếu sản phẩm được chọn yêu cầu) |
| Thuật toán chữ ký | HMAC-SHA256 |
| Trang thanh toán | Sử dụng `payUrl` do MoMo trả về |
| IPN | Endpoint HTTPS của merchant được truyền trong `ipnUrl` |

MoMo cung cấp môi trường test và production riêng, cùng thông tin xác thực riêng. Dự án phải sử dụng thông tin test được cấp cho tài khoản MoMo merchant. Tài liệu tích hợp MoMo khuyến nghị timeout request tối thiểu 30 giây đối với các API tiêu chuẩn.

### 3.2. Tạo yêu cầu thanh toán và chuyển hướng

Đối với luồng ví điện tử MoMo một lần, backend merchant gửi JSON `POST` đến:

`https://test-payment.momo.vn/v2/gateway/api/create`

Các trường request quan trọng:

| Trường | Ý nghĩa / lưu ý triển khai |
|---|---|
| `partnerCode` | Mã merchant/partner của MoMo. |
| `accessKey` | Access key phía server; được dùng khi tạo chữ ký. |
| `requestId` | Mã request duy nhất. MoMo dùng mã này để kiểm soát idempotency. |
| `amount` | Số tiền VND dạng số nguyên (không nhân 100). |
| `orderId` | Mã order/giao dịch duy nhất do merchant tạo. |
| `orderInfo` | Mô tả khoản thanh toán. |
| `redirectUrl` | URL trình duyệt được chuyển về sau khi khách hàng thanh toán trên MoMo. |
| `ipnUrl` | Endpoint HTTPS công khai của backend để nhận thông báo thanh toán server-to-server. |
| `requestType` | `captureWallet` trong luồng được mô tả. |
| `extraData` | Dữ liệu bổ sung tùy chọn; có thể là chuỗi rỗng nếu không sử dụng. |
| `lang` | `vi` hoặc `en`. |
| `signature` | Chữ ký HMAC-SHA256 của các trường request đã chuẩn hóa. |

**Quy trình**

1. Lưu order nội bộ và payment `PENDING` trước khi gọi MoMo.
2. Tạo `orderId` và `requestId` duy nhất ở phía merchant; lưu chúng vào `payment.merchant_transaction_ref` và `payment.provider_request_id` trước khi gọi MoMo.
3. Tạo request body từ số tiền order nội bộ và các callback URL đã cấu hình.
4. Tạo chuỗi ký theo đúng thứ tự trường do MoMo quy định.
5. Ký bằng HMAC-SHA256 sử dụng `secretKey`.
6. Gửi JSON POST đến endpoint tạo thanh toán Sandbox.
7. Xác minh chữ ký trong response của MoMo trước khi tin cậy các trường dữ liệu trả về.
8. Kiểm tra `resultCode`. Nếu tạo request thành công, lưu thông tin provider trả về và gửi `payUrl` cho frontend.
9. Frontend chuyển hướng khách hàng đến `payUrl`.

Response của API tạo thanh toán có các trường như `orderId`, `requestId`, `amount`, `resultCode`, `message`, `payUrl`, `responseTime` và `signature`. `payUrl` là URL trình duyệt cần mở. Response có thể có thêm deeplink hoặc dữ liệu QR; nhóm chỉ cần triển khai nếu UI đã chọn yêu cầu các chức năng đó.

### 3.3. Chữ ký request MoMo

Chữ ký request `captureWallet` một lần theo tài liệu MoMo sử dụng HMAC-SHA256. Chuỗi chuẩn hóa được ghép theo đúng thứ tự sau:

```text
accessKey={accessKey}
&amount={amount}
&extraData={extraData}
&ipnUrl={ipnUrl}
&orderId={orderId}
&orderInfo={orderInfo}
&partnerCode={partnerCode}
&redirectUrl={redirectUrl}
&requestId={requestId}
&requestType={requestType}
```

Chuỗi thực tế phải được nối thành một dòng, không có ký tự xuống dòng. Sử dụng đúng tên trường, giá trị và thứ tự theo tài liệu của nhà cung cấp. Không ký JSON body dưới dạng JSON serialization.

Triển khai bằng Python (HMAC-SHA256 với `secretKey` của MoMo):

```python
import hashlib
import hmac

signature = hmac.new(
    secret_key.encode("utf-8"), raw_signature.encode("utf-8"), hashlib.sha256
).hexdigest()
```

`rawSignature` phải là chuỗi canonical chính xác như trên, được nối không có xuống dòng và theo đúng thứ tự trường trong tài liệu. Không sử dụng thuật toán HMAC-SHA512 của VNPay hoặc `vnp_HashSecret` cho MoMo.

`rawSignature` phải được tạo theo đúng thứ tự được tài liệu hóa. HMAC output được biểu diễn bằng chuỗi hexadecimal chữ thường trong ví dụ của nhà cung cấp.

### 3.4. MoMo IPN callback

MoMo gửi IPN đến `ipnUrl` của merchant với cấu hình:

- Phương thức HTTP: `POST`
- Content-Type: `application/json`
- Body: JSON thông báo giao dịch
- Phản hồi merchant: HTTP `204 No Content`
- Yêu cầu thời gian phản hồi: trong vòng 15 giây

Các trường notification thường gặp:

| Trường | Ý nghĩa |
|---|---|
| `partnerCode` | Mã partner MoMo. |
| `orderId` | Mã order/giao dịch do merchant tạo; đối chiếu với `payment.merchant_transaction_ref`. |
| `requestId` | Mã request ban đầu. |
| `amount` | Số tiền thanh toán. |
| `orderInfo` | Mô tả order. |
| `orderType` | Loại thanh toán, thường là `momo_wallet` trong luồng này. |
| `transId` | Mã giao dịch do MoMo tạo; lưu vào `payment.provider_transaction_ref`. |
| `resultCode` | Kết quả giao dịch; `0` nghĩa là thanh toán thành công trong luồng một lần được mô tả. |
| `message` | Mô tả kết quả. |
| `payType` | Loại phương thức thanh toán, ví dụ `webApp`, `app` hoặc `qr`. |
| `responseTime` | Timestamp phản hồi của provider. |
| `extraData` | Dữ liệu bổ sung. |
| `signature` | Chữ ký HMAC-SHA256 của các trường notification. |

**Thứ tự xử lý IPN đề xuất**

1. Parse JSON body.
2. Tạo lại chuỗi chữ ký IPN theo đúng thứ tự trường notification của MoMo.
3. Xác minh `signature` bằng `secretKey` của merchant.
4. Kiểm tra `partnerCode`, `orderId`, `requestId` và `amount` với payment đã lưu.
5. Kiểm tra idempotency và trạng thái payment hiện tại.
6. Nếu chữ ký và dữ liệu hợp lệ, đồng thời `resultCode == 0`, cập nhật payment thành `SUCCESS` và xác nhận order theo state machine của dự án.
7. Nếu notification cho biết thất bại, ghi nhận kết quả thất bại nhưng không xác nhận order.
8. Commit cập nhật và trả HTTP `204 No Content`.

Chuỗi chữ ký notification được tài liệu mô tả cho luồng một lần tiêu chuẩn:

```text
accessKey={accessKey}
&amount={amount}
&extraData={extraData}
&message={message}
&orderId={orderId}
&orderInfo={orderInfo}
&orderType={orderType}
&partnerCode={partnerCode}
&payType={payType}
&requestId={requestId}
&responseTime={responseTime}
&resultCode={resultCode}
&transId={transId}
```

Tương tự request, nối các trường thành một chuỗi duy nhất không có xuống dòng và dùng HMAC-SHA256. Không được giả định chữ ký create-request và chữ ký IPN sử dụng cùng danh sách trường; hai chuỗi này khác nhau.

### 3.5. Phân biệt MoMo Return URL và IPN

- **Return URL:** MoMo chuyển hướng trình duyệt khách hàng về `redirectUrl` sau luồng thanh toán. URL có thể chứa các tham số kết quả giao dịch.
- **IPN URL:** MoMo gửi POST request trực tiếp từ máy chủ của MoMo đến backend merchant. Notification này được dùng để cập nhật dữ liệu phía merchant.

Khách hàng có thể đóng trình duyệt hoặc mất kết nối trước khi redirect hoàn tất. Backend vẫn phải xử lý IPN hợp lệ. Return URL chỉ nên hiển thị trang đang xử lý/kết quả và truy vấn backend để lấy trạng thái payment đã lưu; không tự xác nhận thanh toán.

## 4. So sánh VNPay và MoMo

| Nội dung | VNPay | MoMo |
|---|---|---|
| Khởi tạo thanh toán | Merchant tự tạo URL có chữ ký | Merchant gửi JSON POST có chữ ký |
| Endpoint thanh toán Sandbox | `https://sandbox.vnpayment.vn/paymentv2/vpcpay.html` | `https://test-payment.momo.vn/v2/gateway/api/create` |
| Chuyển hướng khách hàng | Trình duyệt mở URL VNPay đã tạo | Trình duyệt mở `payUrl` do MoMo trả về |
| Chữ ký request | HMAC-SHA512 cho API 2.1.0 | HMAC-SHA256 |
| Phương thức callback | GET | POST JSON |
| Xác minh callback | Tính lại `vnp_SecureHash` | Tính lại `signature` |
| Dấu hiệu thành công | `vnp_ResponseCode=00` và `vnp_TransactionStatus=00` | `resultCode=0` trong luồng một lần được mô tả |
| Xác nhận callback | JSON `RspCode` và `Message` | HTTP `204 No Content` |
| Mã giao dịch chính | `vnp_TxnRef` | `orderId` (đồng thời kiểm tra `requestId`) |

## 5. Đề xuất triển khai bằng Python / FastAPI

Tách logic riêng của từng nhà cung cấp thông qua một gateway interface Python chung (lớp trừu tượng). Order service có thể khởi tạo thanh toán mà không phụ thuộc vào chi tiết riêng của VNPay hoặc MoMo.

Cấu trúc file đề xuất, theo cách tổ chức theo tầng của repo (xem `docs/conventions.md`):

```text
backend/app/
├── routers/
│   ├── payments.py                  # prefix /payments, gắn dưới /api/v1
│   └── dev_payments.py              # mock, chỉ gắn khi DEV_MOCK_PAYMENTS=true
├── schemas/
│   └── payment.py                   # dữ liệu vào/ra API, kiểm tra tham số callback
├── services/
│   ├── payment_service.py
│   ├── payment_signature.py         # HMAC và so sánh chữ ký constant-time
│   └── gateways/
│       ├── base.py                  # PaymentGateway
│       ├── vnpay.py
│       └── momo.py
└── models/
    └── payment_model.py             # câu SQL của bảng payment
```

Gateway contract đề xuất:

```python
# app/services/gateways/base.py
from abc import ABC, abstractmethod


class PaymentGateway(ABC):
    @abstractmethod
    def create_payment(self, order: dict, payment: dict) -> str:
        """Trả về paymentUrl để frontend chuyển khách sang cổng thanh toán."""

    @abstractmethod
    def verify_callback(self, payload: dict) -> bool:
        """Kiểm tra chữ ký của IPN/return."""

    @abstractmethod
    def parse_callback(self, payload: dict) -> dict:
        """Đọc mã giao dịch, số tiền, kết quả từ IPN/return."""
```

Các adapter VNPay và MoMo cần triển khai contract này nhưng vẫn giữ riêng logic parse callback và tạo chữ ký đặc thù của từng provider. Sử dụng `hmac` + `hashlib` cho HMAC và `hmac.compare_digest()` để so sánh chữ ký theo thời gian hằng định.

Các route đề xuất (cần thống nhất đường dẫn với frontend và các thành viên khác):

| Endpoint | Method | Mục đích |
|---|---|---|
| `/api/v1/payments/:orderId/initiate` | POST | Tạo phiên thanh toán cho order đang `PENDING`. |
| `/api/v1/payments/vnpay/return` | GET | Xử lý trình duyệt quay về; hiển thị/truy vấn trạng thái cuối cùng. |
| `/api/v1/payments/vnpay/ipn` | GET | Nhận và xác minh VNPay IPN server-to-server. |
| `/api/v1/payments/momo/return` | GET | Xử lý trình duyệt quay về; hiển thị/truy vấn trạng thái cuối cùng. |
| `/api/v1/payments/momo/ipn` | POST | Nhận và xác minh MoMo IPN server-to-server. |

### 5.1. Cấu hình

Cấu hình qua biến môi trường. Thêm các biến sau vào `backend/.env.example` (để trống giá trị bí mật) và điền giá trị thật vào `backend/.env` trên máy mình. File `.env` đã nằm trong `.gitignore`, không bao giờ commit.

```bash
# VNPay sandbox
VNPAY_PAYMENT_URL=https://sandbox.vnpayment.vn/paymentv2/vpcpay.html
VNPAY_TMN_CODE=
VNPAY_HASH_SECRET=
VNPAY_RETURN_URL=http://localhost:5173/payment/result
VNPAY_IPN_URL=

# MoMo sandbox
MOMO_API_URL=https://test-payment.momo.vn/v2/gateway/api/create
MOMO_PARTNER_CODE=
MOMO_ACCESS_KEY=
MOMO_SECRET_KEY=
MOMO_RETURN_URL=http://localhost:5173/payment/result
MOMO_IPN_URL=

# Mock thanh toán, chỉ bật khi dev
DEV_MOCK_PAYMENTS=false
```

`VNPAY_IPN_URL` và `MOMO_IPN_URL` lấy từ URL tunnel ở mục 6.1. Đọc các biến này trong `backend/app/config.py` cùng chỗ với cấu hình database.

### 5.2. Các trường cần lưu trong database

Thiết kế dự án hiện tại có bảng `payment`. Cần lưu đủ thông tin để đối soát callback:

- ID payment nội bộ và ID order.
- Cổng thanh toán: cột `gateway` (`VNPAY` hoặc `MOMO`), giữ đúng tên cột trong báo cáo.
- `merchant_transaction_ref`: mã tham chiếu do backend tạo và gửi cho provider (`vnp_TxnRef` / MoMo `orderId`); phải lưu trước khi chuyển hướng.
- `provider_transaction_ref`: mã giao dịch do provider tạo (`vnp_TransactionNo` / MoMo `transId`); lưu sau khi callback hợp lệ được xác minh.
- `provider_request_id`: mã request của provider, ví dụ MoMo `requestId`, nếu có.
- Số tiền và đơn vị tiền tệ dự kiến.
- Trạng thái payment.
- Mã phản hồi/kết quả từ provider.
- Thời điểm tạo, cập nhật và thanh toán.

Thêm unique constraint cho `merchant_transaction_ref`; thêm unique constraint cho `provider_transaction_ref` khác NULL và `provider_request_id` có phạm vi theo provider nếu phù hợp. Không dùng chung một cột cho mã do merchant tạo và mã giao dịch do provider tạo. Khi triển khai, cần dùng đúng DDL và quy ước đặt tên đã thống nhất của nhóm.

## 6. HTTPS tunnel công khai và mock payment

### 6.1. HTTPS tunnel

Chạy backend local (cổng `4000`, xem `docker-compose.yml`), sau đó công khai endpoint bằng một trong các development tunnel dưới đây.

**Cách A – ngrok**

```bash
ngrok http 4000
```

Sao chép HTTPS forwarding URL do ngrok hiển thị, ví dụ `https://abc123.ngrok-free.app`, rồi cấu hình:

```text
VNPAY_IPN_URL=https://abc123.ngrok-free.app/api/v1/payments/vnpay/ipn
MOMO_IPN_URL=https://abc123.ngrok-free.app/api/v1/payments/momo/ipn
```

**Cách B – Cloudflare Tunnel**

```bash
cloudflared tunnel --url http://localhost:4000
```

Sao chép URL `https://....trycloudflare.com` được tạo và dùng làm URL cơ sở cho cả hai IPN endpoint.

Cập nhật cấu hình merchant/request Sandbox của provider mỗi khi URL tunnel tạm thời thay đổi. Giữ tunnel chạy trong suốt quá trình kiểm thử. Không công khai development mock endpoint qua cùng tunnel trừ khi endpoint được bảo vệ và chắc chắn bị vô hiệu hóa ngoài môi trường development.

### 6.2. Mock payment khi Sandbox không khả dụng

Mock payment chỉ phục vụ kiểm thử UI và luồng order ở local. Nó không chứng minh chữ ký VNPay/MoMo, redirect của provider hoặc IPN thực tế hoạt động đúng. Mặc định phải tắt mock và từ chối hoạt động trong production.

Ví dụ route chỉ dành cho development bằng FastAPI:

```python
# app/routers/dev_payments.py
import os
from typing import Literal

from fastapi import APIRouter, Depends
from pymysql.connections import Connection

from app.config import settings
from app.db import get_conn
from app.dependencies.auth import CurrentUser, require_auth
from app.errors import AppError
from app.schemas.base import CamelModel
from app.services import payment_service

router = APIRouter(prefix="/dev/mock-payments", tags=["Dev"])


class MockOutcome(CamelModel):
    outcome: Literal["SUCCESS", "FAILED"]


# Chỉ gắn router này khi APP_ENV != "production" và DEV_MOCK_PAYMENTS=true.
@router.post("/{payment_id}/complete")
def complete_mock_payment(
    payment_id: int,
    body: MockOutcome,
    user: CurrentUser = Depends(require_auth),
    conn: Connection = Depends(get_conn),
):
    if settings.app_env == "production" or os.getenv("DEV_MOCK_PAYMENTS") != "true":
        raise AppError(404, "NOT_FOUND", "Not found")
    return payment_service.complete_mock_payment(conn, payment_id, body.outcome)
```

`complete_mock_payment()` phải tải payment từ database, xác minh payment vẫn ở trạng thái `PENDING`, sau đó cập nhật payment/order trong database transaction và áp dụng cùng quy tắc idempotency/tồn kho như callback thật. Không nhận số tiền hoặc `user_id` từ request body. Giới hạn route cho developer/test role, tuyệt đối không đăng ký route này trong production và phải kiểm thử riêng luồng chữ ký/IPN thật của provider trước khi release.

Ví dụ gọi local (`<session-id>` là giá trị cookie `sid` nhận được sau khi đăng nhập):

```bash
curl -X POST http://localhost:4000/api/v1/dev/mock-payments/123/complete \
  -H "Content-Type: application/json" \
  -b "sid=<session-id>" \
  -d '{"outcome":"SUCCESS"}'
```
