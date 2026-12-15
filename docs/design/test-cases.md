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
| U6 Manage shopping cart | Nguyễn Thế Châu | | ☐ |
| U7 Place order and make payment | Nguyễn Thế Châu | | ☐ |
| U8 Track order | Nguyễn Thế Châu | | ☐ |
| U9 Submit product review | Lê Hoàng Việt | | ☐ |
| U10 Visual Try-On | Phan Hoàng Quân | | ☐ |
| U11 Receive personalized product recommendation | Phan Hoàng Quân | | ☐ |
| A1 Manage products | Trần Ngọc Tuấn | | ☐ |
| A2 Manage inventory | Trần Ngọc Tuấn | | ☐ |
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
| TC-U5-01 | Chính | | | | | | |
| TC-U5-02 | Lỗi | | | | | | |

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
