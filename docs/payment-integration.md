## 1. Thiết kế tích hợp chung

### 1.1. Luồng thanh toán đề xuất

1. Khách hàng gửi thông tin checkout và chọn phương thức `VNPAY` hoặc `MOMO`.
2. Backend kiểm tra giỏ hàng, giá sản phẩm, thông tin giao hàng và tồn kho.
3. Backend gọi module quản lý kho (TV2) để giữ hàng, tạo đơn hàng với trạng thái `PENDING` và tạo bản ghi thanh toán với trạng thái `PENDING`.
4. Backend tạo mã giao dịch duy nhất của nhà cung cấp và gửi yêu cầu thanh toán đã ký.
5. Backend trả về URL thanh toán cho frontend.
6. Frontend chuyển hướng trình duyệt của khách hàng đến URL đó.
7. Khách hàng hoàn tất hoặc hủy thanh toán trên trang của nhà cung cấp.
8. Nhà cung cấp gửi IPN request trực tiếp đến backend.
9. Backend xác minh chữ ký, kiểm tra mã đơn hàng, số tiền, nhà cung cấp và trạng thái thanh toán hiện tại; sau đó cập nhật payment/order trong một database transaction.
10. Browser redirect hiển thị trang kết quả. Frontend cần truy vấn backend để lấy trạng thái đơn hàng thực tế đã được lưu.

```text
Khách hàng     Frontend       Spring Boot       Database       VNPay / MoMo
    |              |               |                |                |
    |-- Checkout ->|               |                |                |
    |              |-- POST ------>|                |                |
    |              |               |-- tạo order/payment ----------->|
    |              |               |-- tạo yêu cầu có chữ ký ------->|
    |              |               |<--------- payUrl ---------------|
    |              |<-- payUrl ----|                |                |
    |<------ Trình duyệt chuyển đến trang thanh toán của provider -->|
    |              |               |                |                |
    |<---------------- Khách hàng thực hiện thanh toán -------------->|
    |              |               |<------ IPN callback ------------|
    |              |               |-- xác minh chữ ký và dữ liệu     |
    |              |               |-- cập nhật payment/order ------>|
    |              |<-- redirect --|                |                |
    |              |-- GET trạng thái đơn hàng ---->|                |
    |              |<-- trạng thái đã lưu ----------|                |
```

### 1.2. Trạng thái nội bộ và quy tắc nhất quán dữ liệu

Các trạng thái thanh toán đề xuất:

- `PENDING`: đã tạo yêu cầu thanh toán nhưng chưa xử lý kết quả cuối cùng đã xác minh.
- `SUCCESS`: nhà cung cấp xác nhận thanh toán thành công và callback đã vượt qua bước kiểm tra.
- `FAILED`: nhà cung cấp xác nhận giao dịch thất bại hoặc bị hủy.
- `EXPIRED`: thời hạn thanh toán nội bộ đã hết mà chưa có kết quả thành công được xác minh.
- `REFUNDED`: giao dịch đã được hoàn tiền (nếu dự án triển khai chức năng hoàn tiền).

Các trạng thái đơn hàng theo thiết kế dự án:

`PENDING → CONFIRMED → SHIPPING → DELIVERED`

`PENDING → CANCELLED`

Khi thanh toán thành công, đơn hàng thông thường chuyển từ `PENDING` sang `CONFIRMED`. Khi thanh toán thất bại, đơn hàng không được chuyển sang `CONFIRMED`. Cần tuân thủ state machine mà cả nhóm đã thống nhất nếu có quy tắc cụ thể hơn.

**Các yêu cầu về nhất quán dữ liệu**

- Lưu số tiền dự kiến và mã giao dịch của nhà cung cấp trước khi chuyển hướng khách hàng.
- So sánh số tiền trong callback với số tiền dự kiến đã lưu trong database; không tin số tiền do trình duyệt gửi lên.
- Xác minh chữ ký của nhà cung cấp trước khi thay đổi dữ liệu nghiệp vụ.
- Xử lý callback theo nguyên tắc idempotent. Callback lặp lại của một giao dịch đã xử lý không được tạo đơn hàng/thanh toán trùng hoặc commit tồn kho nhiều lần.
- Dùng database transaction và khóa bản ghi (row lock) hoặc optimistic locking khi cập nhật trạng thái payment/order.
- Không để callback thất bại đến muộn ghi đè một giao dịch đã được xác nhận thành công.
- Không giải phóng hàng đã giữ chỉ vì trình duyệt quay về trang thất bại. Chỉ áp dụng quy tắc hủy/timeout và giải phóng kho theo chính sách đã thống nhất sau khi kiểm tra trạng thái phù hợp.
- Lưu mã giao dịch của nhà cung cấp, thời điểm callback và kết quả đã loại bỏ dữ liệu nhạy cảm để phục vụ đối soát. Tuyệt đối không ghi secret key hoặc thông tin xác thực thanh toán nhạy cảm vào log.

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
| Return URL | URL frontend/backend của merchant, cấu hình qua `vnp_ReturnUrl` |
| IPN URL | Endpoint HTTPS công khai đã cấu hình cho merchant |

Merchant cần thông tin kết nối Sandbox (`vnp_TmnCode` và `vnp_HashSecret`). Có thể đăng ký môi trường thử nghiệm theo hướng dẫn của VNPay. Nhóm phải sử dụng thông tin xác thực được cấp cho tài khoản Sandbox của mình, không sử dụng thông tin Production trong môi trường phát triển.

### 2.2. Tạo yêu cầu thanh toán và chuyển hướng

Trong luồng thanh toán VNPay tiêu chuẩn, merchant không cần gọi một REST endpoint tạo thanh toán trước. Backend tự xây dựng URL thanh toán gồm các tham số `vnp_*` bắt buộc và chữ ký, sau đó chuyển hướng khách hàng đến URL đó.

Các tham số quan trọng:

| Tham số | Ý nghĩa / lưu ý triển khai |
|---|---|
| `vnp_Version` | Sử dụng `2.1.0`. |
| `vnp_Command` | Sử dụng `pay` cho thanh toán. |
| `vnp_TmnCode` | Mã terminal do VNPay cấp. |
| `vnp_Amount` | Số tiền VND nhân 100. Ví dụ 150.000 VND được gửi thành `15000000`. |
| `vnp_CurrCode` | `VND`. |
| `vnp_TxnRef` | Mã giao dịch duy nhất do merchant tạo; không tái sử dụng. |
| `vnp_OrderInfo` | Mô tả ngắn về giao dịch. |
| `vnp_OrderType` | Mã danh mục sản phẩm được VNPay chấp nhận. |
| `vnp_Locale` | `vn` hoặc `en`. |
| `vnp_ReturnUrl` | URL trình duyệt khách hàng quay về sau thanh toán. |
| `vnp_IpAddr` | Địa chỉ IP khách hàng theo yêu cầu tích hợp. |
| `vnp_CreateDate` | Thời điểm tạo theo định dạng `yyyyMMddHHmmss` (GMT+7). |
| `vnp_ExpireDate` | Thời điểm hết hạn theo định dạng `yyyyMMddHHmmss` (GMT+7), nếu sử dụng. |
| `vnp_SecureHash` | Chữ ký HMAC-SHA512 trên chuỗi tham số chuẩn hóa. |

**Các bước thực hiện**

1. Tạo và lưu đơn hàng/thanh toán nội bộ với trạng thái `PENDING`.
2. Sinh `vnp_TxnRef` duy nhất và liên kết nó với payment/order nội bộ.
3. Tạo các tham số bắt buộc từ số tiền đơn hàng đã lưu trong database.
4. Sắp xếp tham số theo tên tăng dần và tạo chuỗi ký chính xác theo sample của VNPay API 2.1.0.
5. Tính HMAC-SHA512 bằng `vnp_HashSecret`.
6. Thêm chữ ký dạng hexadecimal vào tham số `vnp_SecureHash`.
7. URL-encode query parameters đúng quy định và trả URL VNPay hoàn chỉnh về frontend.
8. Frontend điều hướng trình duyệt đến URL đó.

Không đưa `vnp_SecureHash` hoặc `vnp_SecureHashType` vào tập tham số dùng để tính chữ ký. Theo tài liệu API 2.1.0, VNPay không yêu cầu gửi `vnp_SecureHashType` trong payment request.

### 2.3. Chữ ký VNPay

VNPay sử dụng HMAC để bảo vệ các tham số thanh toán. Với tích hợp API 2.1.0 được khuyến nghị:

- Thuật toán: `HmacSHA512`
- Khóa: `vnp_HashSecret`
- Dữ liệu đầu vào: chuỗi query chuẩn hóa từ các tham số `vnp_*` phù hợp, sắp xếp tăng dần theo tên.
- Kết quả: digest dạng hexadecimal, gửi trong `vnp_SecureHash`.

Ví dụ javascript mang tính minh họa:

```
const crypto = require('crypto');
const signature = crypto.createHmac('sha512', Buffer.from(hashSecret, 'utf8')).update(signingData, 'utf8').digest('hex');
console.log(signature);
```

Đoạn code trên chỉ thực hiện phép tính HMAC. Tính đúng đắn của tích hợp còn phụ thuộc vào cách tạo `signingData` theo đúng sample VNPay API 2.1.0: lọc tham số, sắp xếp tăng dần, mã hóa UTF-8 và quy tắc URL-encoding phải nhất quán. Không ký một JSON serialization tùy ý hoặc toàn bộ URL cuối cùng.

Khi xác minh, backend tạo lại chuỗi chuẩn hóa từ các tham số VNPay nhận được, loại `vnp_SecureHash` (và `vnp_SecureHashType` nếu có), tính lại HMAC rồi so sánh digest kỳ vọng với chữ ký nhận được bằng phép so sánh constant-time.

### 2.4. VNPay IPN callback

VNPay IPN là thông báo server-to-server. Phương thức IPN tiêu chuẩn được tài liệu mô tả là `GET`; VNPay gọi IPN URL đã cấu hình của merchant và truyền tham số thanh toán trong query string. Endpoint IPN phải có thể được VNPay truy cập qua HTTPS.

Các tham số trả về quan trọng:

| Tham số | Ý nghĩa |
|---|---|
| `vnp_TxnRef` | Mã giao dịch merchant đã gửi trong payment request ban đầu. |
| `vnp_TmnCode` | Mã terminal của merchant. |
| `vnp_Amount` | Số tiền thanh toán theo quy ước nhân 100. |
| `vnp_ResponseCode` | Mã phản hồi thanh toán; `00` biểu thị thành công. |
| `vnp_TransactionStatus` | Trạng thái giao dịch; `00` biểu thị giao dịch thành công. |
| `vnp_TransactionNo` | Mã giao dịch do VNPay cấp. |
| `vnp_BankCode` | Mã ngân hàng/phương thức thanh toán nếu được cung cấp. |
| `vnp_PayDate` | Thời điểm thanh toán. |
| `vnp_SecureHash` | Chữ ký dùng để xác minh tính toàn vẹn callback. |

**Thứ tự xử lý IPN đề xuất**

1. Đọc các tham số callback.
2. Xác minh `vnp_SecureHash` trước khi thực hiện nghiệp vụ.
3. Tìm payment nội bộ bằng `vnp_TxnRef`.
4. Kiểm tra giao dịch thuộc merchant đã cấu hình (`vnp_TmnCode`).
5. So sánh số tiền callback với số tiền dự kiến đã lưu trong database.
6. Kiểm tra giao dịch đã được xử lý trước đó hay chưa.
7. Nếu `vnp_ResponseCode == "00"` và `vnp_TransactionStatus == "00"`, cập nhật payment thành `SUCCESS` và xác nhận đơn hàng theo state machine của dự án.
8. Nếu không, ghi nhận kết quả thất bại nhưng không xác nhận đơn hàng.
9. Commit database transaction.
10. Trả JSON response theo định dạng VNPay yêu cầu.

IPN response của VNPay sử dụng hai trường JSON `RspCode` và `Message`. Tài liệu mô tả một số mã sau:

| RspCode | Ý nghĩa / cách xử lý thường dùng |
|---|---|
| `00` | Merchant đã ghi nhận kết quả thành công. |
| `01` | Không tìm thấy đơn hàng. |
| `02` | Đơn hàng đã được xác nhận/xử lý trước đó. |
| `04` | Số tiền không hợp lệ. |
| `97` | Checksum không hợp lệ. |
| `99` | Lỗi xử lý không xác định. |

Cần đối chiếu ý nghĩa mã phản hồi với tài liệu và sample VNPay hiện hành. VNPay có mô tả cơ chế gửi lại IPN trong một số trường hợp phản hồi không thành công hoặc timeout; vì vậy handler IPN phải idempotent và phân biệt giao dịch đã xử lý với giao dịch mới.

### 2.5. Phân biệt VNPay Return URL và IPN

Hai endpoint có mục đích khác nhau:

- **Return URL:** trình duyệt khách hàng được chuyển về sau khi hoàn tất hoặc rời trang thanh toán. Dùng để hiển thị trang kết quả/đang xử lý và cho frontend truy vấn backend lấy trạng thái đơn hàng đã lưu.
- **IPN URL:** thông báo server-to-server được dùng để cập nhật bản ghi payment/order của merchant. Đây là nơi xử lý kết quả thanh toán đáng tin cậy.

Khách hàng có thể đóng trình duyệt trước khi Return URL được gọi, nhưng IPN vẫn có thể được gửi đến backend. Ngược lại, query parameters trên URL trình duyệt không được tin cậy cho đến khi được xác minh. Không đánh dấu đơn hàng đã thanh toán chỉ vì người dùng truy cập Return URL.

## 3. Tích hợp MoMo

### 3.1. Thông tin Sandbox

| Thành phần | Giá trị |
|---|---|
| Domain API Sandbox | `https://test-payment.momo.vn` |
| Endpoint tạo thanh toán | `POST https://test-payment.momo.vn/v2/gateway/api/create` |
| Content-Type | `application/json; charset=UTF-8` |
| Loại yêu cầu thanh toán | `captureWallet` cho luồng ví điện tử một lần được mô tả ở đây |
| Thông tin xác thực | `partnerCode`, `accessKey`, `secretKey` (và thông tin khác nếu sản phẩm được chọn yêu cầu) |
| Thuật toán chữ ký | HMAC-SHA256 |
| Trang thanh toán | Sử dụng `payUrl` do MoMo trả về |
| IPN | Endpoint HTTPS của merchant được truyền trong `ipnUrl` |

MoMo cung cấp môi trường thử nghiệm và môi trường Production riêng, cùng thông tin xác thực riêng. Dự án phải sử dụng thông tin test được cấp cho tài khoản MoMo Sandbox. Tài liệu tích hợp MoMo khuyến nghị timeout request tối thiểu 30 giây đối với các API tiêu chuẩn.

### 3.2. Tạo yêu cầu thanh toán và chuyển hướng

Đối với luồng ví điện tử MoMo một lần, backend gửi JSON `POST` đến:

`https://test-payment.momo.vn/v2/gateway/api/create`

Các trường request quan trọng:

| Trường | Ý nghĩa / lưu ý triển khai |
|---|---|
| `partnerCode` | Mã đối tác/merchant MoMo. |
| `accessKey` | Access key phía server; được sử dụng khi tạo chuỗi chữ ký. |
| `requestId` | Mã yêu cầu duy nhất. MoMo sử dụng để kiểm soát idempotency. |
| `amount` | Số tiền VND dạng số nguyên, không nhân 100. |
| `orderId` | Mã đơn hàng/giao dịch duy nhất của merchant. |
| `orderInfo` | Mô tả thanh toán. |
| `redirectUrl` | URL trình duyệt được MoMo chuyển về sau khi thanh toán. |
| `ipnUrl` | Endpoint HTTPS backend công khai để nhận thông báo thanh toán server-to-server. |
| `requestType` | `captureWallet` cho luồng được mô tả. |
| `extraData` | Dữ liệu bổ sung tùy chọn; có thể là chuỗi rỗng nếu không sử dụng. |
| `lang` | `vi` hoặc `en`. |
| `signature` | Chữ ký HMAC-SHA256 của các trường request đã chuẩn hóa. |

**Các bước thực hiện**

1. Lưu đơn hàng và payment nội bộ trước khi gọi MoMo.
2. Sinh `orderId` và `requestId` duy nhất, lưu liên kết với payment nội bộ.
3. Tạo request body từ số tiền đơn hàng nội bộ và các callback URL đã cấu hình.
4. Tạo chuỗi ký theo đúng thứ tự trường mà MoMo quy định.
5. Ký bằng HMAC-SHA256 với `secretKey`.
6. Gửi JSON POST đến endpoint tạo thanh toán Sandbox.
7. Xác minh chữ ký trong response MoMo trước khi tin các trường dữ liệu trả về.
8. Kiểm tra `resultCode`. Nếu tạo yêu cầu thành công, lưu thông tin provider trả về và gửi `payUrl` cho frontend.
9. Frontend chuyển hướng trình duyệt khách hàng đến `payUrl`.

Response của API tạo thanh toán có các trường như `orderId`, `requestId`, `amount`, `resultCode`, `message`, `payUrl`, `responseTime` và `signature`. `payUrl` là URL trình duyệt cần mở. Response có thể có deeplink hoặc QR payload; nhóm chỉ cần triển khai các trường này nếu UI đã chọn có yêu cầu.

### 3.3. Chữ ký request MoMo

Với luồng `captureWallet` một lần được mô tả trong tài liệu MoMo, chữ ký request sử dụng HMAC-SHA256. Chuỗi ký được ghép theo đúng thứ tự sau:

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

Chuỗi thực tế phải được nối thành một dòng, không có ký tự xuống dòng. Sử dụng đúng tên trường, giá trị và thứ tự trong tài liệu nhà cung cấp. Không ký trực tiếp JSON body sau khi serialize.

Ví dụ javascript mang tính minh họa:

```
const crypto = require('crypto');
const signature = crypto.createHmac('sha512', Buffer.from(hashSecret, 'utf8')).update(signingData, 'utf8').digest('hex');
console.log(signature);
```

`rawSignatureData` phải được xây dựng theo đúng thứ tự tài liệu. Kết quả HMAC được biểu diễn dưới dạng hexadecimal chữ thường trong các ví dụ của nhà cung cấp.

### 3.4. MoMo IPN callback

MoMo gửi IPN đến `ipnUrl` của merchant với các đặc điểm:

- Phương thức HTTP: `POST`
- Content-Type: `application/json`
- Body: JSON chứa thông tin thông báo giao dịch
- Phản hồi từ merchant: HTTP `204 No Content`
- Thời gian phản hồi: trong vòng 15 giây

Các trường notification thường gặp:

| Trường | Ý nghĩa |
|---|---|
| `partnerCode` | Mã đối tác MoMo. |
| `orderId` | Mã đơn hàng/giao dịch của merchant. |
| `requestId` | Mã request ban đầu. |
| `amount` | Số tiền thanh toán. |
| `orderInfo` | Mô tả đơn hàng. |
| `orderType` | Loại thanh toán, thường là `momo_wallet` trong luồng này. |
| `transId` | Mã giao dịch MoMo. |
| `resultCode` | Mã kết quả; `0` biểu thị thanh toán thành công trong luồng một lần được mô tả. |
| `message` | Mô tả kết quả. |
| `payType` | Loại phương thức thanh toán, ví dụ `webApp`, `app` hoặc `qr`. |
| `responseTime` | Thời điểm phản hồi từ provider. |
| `extraData` | Dữ liệu bổ sung. |
| `signature` | Chữ ký HMAC-SHA256 của các trường notification. |

**Thứ tự xử lý IPN đề xuất**

1. Phân tích JSON body.
2. Tạo lại chuỗi chữ ký IPN theo đúng thứ tự trường notification của MoMo.
3. Xác minh `signature` bằng `secretKey` của merchant.
4. Kiểm tra `partnerCode`, `orderId`, `requestId` và `amount` với payment đã lưu.
5. Kiểm tra idempotency và trạng thái payment hiện tại.
6. Nếu chữ ký và dữ liệu hợp lệ, đồng thời `resultCode == 0`, cập nhật payment thành `SUCCESS` và xác nhận đơn hàng theo state machine dự án.
7. Nếu notification cho biết thất bại, ghi nhận kết quả thất bại nhưng không xác nhận đơn hàng.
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

Tương tự request, cần nối các trường thành một chuỗi duy nhất, không có xuống dòng và dùng HMAC-SHA256. Không được giả định chữ ký create-request và chữ ký IPN sử dụng cùng danh sách trường; hai chuỗi này khác nhau.

### 3.5. Phân biệt MoMo Return URL và IPN

- **Return URL:** MoMo chuyển hướng trình duyệt khách hàng về `redirectUrl` sau luồng thanh toán. URL có thể chứa các tham số kết quả giao dịch.
- **IPN URL:** MoMo gửi POST request trực tiếp từ máy chủ của MoMo đến backend merchant. Notification này được dùng để cập nhật dữ liệu phía merchant.

Khách hàng có thể đóng trình duyệt hoặc mất kết nối trước khi redirect hoàn tất. Backend vẫn phải xử lý IPN hợp lệ. Return URL chỉ nên hiển thị trang đang xử lý/kết quả và truy vấn trạng thái payment đã lưu ở backend; không tự xác nhận thanh toán.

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