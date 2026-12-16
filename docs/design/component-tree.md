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
| 6 | ProductCatalogPage | `/products` | U5 | V_ProductCatalogView | Trần Ngọc Tuấn | ☑ |
| 7 | ProductPage | `/products/:id` | U5, U10 | V_ProductDetailView, V_VisualTryOnView | Trần Ngọc Tuấn, Phan Hoàng Quân (VisualTryOn) | ☑ |
| 8 | ShoppingCartPage | `/cart` | U6 | V_ShoppingCartView | Nguyễn Thế Châu | ☐ |
| 9 | CheckoutPage | `/checkout` | U7 | V_CheckoutForm | Nguyễn Thế Châu | ☐ |
| 10 | OrderTrackingPage | `/orders` | U8 | V_OrderTrackingView | Nguyễn Thế Châu | ☐ |
| 11 | ProductReviewPage | `/orders/:id/review` | U9 | V_ProductReviewForm | Lê Hoàng Việt | ☐ |
| 12 | ProductManagementPage | `/manage/products` | A1 | V_ProductManagementForm | Trần Ngọc Tuấn | ☑ |
| 13 | InventoryManagementPage | `/manage/inventory` | A2 | V_InventoryManagementView | Trần Ngọc Tuấn | ☑ |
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
```

### ProductCatalogPage — `/products` (U5)

ProductCatalogPage
└── MainLayout                      (dùng chung)
├── CatalogHeader               (riêng — V_ProductCatalogView)
│   ├── SearchBar               (dùng chung)
│   └── ResultCount
├── FilterSidebar / MobileDrawer(riêng)
│   ├── CategoryCheckboxGroup
│   ├── SizePillSelector
│   ├── ColorSwatchSelector
│   └── PriceRangeInputs        (Input dùng chung)
├── ProductGrid
│   └── ProductCard[]           (dùng chung)
└── Pagination                  (dùng chung)

- **State:** `filters` `{ q, categoryId, size, color, minPrice, maxPrice, page }`, `products` ProductSummary[], `categories` Category[], `total` number, `loading` boolean, `error` string | null.
- **API gọi:** `GET /categories` khi mount; `GET /products?...` khi mount hoặc đổi `filters` (đồng bộ với query string trên URL).
- **Điều hướng:** Bấm vào `ProductCard` → `/products/:id`.
- **Trạng thái đặc biệt:** Đang tải hiện `LoadingSpinner`; không có kết quả hiện `EmptyState` kèm nút xoá bộ lọc; `minPrice > maxPrice` hiện lỗi inline.

### ProductPage — `/products/:id` (U5, U6, U10)

ProductPage
└── MainLayout                      (dùng chung)
├── ProductGallery              (riêng — V_ProductDetailView)
├── ProductInfoPanel            (riêng)
│   ├── ColorSwatches
│   ├── SizeRadioGroup
│   ├── SizeChartModal          (Modal dùng chung)
│   ├── QuantityStepper
│   ├── Button "Thêm vào giỏ"   (dùng chung)
│   └── Button "Thử đồ ảo"      (dùng chung)
├── VisualTryOnPanel            (V_VisualTryOnView — Phan Hoàng Quân)
├── ProductReviewList           (Lê Hoàng Việt)
└── RecommendationSection       (V_RecommendationSection — Phan Hoàng Quân)

- **State:** `product` ProductDetail | null, `selectedColor` string, `selectedSize` string, `selectedVariant` ProductVariant | null, `quantity` number, `showSizeChart` boolean, `showTryOn` boolean, `loading` boolean.
- **API gọi:** `GET /products/:id` khi mount; `POST /activities` (ghi `VIEW` — Quân); `POST /cart/items` khi bấm Thêm vào giỏ (Châu).
- **Điều hướng:** Khách (Guest) bấm Thêm vào giỏ → chuyển `/login` (kèm redirect về lại trang này).
- **Trạng thái đặc biệt:** Sản phẩm không tồn tại/bị ẩn → hiện trang 404; biến thể hết hàng (`availableQuantity === 0`) → disable size tương ứng và khoá nút Thêm vào giỏ.

### ProductManagementPage — `/manage/products` (A1)

ProductManagementPage
└── OperationsLayout                (dùng chung)
├── PageToolbar                 (SearchBar + Button "Thêm sản phẩm")
├── ProductTable                (Table + StatusTag + Pagination dùng chung)
└── ProductFormModal            (Modal dùng chung — V_ProductManagementForm)
├── BasicInfoFields         (Input, Select, Textarea dùng chung)
├── ImageUploader           (riêng)
└── VariantMatrixEditor     (riêng)

- **State:** `products` ProductSummary[], `categories` Category[], `editingProduct` ProductDetail | null, `isModalOpen` boolean, `formErrors` object, `submitting` boolean.
- **API gọi:** `GET /products?includeInactive=true` khi mount; `POST /products/upload-image` khi chọn ảnh; `POST /products` / `PUT /products/:id` khi lưu form; `PATCH /products/:id/deactivate` khi ẩn sản phẩm.
- **Điều hướng:** Chỉ `STAFF`, `ADMIN` được vào (Customer → 403, Guest → `/login`).
- **Trạng thái đặc biệt:** Lỗi validate (trùng cặp size/màu, giá ≤ 0) hiển thị trực tiếp dưới từng trường; đang lưu khoá nút Submit.

### InventoryManagementPage — `/manage/inventory` (A2)

InventoryManagementPage
└── OperationsLayout                (dùng chung)
├── InventoryToolbar            (SearchSelect + Toggle "Sắp hết hàng")
└── InventoryTable              (Table + StatusTag + Pagination dùng chung — V_InventoryManagementView)
└── InlineStockRow          (Input số lượng + Button "Cập nhật")

- **State:** `inventoryList` InventoryItem[], `lowStockOnly` boolean, `draftQuantities` Record<variantId, number>, `updatingId` number | null, `error` string | null.
- **API gọi:** `GET /inventory?lowStockOnly=...` khi mount/lọc; `PATCH /inventory/:variantId` khi bấm Cập nhật.
- **Điều hướng:** Chỉ `STAFF`, `ADMIN` được vào (Customer → 403, Guest → `/login`).
- **Trạng thái đặc biệt:** Nhập số âm → báo lỗi 400; nhập nhỏ hơn `reservedQuantity` → báo lỗi 409; tồn kho khả dụng ≤ 5 hiện `StatusTag` cảnh báo `LOW_STOCK`.