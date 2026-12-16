# Component tree (16 màn hình)

> Hạn: CP1 (16/12/2026). Mỗi người điền màn hình của mình.
>
> Nguồn: mục 4.4.1 (prototype), 4.4.2 (đặc tả giao diện), 4.4.3 (screen flow) và lớp V_* ở mục 4.2.2 của [báo cáo](../report/SYSAD_Report_Part1-4.md). Component dùng chung (Button, Input, Table, ProductCard…) do Trần Ngọc Tuấn định nghĩa trong design system; dùng lại, không tự viết mới.

## Tổng quan

| # | Màn hình | Route | Use case | Lớp View | Người phụ trách | Đã điền |
|:--:|---|---|---|---|---|:--:|
| 1 | HomePage | `/` | U5, U11 | — | Trần Quốc Tuấn (layout), Phan Hoàng Quân (RecommendationSection) | ☑ layout · ☐ Recommendation |
| 2 | RegisterPage | `/register` | U1 | V_RegistrationForm | Trần Quốc Tuấn | ☑ |
| 3 | LoginPage | `/login` | U2 | V_LoginForm | Trần Quốc Tuấn | ☑ |
| 4 | Logout modal (AccountPage) | `—` | U3 | V_LogoutConfirmationDialog | Trần Quốc Tuấn | ☑ |
| 5 | ProfilePage | `/profile` | U4 | V_ProfileForm | Trần Quốc Tuấn | ☑ |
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

---

<!-- Các màn hình điền bên dưới, theo thứ tự bảng tổng quan -->

## Khung dùng chung: layout, route guard, currentUser

**Người phụ trách:** Trần Quốc Tuấn. Mọi màn hình nằm trong một trong ba layout dưới đây; không tự viết header hay kiểm tra đăng nhập riêng.

```text
App
├── AuthProvider                       (dùng chung: giữ currentUser cho cả app)
├── I18nProvider                       (dùng chung: VI | EN, lưu localStorage)
├── Toaster                            (dùng chung: Sonner)
└── AppRoutes
    ├── StorefrontLayout               (/, /products…, /cart, /checkout, /orders…, /profile)
    │   ├── Header
    │   │   ├── Logo → /
    │   │   ├── CategoryNav            (danh mục, ví dụ Men | Women | Unisex | Sale)
    │   │   ├── SearchBar              (dùng chung, tối đa 100 ký tự)
    │   │   ├── LanguageSwitcher       (VI | EN)
    │   │   ├── CartLink               (chỉ Customer; badge số sản phẩm)
    │   │   └── AccountMenu
    │   │       ├── Guest: Link "Đăng nhập" → /login, Link "Đăng ký" → /register
    │   │       └── Đã đăng nhập: Avatar + tên ▾
    │   │           ├── "Hồ sơ" → /profile
    │   │           ├── "Đơn hàng" → /orders           (chỉ Customer)
    │   │           ├── "Trang quản lý" → /manage/…    (chỉ Staff, Admin)
    │   │           └── "Đăng xuất" → mở LogoutConfirmDialog
    │   ├── <Outlet />                 (nội dung trang)
    │   └── Footer
    ├── OperationsLayout               (/manage/*, nền #F9FAFB)
    │   ├── OpsSidebar                 (menu theo role: Staff thấy A1–A3, Admin thấy A1–A5)
    │   ├── OpsTopbar                  (LanguageSwitcher, AccountMenu)
    │   └── <Outlet />
    ├── AuthLayout                     (/login, /register: khung giữa màn hình, không có Header đầy đủ)
    ├── RequireAuth / RequireRole      (route guard, xem bảng dưới)
    ├── GuestOnlyRoute                 (/login, /register: đã đăng nhập thì chuyển đi)
    ├── ForbiddenPage                  (403: "Bạn không có quyền truy cập", nút về trang chủ)
    └── NotFoundPage                   (404)
```

- **State (AuthContext):**
  - `currentUser`: `{ userId, username, email, fullName, avatar, role } | null`.
  - `authStatus`: `'loading' | 'guest' | 'authenticated'`. Trong lúc `loading` các guard chưa quyết định, hiện `LoadingSpinner` toàn trang.
  - Hàm dùng chung: `login(identifier, password)`, `logout()`, `refreshUser()`, `setCurrentUser(user)`.
- **API gọi:**
  - `GET /users/me`: một lần khi mở app. 200 thì `authenticated`, 401 thì `guest`.
  - `GET /categories` (Trần Ngọc Tuấn): khi mở app, cho `CategoryNav`.
  - `GET /cart` (Nguyễn Thế Châu): khi Customer đăng nhập và sau mỗi thao tác giỏ, để cập nhật badge `CartLink`.
- **Route guard (theo [rbac-matrix.md](rbac-matrix.md)):**

| Guard | Guest | Đã đăng nhập, sai role | Đúng role |
|---|---|---|---|
| `RequireAuth` | Về `/login?redirect=<trang hiện tại>` | (không áp dụng) | Hiện trang |
| `RequireRole roles={[...]}` | Về `/login?redirect=<trang hiện tại>` | Hiện `ForbiddenPage` | Hiện trang |
| `GuestOnlyRoute` | Hiện trang | Customer về `/`; Staff về `/manage/orders`; Admin về `/manage/reports` | |

- **Xử lý 401 chung:** `api/client.js` gặp 401 ở bất kỳ API nào (trừ `POST /auth/login`) thì đặt `currentUser = null`, hiện toast "Phiên đăng nhập đã hết hạn" và chuyển tới `/login?redirect=…`.
- **Trạng thái đặc biệt:** `redirect` chỉ nhận đường dẫn nội bộ (bắt đầu bằng `/`, không phải `//`), sai thì về `/`.

## 1. HomePage — `/` (U5, U11)

**Người phụ trách:** Trần Quốc Tuấn (layout), Phan Hoàng Quân (RecommendationSection) · **Đặc tả:** mục 4.4.2.1

```text
HomePage
└── StorefrontLayout                   (dùng chung, gồm Header: searchInput, categoryNavLinks, languageToggle)
    ├── HeroBanner                     (riêng; ảnh + tiêu đề + Button "Mua ngay" → /products)
    ├── RecommendationSection          (Phan Hoàng Quân · recommendedGrid)
    │   ├── SectionTitle "Gợi ý cho bạn"
    │   ├── ProductCard × tối đa 8     (dùng chung)
    │   │   ├── Button "Thử đồ"        (tryOnQuickBtn → /products/:id?tryOn=1)
    │   │   └── Button "Xem"           → /products/:id
    │   ├── ProductCardSkeleton × 4    (khi đang tải)
    │   └── EmptyState                 (ẩn cả section nếu không có gợi ý)
    └── CategoryShortcutGrid           (riêng; mỗi danh mục một ô → /products?categoryId=)
```

- **State:** `recommendations` `ProductCard[]`, `loading` boolean (của RecommendationSection). HomePage không giữ state nào khác; `currentUser` lấy từ AuthContext.
- **API gọi:**
  - Recommendation API của Phan Hoàng Quân: khi vào trang, hiện tối đa 8 sản phẩm trong 2 giây (NFR). Guest vẫn gọi được (gợi ý bán chạy).
  - Danh mục dùng lại kết quả `GET /categories` đã tải ở khung chung, không gọi lại.
- **Điều hướng:**
  - Gõ từ khoá ở `SearchBar` rồi Enter → `/products?q=<từ khoá>`.
  - Bấm danh mục → `/products?categoryId=<id>`.
  - "Thử đồ" → `/products/:id?tryOn=1` (ProductPage mở sẵn panel Try-On).
- **Trạng thái đặc biệt:**
  - Gợi ý tải chậm hơn 2 giây hoặc lỗi: ẩn RecommendationSection, phần còn lại của trang vẫn dùng được.
  - Staff, Admin vào `/` vẫn xem được; `CartLink` bị ẩn vì họ không mua hàng (Q2).
- **UI guideline:** container tối đa 1280px; ProductCard lưới 2 cột (mobile 375px), 4 cột từ `lg`; ảnh có `alt` là tên sản phẩm; mọi chữ qua `t('home.*')`; giá dùng `formatVND()`.

## 2. RegisterPage — `/register` (U1)

**Người phụ trách:** Trần Quốc Tuấn · **View:** `V_RegistrationForm` · **Đặc tả:** mục 4.4.2.2

```text
RegisterPage
└── GuestOnlyRoute
    └── AuthLayout                     (dùng chung)
        ├── Logo → /
        └── RegisterForm               (V_RegistrationForm)
            ├── PageTitle "Tạo tài khoản"
            ├── Input username         (dùng chung · usernameInput)
            ├── Input email            (dùng chung · emailInput, type=email)
            ├── PasswordInput password (dùng chung, có nút hiện/ẩn · passwordInput)
            │   └── PasswordRuleHint   (riêng: ✓/✗ từng điều kiện: 8 ký tự, chữ hoa, chữ thường, số)
            ├── PasswordInput confirmPassword (confirmPasswordInput)
            ├── FormError              (dùng chung; lỗi chung không gắn với trường nào)
            ├── Button "Đăng ký"       (dùng chung, primary · registerBtn)
            └── Link "Đã có tài khoản? Đăng nhập" → /login
```

- **State:**
  - `form`: `{ username, email, password, confirmPassword }`.
  - `fieldErrors`: `{ username?, email?, password?, confirmPassword? }` (lỗi theo từng trường).
  - `formError`: string | null; `submitting`: boolean.
- **Kiểm tra ở frontend (`validateInput()`), trước khi gửi:**

| Trường | Quy tắc | Thông báo lỗi |
|---|---|---|
| username | 3–50 ký tự, chỉ chữ không dấu, số, `_` | "Tên đăng nhập 3–50 ký tự, chỉ gồm chữ, số và dấu _" |
| email | Đúng định dạng email | "Email không hợp lệ" |
| password | 8–72 ký tự, có chữ hoa, chữ thường, số | Hiện theo `PasswordRuleHint` |
| confirmPassword | Trùng `password` | "Mật khẩu nhập lại không khớp" |

- **API gọi:** `POST /auth/register` với `{ username, email, password }` (không gửi `confirmPassword`).
  - 201: toast "Đăng ký thành công, vui lòng đăng nhập" → `/login`, điền sẵn email vừa đăng ký.
  - 409 `EMAIL_TAKEN` / `USERNAME_TAKEN`: hiện lỗi ngay dưới ô email / username.
  - 400 `VALIDATION_ERROR`: gắn `details` vào từng trường (server kiểm tra lại cùng quy tắc).
- **Điều hướng:** thành công → `/login`; "Đăng nhập" → `/login`; đã đăng nhập mà mở `/register` → `GuestOnlyRoute` chuyển đi.
- **Trạng thái đặc biệt:**
  - Đang gửi: khoá nút, đổi chữ thành "Đang đăng ký…", không cho bấm 2 lần.
  - Lỗi mạng hoặc 500: `FormError` "Không kết nối được máy chủ, thử lại sau", giữ nguyên dữ liệu đã nhập (trừ 2 ô mật khẩu).
  - Lỗi hiện khi rời khỏi ô (blur) và khi bấm Đăng ký; con trỏ chuyển tới ô lỗi đầu tiên.
- **UI guideline:** mỗi ô có `<label htmlFor>`; lỗi dùng `aria-describedby` và có chữ, không chỉ đổi màu viền; mật khẩu `autocomplete="new-password"`.

## 3. LoginPage — `/login` (U2)

**Người phụ trách:** Trần Quốc Tuấn · **View:** `V_LoginForm` · **Đặc tả:** mục 4.4.2.3

```text
LoginPage
└── GuestOnlyRoute
    └── AuthLayout                     (dùng chung)
        ├── Logo → /
        └── LoginForm                  (V_LoginForm)
            ├── PageTitle "Đăng nhập"
            ├── SessionExpiredNotice   (riêng; chỉ hiện khi bị đẩy về do hết phiên)
            ├── Input identifier       (dùng chung · usernameOrEmailInput, "Tên đăng nhập hoặc email")
            ├── PasswordInput password (dùng chung · passwordInput)
            ├── FormError              (dùng chung)
            ├── Button "Đăng nhập"     (dùng chung, primary · loginBtn)
            └── Link "Chưa có tài khoản? Đăng ký" → /register
```

- **State:** `form` `{ identifier, password }`; `formError` string | null; `submitting` boolean.
- **Kiểm tra ở frontend:** cả hai ô không được để trống (chỉ khoảng trắng cũng tính là trống).
- **API gọi:** `POST /auth/login` với `{ identifier, password }`.
  - 200: `setCurrentUser(user)`, rồi chuyển trang (xem dưới).
  - 401 `INVALID_CREDENTIALS`: "Tên đăng nhập/email hoặc mật khẩu không đúng". Xoá ô mật khẩu, giữ `identifier`, đưa con trỏ về ô mật khẩu.
  - 403 `ACCOUNT_INACTIVE`: "Tài khoản đã bị khoá, vui lòng liên hệ cửa hàng".
- **Điều hướng:**
  - Có `?redirect=` hợp lệ và đúng role → về trang đó (ví dụ Guest bấm Checkout, đăng nhập xong quay lại `/checkout`).
  - Không có → dùng `redirectTo` server trả về: Customer `/`, Staff `/manage/orders`, Admin `/manage/reports`.
- **Trạng thái đặc biệt:**
  - Đang gửi: khoá nút, không cho bấm 2 lần.
  - Đến từ RegisterPage: điền sẵn email, hiện toast thành công.
  - Đến do hết phiên: hiện `SessionExpiredNotice` "Phiên đăng nhập đã hết hạn, vui lòng đăng nhập lại".
- **UI guideline:** `autocomplete="username"` và `"current-password"`; Enter trong ô mật khẩu gửi form.

## 4. Logout modal (AccountMenu) — không có route riêng (U3)

**Người phụ trách:** Trần Quốc Tuấn · **View:** `V_LogoutConfirmationDialog` · **Đặc tả:** mục 4.4.2.4

```text
AccountMenu                            (trong Header / OpsTopbar)
└── MenuItem "Đăng xuất"               → mở dialog
    └── LogoutConfirmDialog            (V_LogoutConfirmationDialog, dựa trên ConfirmDialog dùng chung)
        ├── DialogTitle "Đăng xuất?"
        ├── DialogText "Bạn có chắc muốn đăng xuất khỏi tài khoản?"   (dialogText)
        ├── Button "Huỷ"               (secondary · cancelLogoutBtn)
        └── Button "Đăng xuất"         (primary · confirmLogoutBtn)
```

- **State:** `open` boolean; `submitting` boolean; `error` string | null.
- **API gọi:** `POST /auth/logout` khi bấm "Đăng xuất" (`confirmLogout()`).
  - 204: `setCurrentUser(null)`, xoá dữ liệu riêng của người dùng đang lưu ở frontend (giỏ hàng, bộ lọc trang quản lý), đóng dialog, chuyển tới `/login`, toast "Đã đăng xuất".
  - Lỗi mạng: giữ dialog, hiện "Không đăng xuất được, thử lại". Không xoá `currentUser` ở frontend khi server chưa huỷ session, để tránh tưởng đã đăng xuất mà cookie vẫn còn hiệu lực.
- **Điều hướng:** "Huỷ", phím Esc hoặc bấm ra ngoài → đóng dialog, ở lại trang hiện tại (`cancelLogout()`); đăng xuất xong → `/login`.
- **Trạng thái đặc biệt:**
  - Đang gửi: khoá cả hai nút.
  - Focus mặc định ở nút "Huỷ" (tránh Enter là đăng xuất luôn); focus bị giữ trong dialog; đóng thì focus quay về nút mở menu.
- **UI guideline:** `role="dialog"`, `aria-modal="true"`, `aria-labelledby` trỏ tới tiêu đề; nút "Đăng xuất" dùng màu primary, không dùng màu danger.

## 5. ProfilePage — `/profile` (U4)

**Người phụ trách:** Trần Quốc Tuấn · **View:** `V_ProfileForm` · **Đặc tả:** mục 4.4.2.5

```text
ProfilePage
└── RequireAuth
    └── StorefrontLayout               (dùng chung; Staff, Admin vào từ AccountMenu của OpsTopbar)
        └── ProfileCard
            ├── PageTitle "Hồ sơ của tôi"
            ├── AvatarUploader         (riêng · avatarUploader)
            │   ├── AvatarPreview      (ảnh hiện tại hoặc chữ cái đầu tên)
            │   ├── Button "Đổi ảnh"   (mở chọn file, accept=".jpg,.png,.webp")
            │   └── UploadProgress / FieldError
            └── ProfileForm            (V_ProfileForm)
                ├── Input fullName     (dùng chung, bắt buộc · fullNameInput)
                ├── ReadOnlyField email (emailDisplay, có chú thích "Không thể thay đổi")
                ├── Input phoneNumber  (dùng chung, type=tel · phoneNumberInput)
                ├── Textarea shippingAddress (dùng chung · shippingAddressInput, đếm ký tự /500)
                ├── FormError          (dùng chung)
                └── Button "Lưu thay đổi" (primary · saveProfileBtn)
```

- **State:**
  - `profile`: dữ liệu gốc từ server (để biết đã sửa gì).
  - `form`: `{ fullName, phoneNumber, shippingAddress }`; `fieldErrors`; `formError`.
  - `loading`, `saving`, `uploadingAvatar`: boolean; `isDirty`: form khác `profile`.
- **Kiểm tra ở frontend (`validateProfile()`):**

| Trường | Quy tắc | Thông báo lỗi |
|---|---|---|
| fullName | Bắt buộc, 2–120 ký tự sau khi bỏ khoảng trắng 2 đầu | "Họ tên từ 2 đến 120 ký tự" |
| phoneNumber | Không bắt buộc; `0` + 9 số, hoặc `+` mã nước + số | "Số điện thoại không hợp lệ" |
| shippingAddress | Không bắt buộc; tối đa 500 ký tự | "Địa chỉ tối đa 500 ký tự" |
| ảnh đại diện | .jpg, .png, .webp; tối đa 2 MB | "Chỉ nhận ảnh JPG, PNG, WEBP dưới 2 MB" |

- **API gọi:**
  - `GET /users/me`: khi vào trang, điền form (`displayProfile()`).
  - `PUT /users/me`: khi bấm "Lưu thay đổi" (`editProfile()`). 200 thì cập nhật `profile`, `refreshUser()` để Header đổi tên, toast "Đã lưu thay đổi" (`showUpdateStatus()`). 400 thì gắn lỗi vào từng trường.
  - `POST /users/me/avatar` (multipart): ngay khi chọn file hợp lệ, không chờ bấm Lưu. 200 thì đổi `AvatarPreview` và avatar trên Header.
- **Điều hướng:** Guest mở `/profile` → `/login?redirect=/profile`; trang không tự chuyển đi sau khi lưu.
- **Trạng thái đặc biệt:**
  - Đang tải: skeleton cho form; lỗi tải: `ErrorMessage` có nút "Thử lại".
  - Nút "Lưu thay đổi" chỉ bật khi `isDirty` và không có lỗi; đang lưu thì khoá nút.
  - File sai loại hoặc quá 2 MB: báo lỗi ngay, không gửi lên server.
  - Hết phiên trong lúc sửa (401): xử lý 401 chung đưa về `/login`; dữ liệu chưa lưu sẽ mất (chấp nhận ở bản này).
- **UI guideline:** card trắng `rounded-lg`, desktop 2 cột (avatar trái, form phải), mobile xếp dọc; ô email nền `#F9FAFB`, có `aria-readonly`; toast thành công dùng Sonner.

## 6. ProductCatalogPage — `/products` (U5)

**Người phụ trách:** Trần Ngọc Tuấn

```text
ProductCatalogPage
└── StorefrontLayout                (dùng chung)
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
```

- **State:** `filters` `{ q, categoryId, size, color, minPrice, maxPrice, page }`, `products` ProductSummary[], `categories` Category[], `total` number, `loading` boolean, `error` string | null.
- **API gọi:** `GET /categories` khi mount; `GET /products?...` khi mount hoặc đổi `filters` (đồng bộ với query string trên URL).
- **Điều hướng:** Bấm vào `ProductCard` → `/products/:id`.
- **Trạng thái đặc biệt:** Đang tải hiện `LoadingSpinner`; không có kết quả hiện `EmptyState` kèm nút xoá bộ lọc; `minPrice > maxPrice` hiện lỗi inline.

## 7. ProductPage — `/products/:id` (U5, U6, U10)

**Người phụ trách:** Trần Ngọc Tuấn

```text
ProductPage
└── StorefrontLayout                (dùng chung)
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
```

- **State:** `product` ProductDetail | null, `selectedColor` string, `selectedSize` string, `selectedVariant` ProductVariant | null, `quantity` number, `showSizeChart` boolean, `showTryOn` boolean, `loading` boolean.
- **API gọi:** `GET /products/:id` khi mount; `POST /activities` (ghi `VIEW` — Quân); `POST /cart/items` khi bấm Thêm vào giỏ (Châu).
- **Điều hướng:** Khách (Guest) bấm Thêm vào giỏ → chuyển `/login` (kèm redirect về lại trang này).
- **Trạng thái đặc biệt:** Sản phẩm không tồn tại/bị ẩn → hiện trang 404; biến thể hết hàng (`availableQuantity === 0`) → disable size tương ứng và khoá nút Thêm vào giỏ.

## 12. ProductManagementPage — `/manage/products` (A1)

**Người phụ trách:** Trần Ngọc Tuấn

```text
ProductManagementPage
└── OperationsLayout                (dùng chung)
    ├── PageToolbar                 (SearchBar + Button "Thêm sản phẩm")
    ├── ProductTable                (Table + StatusTag + Pagination dùng chung)
    └── ProductFormModal            (Modal dùng chung — V_ProductManagementForm)
        ├── BasicInfoFields         (Input, Select, Textarea dùng chung)
        ├── ImageUploader           (riêng)
        └── VariantMatrixEditor     (riêng)
```

- **State:** `products` ProductSummary[], `categories` Category[], `editingProduct` ProductDetail | null, `isModalOpen` boolean, `formErrors` object, `submitting` boolean.
- **API gọi:** `GET /products?includeInactive=true` khi mount; `POST /products/upload-image` khi chọn ảnh; `POST /products` / `PUT /products/:id` khi lưu form; `PATCH /products/:id/deactivate` khi ẩn sản phẩm.
- **Điều hướng:** Chỉ `STAFF`, `ADMIN` được vào (Customer → 403, Guest → `/login`).
- **Trạng thái đặc biệt:** Lỗi validate (trùng cặp size/màu, giá ≤ 0) hiển thị trực tiếp dưới từng trường; đang lưu khoá nút Submit.

## 13. InventoryManagementPage — `/manage/inventory` (A2)

**Người phụ trách:** Trần Ngọc Tuấn

```text
InventoryManagementPage
└── OperationsLayout                (dùng chung)
    ├── InventoryToolbar            (SearchSelect + Toggle "Sắp hết hàng")
    └── InventoryTable              (Table + StatusTag + Pagination dùng chung — V_InventoryManagementView)
        └── InlineStockRow          (Input số lượng + Button "Cập nhật")
```

- **State:** `inventoryList` InventoryItem[], `lowStockOnly` boolean, `draftQuantities` Record<variantId, number>, `updatingId` number | null, `error` string | null.
- **API gọi:** `GET /inventory?lowStockOnly=...` khi mount/lọc; `PATCH /inventory/:variantId` khi bấm Cập nhật.
- **Điều hướng:** Chỉ `STAFF`, `ADMIN` được vào (Customer → 403, Guest → `/login`).
- **Trạng thái đặc biệt:** Nhập số âm → báo lỗi 400; nhập nhỏ hơn `reservedQuantity` → báo lỗi 409; tồn kho khả dụng ≤ 5 hiện `StatusTag` cảnh báo `LOW_STOCK`.
