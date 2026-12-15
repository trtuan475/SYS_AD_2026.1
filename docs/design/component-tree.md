# Component tree (16 màn hình)

> Hạn: CP1 (16/12/2026). Mỗi người điền màn hình của mình.
>
> Nguồn: mục 4.4.1 (prototype), 4.4.2 (đặc tả giao diện), 4.4.3 (screen flow) và lớp V_* ở mục 4.2.2 của [báo cáo](../report/SYSAD_Report_Part1-4.md). Component dùng chung (Button, Input, Table, ProductCard…) do Trần Ngọc Tuấn định nghĩa trong design system; dùng lại, không tự viết mới.

## Tổng quan

| # | Màn hình | Route | Use case | Lớp View | Người phụ trách | Đã điền |
|:--:|---|---|---|---|---|:--:|
| 1 | HomePage | `/` | U5, U11 | — | Trần Quốc Tuấn (layout), Phan Hoàng Quân (RecommendationSection) | ☐ |
| 2 | RegisterPage | `/register` | U1 | V_RegistrationForm | Trần Quốc Tuấn | ☐ |
| 3 | LoginPage | `/login` | U2 | V_LoginForm | Trần Quốc Tuấn | ☐ |
| 4 | Logout modal (AccountPage) | `—` | U3 | V_LogoutConfirmationDialog | Trần Quốc Tuấn | ☐ |
| 5 | ProfilePage | `/profile` | U4 | V_ProfileForm | Trần Quốc Tuấn | ☐ |
| 6 | ProductCatalogPage | `/products` | U5 | V_ProductCatalogView | Trần Ngọc Tuấn | ☐ |
| 7 | ProductPage | `/products/:id` | U5, U10 | V_ProductDetailView, V_VisualTryOnView | Trần Ngọc Tuấn, Phan Hoàng Quân (VisualTryOn) | ☐ |
| 8 | ShoppingCartPage | `/cart` | U6 | V_ShoppingCartView | Nguyễn Thế Châu | ☐ |
| 9 | CheckoutPage | `/checkout` | U7 | V_CheckoutForm | Nguyễn Thế Châu | ☐ |
| 10 | OrderTrackingPage | `/orders` | U8 | V_OrderTrackingView | Nguyễn Thế Châu | ☐ |
| 11 | ProductReviewPage | `/orders/:id/review` | U9 | V_ProductReviewForm | Lê Hoàng Việt | ☐ |
| 12 | ProductManagementPage | `/manage/products` | A1 | V_ProductManagementForm | Trần Ngọc Tuấn | ☐ |
| 13 | InventoryManagementPage | `/manage/inventory` | A2 | V_InventoryManagementView | Trần Ngọc Tuấn | ☐ |
| 14 | OrderManagementPage | `/manage/orders` | A3 | V_OrderManagementView | Nguyễn Thế Châu | ☐ |
| 15 | PromotionManagementPage | `/manage/promotions` | A4 | V_PromotionManagementForm | Lê Hoàng Việt | ☐ |
| 16 | SalesReportPage | `/manage/reports` | A5 | V_SalesReportView | Lê Hoàng Việt | ☐ |

## Mẫu cho mỗi màn hình

Chép khối dưới đây cho màn hình của mình và điền vào.

```
### <Tên màn hình> — `<route>` (<use case>)

Cây component:
<Page>
├── <Component con>        (dùng chung / riêng)
│   └── <Component cháu>
└── ...

State: <tên state> — <kiểu> — <ý nghĩa>
API gọi: <METHOD /path> — khi nào gọi — dùng kết quả để làm gì
Điều hướng: <hành động> → <route>
Trạng thái đặc biệt: loading / rỗng / lỗi / không đủ quyền
```

## Ví dụ: LoginPage — `/login` (U2)

```
LoginPage
├── AuthLayout                    (dùng chung)
│   └── LoginForm                 (V_LoginForm)
│       ├── Input email/username  (dùng chung)
│       ├── Input password        (dùng chung)
│       ├── ErrorMessage          (dùng chung)
│       └── Button "Đăng nhập"    (dùng chung)
└── Link "Đăng ký" → /register
```

- **State:** `form` {identifier, password}, `submitting` boolean, `error` string | null.
- **API gọi:** `POST /auth/login` khi submit. Thành công thì lưu `currentUser`.
- **Điều hướng:**
  - Customer về trang đang muốn vào trước đó, mặc định `/`.
  - Staff và Admin vào Operations Portal (đề xuất trang đầu là `/manage/orders`).
- **Trạng thái đặc biệt:**
  - Sai thông tin: hiện lỗi, giữ lại email đã nhập.
  - Đang gửi: khoá nút submit.

---

<!-- Các màn hình điền bên dưới, theo thứ tự bảng tổng quan -->
