# Kiểm thử CP3 với Playwright

Chạy trên ứng dụng frontend, FastAPI và MySQL 8.4 dành riêng cho kiểm thử. Nạp đủ migration và seed theo [README dự án](../README.md). Chạy bộ kiểm thử tuần tự trên DB test mới vì các ca tạo tài khoản và đơn hàng, cập nhật doanh thu và tiêu thụ tồn kho của biến thể dùng trong E2E-05.

Từ gốc repo, dùng Python 3.12 trong môi trường ảo và chạy:

```bash
python -m pip install -r e2e/requirements.txt
python -m playwright install chromium
set -a
. backend/.env.example
set +a
python -m pytest e2e -q --base-url http://localhost:5173 -k e2e_03
```

Nếu DB test dùng mật khẩu seed khác, đặt `SEED_ACCOUNT_PASSWORD` theo dữ liệu đã nạp. E2E-03 kiểm tra Customer bị chặn tại `/manage` và cả năm trang quản lý, Staff bị chặn tại khuyến mãi và báo cáo, Guest được chuyển từ hồ sơ về đăng nhập.

### Chạy toàn bộ E2E

Chạy backend test với `DEV_MOCK_PAYMENTS=true`, `VNPAY_RETURN_URL=http://localhost:5173/payment/result`, `VNPAY_TMN_CODE` và `VNPAY_IPN_URL` bỏ trống, và một giá trị `VNPAY_HASH_SECRET` riêng cho test. Khi khởi động backend bằng Compose, truyền các biến này vào service `backend`. Trong shell chạy pytest, đặt `E2E_VNPAY_TEST_SECRET` bằng giá trị test đó. Playwright dùng URL trả về của mock và gửi callback xác nhận đến API trên loopback. Backend thật xử lý đơn và cập nhật tồn kho.

Bỏ `-k e2e_03` trong lệnh pytest để chạy cả bộ.

| Kịch bản | Màn hình và phụ trách | Locator hoặc hợp đồng cần có |
| --- | --- | --- |
| E2E-01 | Catalog và ProductPage · Trần Ngọc Tuấn | `catalog-search` gửi `q` khi Enter; link có tên sản phẩm; `product-color-white` và `product-size-m` chọn biến thể Trắng, size M; `product-add-to-cart`. ProductPage hiển thị nội dung review đã gửi. |
| E2E-01 | Cart · Nguyễn Thế Châu | Có tên sản phẩm, `cart-checkout` mở `/checkout`. |
| E2E-01 | Checkout · Nguyễn Thế Châu / Lê Hoàng Việt | Nhập thông tin giao hàng và mã `SALE15`, chọn VNPay rồi đặt hàng. Backend kiểm tra mã khi tạo đơn. Test xác nhận đơn có số tiền giảm. |
| E2E-01 | Kết quả thanh toán và theo dõi đơn · Nguyễn Thế Châu | `/payment/result?mockRef=…` theo dõi trạng thái thanh toán, `payment-result-status` hiện “Thanh toán thành công”, `payment-view-orders` mở danh sách đơn. Trong `customer-order-{orderId}` có `order-status`. Mở “Xem chi tiết” để truy cập link `order-review` trong dialog của đơn đã giao. |
| E2E-01, E2E-02 | Quản lý đơn · Nguyễn Thế Châu | `manage-order-{orderId}` chứa `order-status` và `order-update-status`. Dialog có `order-next-status` là select với giá trị `SHIPPING` và `DELIVERED`, `shipment-carrier`, `shipment-tracking-number` và `order-save-status`. Status hiển thị “Đã xác nhận”, “Đang giao”, “Đã giao”. |
| E2E-01 | Đánh giá · Lê Hoàng Việt | Cần API review và các locator `review-product-{productId}`, `review-rating-5`, `review-comment`, `review-submit`. |
| E2E-02 | Báo cáo · Lê Hoàng Việt | Chọn báo cáo `REVENUE_SUMMARY` và khoảng ngày cần đối chiếu. Chờ phản hồi API đúng loại và đúng khoảng ngày, rồi so sánh doanh thu thuần trên UI với API và đối soát số tiền tăng sau khi giao đơn. |
| E2E-04 | Thanh toán thất bại · Nguyễn Thế Châu | Callback VNPay mock trả kết quả thất bại. Trang kết quả và danh sách đơn hiển thị thất bại, đơn vẫn chờ xử lý, có thể thanh toán lại hoặc hủy. |
| E2E-05 | Tranh mua món cuối · Trần Ngọc Tuấn / Nguyễn Thế Châu | Hai tài khoản gửi yêu cầu tạo đơn đồng thời cho blazer size S màu Be còn đúng 1 món. Một đơn giữ hàng thành công. Đơn còn lại nhận `409 OUT_OF_STOCK`. Sau thanh toán thành công, tồn kho và số lượng giữ về 0. |

Các locator trong bảng dùng `data-testid` của giao diện. E2E-01 dùng sản phẩm seed “Áo sơ mi trắng công sở”, variant 13 và mã `SALE15`. E2E-02 dùng API để chuẩn bị đơn riêng, sau đó dùng UI Staff để giao hàng và UI Admin để kiểm tra doanh thu. Trạng thái **Đã xác nhận** đến từ callback thanh toán.
