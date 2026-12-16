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
| 8 | ShoppingCartPage | `/cart` | U6 | V_ShoppingCartView | Nguyễn Thế Châu | ☑ |
| 9 | CheckoutPage | `/checkout` | U7 | V_CheckoutForm | Nguyễn Thế Châu | ☑ |
| 10 | OrderTrackingPage | `/orders` | U8 | V_OrderTrackingView | Nguyễn Thế Châu | ☑ |
| 11 | ProductReviewPage | `/orders/:id/review` | U9 | V_ProductReviewForm | Lê Hoàng Việt | ☐ |
| 12 | ProductManagementPage | `/manage/products` | A1 | V_ProductManagementForm | Trần Ngọc Tuấn | ☐ |
| 13 | InventoryManagementPage | `/manage/inventory` | A2 | V_InventoryManagementView | Trần Ngọc Tuấn | ☐ |
| 14 | OrderManagementPage | `/manage/orders` | A3 | V_OrderManagementView | Nguyễn Thế Châu | ☑ |
| 15 | PromotionManagementPage | `/manage/promotions` | A4 | V_PromotionManagementForm | Lê Hoàng Việt | ☐ |
| 16 | SalesReportPage | `/manage/reports` | A5 | V_SalesReportView | Lê Hoàng Việt | ☐ |

## Quy ước áp dụng cho các màn hình TV3

Các màn hình dưới đây tuân theo `ui-guidelines.md`: React 19 + Vite; Tailwind CSS v4; Lucide React; shared UI components trong `frontend/src/components/ui/`; Sonner hoặc React Hot Toast cho feedback; i18next/react-i18next cho nhãn VI/EN. Storefront dùng nền trắng; Operations Portal dùng `#F9FAFB`; primary `#111827`; border `#E5E7EB`; body 14px/20px; spacing bội số 4px; inputs/buttons `rounded-md`, cards/panels `rounded-lg`. Responsive từ 375px mobile tới desktop, container tối đa 1280px. Tuân thủ WCAG 2.1 basics: label rõ ràng, alt cho ảnh, keyboard navigation và focus state.

## 8. ShoppingCartPage — `/cart` (U6: Manage shopping cart)

**Người phụ trách:** Nguyễn Thế Châu · **View:** `V_ShoppingCartView`

**Cây component:**
```text
ShoppingCartPage
├── StorefrontLayout (dùng chung)
│   ├── Header (dùng chung: logo, navigation, VI | EN, account, cart count)
│   ├── Breadcrumb (dùng chung)
│   └── MainContainer (max-width 1280px, responsive padding)
│       ├── PageHeader
│       │   ├── PageTitle "Shopping Cart" (H1: 28px/36px, semibold)
│       │   └── CartItemCount
│       ├── CartContent (desktop: 2 columns; mobile: stacked)
│       │   ├── CartItemList
│       │   │   └── CartItemRow (lặp theo cart item)
│       │   │       ├── ProductThumbnail (img có alt mô tả)
│       │   │       ├── ProductInformation (name, variant/size/color)
│       │   │       ├── UnitPrice (formatVND)
│       │   │       ├── QuantityControl (Button/Input dùng chung)
│       │   │       ├── LineTotal (formatVND)
│       │   │       └── RemoveItemButton (Button variant=danger/outline, Trash2)
│       │   └── OrderSummaryCard (desktop: sticky; mobile: below list)
│       │       ├── SubtotalRow
│       │       ├── ShippingNotice (phí vận chuyển xác định ở checkout)
│       │       ├── TotalRow
│       │       └── Button "Proceed to Checkout" (primary)
│       ├── EmptyState (dùng chung; icon ShoppingBag; link /products)
│       └── LoadingSpinner / ErrorMessage (dùng chung)
└── ToastProvider (Sonner hoặc React Hot Toast, dùng chung)
```

- **State:**
  - `cart`: `{ cartId, items: [{ cartItemId, productId, variantId, productName, imageUrl, variantLabel, unitPrice, quantity, availableStock, lineTotal }], subtotal, itemCount } | null`.
  - `loading`: boolean; `updatingItemIds`: Set; `removingItemId`: string | null.
  - `error`: string | null; `fieldErrors`: object cho quantity validation.
- **API gọi:**
  - `GET /cart` — khi vào trang hoặc sau mutation; lấy giỏ hiện tại của user đang đăng nhập.
  - `PATCH /cart/items/{cartItemId}` — khi thay đổi quantity; backend kiểm tra lại stock và trả cart đã tính lại.
  - `DELETE /cart/items/{cartItemId}` — khi xóa item; sau thành công tải lại cart.
- **Điều hướng:**
  - `Proceed to Checkout` → `/checkout` (chỉ bật khi cart có item hợp lệ).
  - `Continue Shopping` trong EmptyState → `/products`.
  - Remove item → cập nhật tại chỗ sau khi API thành công, không điều hướng.
- **Trạng thái đặc biệt:**
  - Loading: skeleton hoặc `LoadingSpinner`; khóa thao tác trên item đang cập nhật.
  - Empty: `EmptyState` dùng chung, không hiển thị OrderSummaryCard.
  - Out of stock / quantity vượt tồn: `StatusTag` danger/warning và thông báo cụ thể; không cho checkout nếu cart không hợp lệ.
  - API error: toast + ErrorMessage có nút Retry; giữ dữ liệu đang hiển thị nếu có thể.
  - Responsive: mobile 375px, danh sách dạng card dọc; từ `lg` hiển thị list + summary hai cột.
- **UI guideline:** Tailwind CSS v4; Lucide React (`ShoppingBag`, `Trash2`, `Minus`, `Plus`, `ArrowRight`); màu primary `#111827`, border `#E5E7EB`, muted `#6B7280`; card `rounded-lg`, input/button `rounded-md`; spacing bội số 4px. Body 14px/20px. Tất cả label có `htmlFor`; thao tác dùng được bằng keyboard; text qua `t('cart.*')`; tiền dùng `formatVND()`.

## 9. CheckoutPage — `/checkout` (U7: Place order and make payment)

**Người phụ trách:** Nguyễn Thế Châu · **View:** `V_CheckoutForm`

**Cây component:**
```text
CheckoutPage
├── StorefrontLayout (dùng chung)
│   ├── Header (dùng chung)
│   ├── Breadcrumb (dùng chung)
│   └── MainContainer
│       ├── PageHeader
│       │   └── PageTitle "Checkout" (H1)
│       ├── CheckoutLayout (desktop: form + summary; mobile: stacked)
│       │   ├── CheckoutForm
│       │   │   ├── DeliveryInformationSection (H2)
│       │   │   │   ├── Input fullName (label, required, error)
│       │   │   │   ├── Input phone (label, required, error)
│       │   │   │   ├── Input addressLine (label, required, error)
│       │   │   │   ├── Select province/city (dùng chung)
│       │   │   │   ├── Select district/ward (dùng chung, nếu dữ liệu địa chỉ hỗ trợ)
│       │   │   │   └── Textarea deliveryNote (optional)
│       │   │   ├── PaymentMethodSection (H2)
│       │   │   │   ├── RadioCard "VNPay"
│       │   │   │   └── RadioCard "MoMo"
│       │   │   ├── OrderReviewSection
│       │   │   │   └── CheckoutItemRow (ảnh alt, tên, variant, quantity, line total)
│       │   │   └── Button "Place Order & Pay" (primary, loading/disabled)
│       │   └── OrderSummaryCard
│       │       ├── SubtotalRow
│       │       ├── DiscountRow (chỉ hiển thị nếu có promotion/discount)
│       │       ├── ShippingFeeRow
│       │       └── GrandTotalRow (formatVND)
│       ├── LoadingSpinner / ErrorMessage (dùng chung)
│       └── PaymentRedirectNotice (thông báo chuyển tới cổng thanh toán)
└── ToastProvider (dùng chung)
```

- **State:**
  - `checkoutForm`: `{ fullName, phone, addressLine, province, district, ward, deliveryNote }`.
  - `paymentMethod`: `'VNPAY' | 'MOMO' | null`.
  - `cartSummary`: items, subtotal, discount, shippingFee, total.
  - `submitting`: boolean; `errors`: validation errors theo field; `pageError`: string | null.
- **API gọi:**
  - `GET /cart` — khi mở checkout; xác nhận cart vẫn còn item và hiển thị giá hiện tại.
  - `POST /orders` — khi submit thông tin giao hàng và phương thức thanh toán; backend validate cart/stock, tạo pending order, reserve stock và tạo payment attempt. Response chứa order và payment redirect URL.
  - `GET /orders/{orderId}` — truy vấn trạng thái order khi người dùng quay lại từ payment provider; không tin kết quả thanh toán từ query string trên browser.
- **Điều hướng:**
  - Submit thành công → chuyển browser tới `paymentUrl` do backend trả về (VNPay/MoMo).
  - Return từ gateway → `/checkout/result?orderId=...`; trang kết quả phải gọi backend để lấy trạng thái xác thực.
  - Checkout thành công và order đã được xác nhận → `/orders`.
  - Cart rỗng/hết hàng → `/cart` hoặc `/products`.
- **Trạng thái đặc biệt:**
  - Loading cart: `LoadingSpinner`; cart rỗng hoặc không còn hợp lệ: thông báo và link quay lại `/cart`.
  - Validation: lỗi cạnh input tương ứng; không chỉ dùng màu để truyền đạt lỗi.
  - Submitting: disable submit và payment selection để tránh double submit.
  - Payment pending: hiển thị “Đang chờ xác nhận thanh toán”; polling/query backend có giới hạn, không tự đánh dấu paid từ Return URL.
  - Payment failed: hiển thị thất bại và cho phép thử lại nếu order còn `PENDING` và chưa hết hạn.
  - Timeout: hiển thị order đã hết hạn; không tự khôi phục order khi có callback thành công muộn.
  - Responsive: mobile 375px form trước, summary sau; desktop từ `lg` hai cột.
- **UI guideline:** Tailwind CSS v4 + Lucide (`MapPin`, `CreditCard`, `Wallet`, `ShieldCheck`, `ArrowLeft`); dùng shared `Input`, `Select`, `Textarea`, `Button`, `Badge`, `LoadingSpinner`; status dùng `StatusTag`; primary `#111827`, warning `#B45309`, danger `#B91C1C`; labels bắt buộc có `htmlFor`; mọi nội dung qua i18n `t('checkout.*')`; tiền dùng `formatVND()`; ngày giờ theo locale `DD/MM/YYYY HH:mm` (VI) hoặc `YYYY-MM-DD HH:mm` (EN).

## 10. OrderTrackingPage — `/orders` (U8: Track order)

**Người phụ trách:** Nguyễn Thế Châu · **View:** `V_OrderTrackingView`

**Cây component:**
```text
OrderTrackingPage
├── StorefrontLayout (dùng chung)
│   ├── Header (dùng chung)
│   └── MainContainer
│       ├── PageHeader
│       │   └── PageTitle "My Orders" (H1)
│       ├── OrderFilterBar
│       │   ├── Select orderStatus (All, Pending, Confirmed, Shipping, Delivered, Cancelled)
│       │   └── Input searchOrder (order code, nếu API hỗ trợ)
│       ├── OrderList
│       │   └── OrderCard (lặp theo order)
│       │       ├── OrderHeader (order code, created date, StatusTag)
│       │       ├── OrderItemPreview (thumbnail alt, product name, variant, quantity)
│       │       ├── OrderAmount (formatVND)
│       │       ├── ShipmentSummary (carrier, tracking number, shipment status nếu có)
│       │       └── Button "View Tracking" (outline, Truck)
│       ├── OrderDetailDrawer / OrderDetailPage
│       │   ├── OrderStatusTimeline (các mốc order status)
│       │   ├── DeliveryAddress
│       │   ├── OrderItemsTable (responsive rows/cards)
│       │   ├── PaymentSummary
│       │   └── ShipmentTrackingPanel
│       │       ├── CarrierName
│       │       ├── TrackingNumber
│       │       ├── ShipmentStatusTag
│       │       └── EstimatedDelivery (chỉ khi backend có dữ liệu)
│       ├── Pagination (dùng chung)
│       ├── EmptyState (dùng chung)
│       └── LoadingSpinner / ErrorMessage (dùng chung)
└── ToastProvider (dùng chung)
```

- **State:** `orders`, `selectedOrder`, `trackingDetails`, `filters: { status, keyword, page, limit }`, `pagination`, `loading`, `detailLoading`, `error`.
- **API gọi:**
  - `GET /orders` — khi mở trang, đổi filter hoặc page; chỉ trả các order thuộc customer hiện tại.
  - `GET /orders/{orderId}` — khi mở chi tiết; backend kiểm tra quyền sở hữu trước khi trả dữ liệu.
  - `GET /orders/{orderId}/tracking` — khi mở phần tracking; trả shipment/carrier/tracking status nếu đã có shipment.
- **Điều hướng:**
  - Chọn order → mở detail drawer hoặc `/orders/{orderId}` (tùy router nhóm chọn).
  - Nút Continue Shopping → `/products`.
  - Review item đã mua → `/orders/{orderId}/review` (chỉ hiển thị khi đủ điều kiện theo U9).
- **Trạng thái đặc biệt:**
  - Loading list/detail: shared `LoadingSpinner` hoặc skeleton.
  - Chưa có order: `EmptyState` + CTA `/products`.
  - Chưa có shipment: hiển thị trạng thái đơn hàng và nội dung “Chưa có thông tin vận chuyển”, không hiển thị tracking giả.
  - Không tìm thấy order: ErrorMessage/404.
  - Order của customer khác: backend trả 403/404; UI không tiết lộ thông tin.
  - Responsive: mobile card list và timeline dọc; desktop có thể dùng shared `Table` + Pagination.
- **UI guideline:** shared `Table`, `Pagination`, `Badge/StatusTag`, `EmptyState`, `LoadingSpinner`; Lucide (`Package`, `Truck`, `MapPin`, `Clock`, `ChevronRight`); status colors theo guideline: success `#15803D` cho DELIVERED, warning `#B45309` cho PENDING/SHIPPING, danger `#B91C1C` cho CANCELLED. Dùng i18n, `formatVND()` và date formatter theo locale. Đảm bảo timeline có text/icon, không chỉ biểu thị bằng màu.

## 14. OrderManagementPage — `/manage/orders` (A3: Process orders)

**Người phụ trách:** Nguyễn Thế Châu · **View:** `V_OrderManagementView`

**Cây component:**
```text
OrderManagementPage
├── OperationsLayout (dùng chung: sidebar, topbar, content)
│   ├── OperationsSidebar (navigation /manage/*)
│   ├── OperationsTopbar (current user, language switcher)
│   └── MainContainer (background #F9FAFB, max-width 1280px)
│       ├── PageHeader
│       │   ├── PageTitle "Order Management" (H1)
│       │   └── PageDescription
│       ├── OrderMetricCards (optional, chỉ dùng nếu dữ liệu summary có API)
│       │   ├── PendingOrdersCount
│       │   ├── ProcessingOrdersCount
│       │   └── ShippingOrdersCount
│       ├── OrderToolbar
│       │   ├── Input searchOrder (order code/customer, label rõ ràng)
│       │   ├── Select statusFilter
│       │   ├── DateRangeFilter (nếu API hỗ trợ)
│       │   └── Button "Apply filters" (secondary)
│       ├── OrderTable (shared Table)
│       │   ├── OrderCodeColumn
│       │   ├── CustomerColumn
│       │   ├── CreatedAtColumn
│       │   ├── TotalColumn (formatVND)
│       │   ├── PaymentStatusColumn (StatusTag)
│       │   ├── OrderStatusColumn (StatusTag)
│       │   └── ActionsColumn
│       │       ├── Button "View details" (outline, Eye)
│       │       └── Button "Update status" (primary, nếu role được phép)
│       ├── Pagination (shared)
│       ├── OrderDetailDrawer
│       │   ├── CustomerAndDeliveryInfo
│       │   ├── OrderItemsTable
│       │   ├── PaymentInformation
│       │   └── ShipmentInformation
│       ├── UpdateOrderStatusDialog (shared Modal/ConfirmDialog)
│       │   ├── CurrentStatusTag
│       │   ├── Select nextStatus (chỉ transition hợp lệ)
│       │   ├── Input carrier (khi chuyển SHIPPING)
│       │   ├── Input trackingNumber (khi chuyển SHIPPING)
│       │   ├── ValidationMessage
│       │   ├── Button "Cancel" (secondary)
│       │   └── Button "Confirm update" (primary, loading)
│       ├── EmptyState (dùng chung)
│       └── LoadingSpinner / ErrorMessage (dùng chung)
└── ToastProvider (Sonner hoặc React Hot Toast)
```

- **State:** `orders`, `filters: { status, keyword, fromDate, toDate, page, limit }`, `pagination`, `selectedOrder`, `statusDialog: { open, orderId, currentStatus, nextStatus }`, `shipmentForm: { carrier, trackingNumber }`, `loading`, `saving`, `error`.
- **API gọi:**
  - `GET /admin/orders` — khi vào trang, đổi filter hoặc page; yêu cầu role Staff/Admin.
  - `GET /admin/orders/{orderId}` — khi mở chi tiết.
  - `PATCH /admin/orders/{orderId}/status` — khi xác nhận cập nhật trạng thái; gửi `nextStatus` và shipment fields khi cần. Backend validate transition và quyền; chuyển `CONFIRMED → SHIPPING` tạo shipment trong transaction.
- **Điều hướng:**
  - Chọn order → mở `OrderDetailDrawer`, giữ nguyên route.
  - Cập nhật thành công → đóng dialog, refresh list/detail, hiển thị toast.
  - Không có điều hướng ra storefront; các link tới customer profile (nếu có) phụ thuộc module TV1.
- **Trạng thái đặc biệt:**
  - Không có quyền Staff/Admin: route guard chuyển về trang phù hợp hoặc hiển thị 403.
  - Loading: skeleton; empty filter result: shared `EmptyState` có nút clear filters.
  - Invalid transition: API trả 409; giữ dialog mở và hiển thị lỗi, không optimistic-update trạng thái.
  - Khi chọn `SHIPPING`, yêu cầu carrier/tracking theo quy tắc backend; không tạo shipment trùng.
  - Không cho Admin/Staff chuyển `CONFIRMED → CANCELLED` khi chưa có refund và stock-restoration workflow.
  - DELIVERED: hiển thị trạng thái chỉ đọc sau khi hoàn tất; shipment lưu `deliveredAt`.
  - Responsive: desktop dùng shared Table; mobile chuyển mỗi row thành order card với action menu; bảng không tràn ngang ở 375px.
- **UI guideline:** Operations background `#F9FAFB`; panels/cards trắng, border `#E5E7EB`, `rounded-lg`; shared `Table`, `Pagination`, `Input`, `Select`, `Button`, `Modal/ConfirmDialog`, `Badge/StatusTag`, `EmptyState`, `LoadingSpinner`; Lucide (`Search`, `Eye`, `Truck`, `ClipboardList`, `Filter`, `RefreshCw`); H1 28px/36px, H2 20px/28px, body 14px/20px, caption 12px/16px. Dùng i18n `t('orders.*')`, `formatVND()` và date formatter. Có label cho tất cả controls, keyboard navigation, Escape đóng dialog, focus rõ ràng.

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
