# Component tree (16 màn hình)

> Hạn: CP1 (16/12/2026). Mỗi người điền màn hình của mình.
>
> Nguồn: mục 4.4.1 (prototype), 4.4.2 (đặc tả giao diện), 4.4.3 (screen flow) và lớp V_* ở mục 4.2.2 của [báo cáo](../report/SYSAD_Report_Part1-4.md). Component dùng chung (Button, Input, Table, ProductCard…) do Trần Ngọc Tuấn định nghĩa trong design system; dùng lại, không tự viết mới.

## Tổng quan

| # | Màn hình | Route | Use case | Lớp View | Người phụ trách | Đã điền |
|:--:|---|---|---|---|---|:--:|
| 1 | HomePage | `/` | U5, U11 | — | Trần Quốc Tuấn (layout và RecommendationSection) | ☑ |
| 2 | RegisterPage | `/register` | U1 | V_RegistrationForm | Trần Quốc Tuấn | ☑ |
| 3 | LoginPage | `/login` | U2 | V_LoginForm | Trần Quốc Tuấn | ☑ |
| 4 | Logout modal (AccountPage) | `—` | U3 | V_LogoutConfirmationDialog | Trần Quốc Tuấn | ☑ |
| 5 | ProfilePage | `/profile` | U4 | V_ProfileForm | Trần Quốc Tuấn | ☑ |
| 6 | ProductCatalogPage | `/products` | U5 | V_ProductCatalogView | Trần Ngọc Tuấn | ☑ |
| 7 | ProductPage | `/products/:id` | U5, U10 | V_ProductDetailView, V_VisualTryOnView | Trần Ngọc Tuấn, Trần Quốc Tuấn (VisualTryOn) | ☑ |
| 8 | ShoppingCartPage | `/cart` | U6 | V_ShoppingCartView | Nguyễn Thế Châu | ☑ |
| 9 | CheckoutPage | `/checkout` | U7 | V_CheckoutForm | Nguyễn Thế Châu | ☑ |
| 10 | OrderTrackingPage | `/orders` | U8 | V_OrderTrackingView | Nguyễn Thế Châu | ☑ |
| 11 | ProductReviewPage | `/orders/:id/review` | U9 | V_ProductReviewForm | Lê Hoàng Việt | ☑ |
| 12 | ProductManagementPage | `/manage/products` | A1 | V_ProductManagementForm | Trần Ngọc Tuấn | ☑ |
| 13 | InventoryManagementPage | `/manage/inventory` | A2 | V_InventoryManagementView | Trần Ngọc Tuấn | ☑ |
| 14 | OrderManagementPage | `/manage/orders` | A3 | V_OrderManagementView | Nguyễn Thế Châu | ☑ |
| 15 | PromotionManagementPage | `/manage/promotions` | A4 | V_PromotionManagementForm | Lê Hoàng Việt | ☑ |
| 16 | SalesReportPage | `/manage/reports` | A5 | V_SalesReportView | Lê Hoàng Việt | ☑ |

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

**Người phụ trách:** Trần Quốc Tuấn (layout và RecommendationSection) · **Đặc tả:** mục 4.4.2.1

```text
HomePage
└── StorefrontLayout                   (dùng chung, gồm Header: searchInput, categoryNavLinks, languageToggle)
    ├── HeroBanner                     (riêng; ảnh + tiêu đề + Button "Mua ngay" → /products)
    ├── RecommendationSection          (Trần Quốc Tuấn · recommendedGrid)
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
  - `GET /recommendations?limit=8` (Trần Quốc Tuấn): khi vào trang, hiện tối đa 8 sản phẩm trong 2 giây (NFR). Guest vẫn gọi được (gợi ý bán chạy). Chi tiết ở mục "Thành phần dùng trong nhiều màn hình".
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
    ├── VisualTryOnPanel            (V_VisualTryOnView — Trần Quốc Tuấn)
    ├── ProductReviewList           (Lê Hoàng Việt)
    └── RecommendationSection       (V_RecommendationSection — Trần Quốc Tuấn)
```

- **State:** `product` ProductDetail | null, `selectedColor` string, `selectedSize` string, `selectedVariant` ProductVariant | null, `quantity` number, `showSizeChart` boolean, `showTryOn` boolean, `loading` boolean.
- **API gọi:** `GET /products/:id` khi mount; `RecommendationSection` ghi `VIEW` qua `POST /activities`; `POST /cart/items` khi bấm Thêm vào giỏ (Châu).
- **Điều hướng:** Khách (Guest) bấm Thêm vào giỏ → chuyển `/login` (kèm redirect về lại trang này).
- **Trạng thái đặc biệt:** Sản phẩm không tồn tại/bị ẩn → hiện trang 404; biến thể hết hàng (`availableQuantity === 0`) → disable size tương ứng và khoá nút Thêm vào giỏ.

## Quy ước cho màn hình 8, 9, 10, 14 (Nguyễn Thế Châu)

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
│       │   │   │   ├── Input recipientName (label, required, error; điền sẵn fullName từ hồ sơ)
│       │   │   │   ├── Input contactPhone (label, required, error; điền sẵn phoneNumber từ hồ sơ)
│       │   │   │   ├── Textarea shippingAddress (label, required, ≤ 500 ký tự; điền sẵn từ hồ sơ)
│       │   │   │   └── Textarea deliveryNote (optional, ≤ 500 ký tự)
│       │   │   ├── PaymentMethodSection (H2)
│       │   │   │   ├── RadioCard "VNPay"
│       │   │   │   └── RadioCard "MoMo"
│       │   │   ├── OrderReviewSection
│       │   │   │   └── CheckoutItemRow (ảnh alt, tên, variant, quantity, line total)
│       │   │   └── Button "Place Order & Pay" (primary, loading/disabled)
│       │   └── OrderSummaryCard
│       │       ├── PromoCodeField (V_CheckoutForm.promoCodeField)
│       │       │   ├── Input promotionCode (≤ 20 ký tự, tự chuyển in hoa)
│       │       │   ├── Button "Áp dụng" / "Bỏ mã"
│       │       │   └── ErrorMessage (lỗi PROMO_*)
│       │       ├── SubtotalRow
│       │       ├── DiscountRow (chỉ hiển thị nếu có promotion/discount)
│       │       ├── ShippingFeeRow
│       │       └── GrandTotalRow (formatVND)
│       ├── LoadingSpinner / ErrorMessage (dùng chung)
│       └── PaymentRedirectNotice (thông báo chuyển tới cổng thanh toán)
└── ToastProvider (dùng chung)
```

- **State:**
  - `checkoutForm`: `{ recipientName, contactPhone, shippingAddress, deliveryNote }`, điền sẵn từ `currentUser` (hồ sơ U4); trùng tên trường với body `POST /orders`.
  - `promo`: `{ code, applied: PromotionValidation | null, error: string | null, checking: boolean }`.
  - `paymentMethod`: `'VNPAY' | 'MOMO' | null`.
  - `cartSummary`: items, subtotal, discount, shippingFee, total.
  - `submitting`: boolean; `errors`: validation errors theo field; `pageError`: string | null.
- **API gọi:**
  - `GET /cart` — khi mở checkout; xác nhận cart vẫn còn item và hiển thị giá hiện tại.
  - `POST /promotions/validate` `{ code }` (Lê Hoàng Việt, C3) — khi bấm "Áp dụng"; 200 thì hiện `DiscountRow` = `discountAmount`; 400 `PROMO_*` thì hiện lỗi dưới ô mã. Đổi giỏ hoặc sửa mã thì bỏ kết quả cũ, phải áp dụng lại.
  - `POST /orders` — gửi kèm `promotionCode` (nếu đã áp dụng) và `deliveryNote`; khi submit thông tin giao hàng và phương thức thanh toán; backend validate cart/stock, tạo pending order, reserve stock và tạo payment attempt. Response chứa order và payment redirect URL.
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
  - `POST /orders` trả 400 `PROMO_*` (mã vừa hết hạn hoặc bị tắt): hiện lỗi ở ô mã, bỏ mã rồi cho đặt lại; không tạo đơn.
  - Timeout (quá 15 phút từ lúc tạo đơn, `expiresAt`): hiển thị order đã hết hạn; không tự khôi phục order khi có callback thành công muộn.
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

## 11. ProductReviewPage — `/orders/:id/review` (U9)

**Người phụ trách:** Lê Hoàng Việt (đã kiểm tra lại 17/12/2026) · **Đặc tả:** mục 4.4.2.11 · **Guard:** `RequireRole roles={['CUSTOMER']}`

```text
ProductReviewPage
└── StorefrontLayout                   (dùng chung)
    ├── PageTitle "Đánh giá sản phẩm — Đơn #<orderId>"
    ├── ReviewableItemList             (riêng; một dòng cho mỗi sản phẩm của đơn)
    │   └── ReviewableItemRow
    │       ├── ProductThumb + tên + biến thể (M / Đen)
    │       ├── canReview = true  → Button "Viết đánh giá" (mở ReviewForm ngay dưới dòng)
    │       ├── ALREADY_REVIEWED  → StarRating (chỉ đọc) + nhãn "Đã đánh giá"
    │       └── ORDER_NOT_DELIVERED → nhãn "Chỉ đánh giá được khi đơn đã giao"
    └── ReviewForm                     (riêng — V_ProductReviewForm; một form mở tại một thời điểm)
        ├── StarRatingInput            (riêng · ratingStars, bắt buộc 1–5, dùng được bằng bàn phím ← →)
        ├── Textarea commentTextarea   (dùng chung, không bắt buộc, tối đa 1.000 ký tự, đếm ký tự)
        ├── Button "Huỷ"
        └── Button "Gửi đánh giá"      (submitReviewBtn)
```

- **State:** `eligibility` ReviewEligibility[], `activeProductId` number | null, `rating` 0–5 (0 = chưa chọn), `comment` string, `submitting` boolean, `fieldErrors` object.
- **API gọi:**
  - `GET /reviews/eligibility?orderId=:id` khi mount.
  - `POST /reviews` khi bấm Gửi. Thành công 201: toast "Cảm ơn bạn đã đánh giá", dòng đó chuyển sang "Đã đánh giá".
- **Điều hướng:**
  - Vào từ OrderTrackingPage (Nguyễn Thế Châu): nút "Đánh giá" chỉ hiện với đơn `DELIVERED`.
  - Bấm tên sản phẩm → `/products/:id`.
- **Trạng thái đặc biệt:**
  - Đang tải eligibility: ReviewableItemList hiện skeleton. Lỗi tải (mạng, 5xx): ErrorMessage kèm nút "Thử lại", không hiện form.
  - Không đủ quyền: Guest → `/login`; Staff, Admin → ForbiddenPage (Q2).
  - Đơn không tồn tại hoặc của người khác (404) → NotFoundPage.
  - Chưa chọn sao → lỗi "Vui lòng chọn số sao" dưới StarRatingInput, không gọi API.
  - 409 `REVIEW_NOT_ELIGIBLE` → `showEligibilityError()`: toast lỗi, tải lại eligibility. 409 `REVIEW_ALREADY_EXISTS` → chuyển dòng sang "Đã đánh giá".
- **UI guideline:** sao màu `#F59E0B`, có `aria-label="4 trên 5 sao"`; comment hiển thị bằng text thuần (React tự escape), không dùng `dangerouslySetInnerHTML`.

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
  - Không có điều hướng ra storefront; các link tới customer profile (nếu có) phụ thuộc module Auth (Trần Quốc Tuấn).
- **Trạng thái đặc biệt:**
  - Không có quyền Staff/Admin: route guard chuyển về trang phù hợp hoặc hiển thị 403.
  - Loading: skeleton; empty filter result: shared `EmptyState` có nút clear filters.
  - Invalid transition: API trả 409; giữ dialog mở và hiển thị lỗi, không optimistic-update trạng thái.
  - Khi chọn `SHIPPING`, yêu cầu carrier/tracking theo quy tắc backend; không tạo shipment trùng.
  - Không cho Admin/Staff chuyển `CONFIRMED → CANCELLED` khi chưa có refund và stock-restoration workflow.
  - DELIVERED: hiển thị trạng thái chỉ đọc sau khi hoàn tất; shipment lưu `deliveredAt`.
  - Responsive: desktop dùng shared Table; mobile chuyển mỗi row thành order card với action menu; bảng không tràn ngang ở 375px.
- **UI guideline:** Operations background `#F9FAFB`; panels/cards trắng, border `#E5E7EB`, `rounded-lg`; shared `Table`, `Pagination`, `Input`, `Select`, `Button`, `Modal/ConfirmDialog`, `Badge/StatusTag`, `EmptyState`, `LoadingSpinner`; Lucide (`Search`, `Eye`, `Truck`, `ClipboardList`, `Filter`, `RefreshCw`); H1 28px/36px, H2 20px/28px, body 14px/20px, caption 12px/16px. Dùng i18n `t('orders.*')`, `formatVND()` và date formatter. Có label cho tất cả controls, keyboard navigation, Escape đóng dialog, focus rõ ràng.

## 15. PromotionManagementPage — `/manage/promotions` (A4)

**Người phụ trách:** Lê Hoàng Việt (đã kiểm tra lại 17/12/2026) · **Đặc tả:** mục 4.4.2.15 · **Guard:** `RequireRole roles={['ADMIN']}`

```text
PromotionManagementPage
└── OperationsLayout                   (dùng chung)
    ├── PageToolbar
    │   ├── SearchBar                  (dùng chung; tìm theo mã hoặc tên)
    │   ├── Select "Trạng thái"        (Tất cả | Đang chạy | Sắp diễn ra | Hết hạn | Đã tắt)
    │   └── Button "+ Tạo khuyến mãi"
    ├── PromotionTable                 (Table + Pagination dùng chung — promotionList)
    │   └── PromotionRow
    │       ├── code · name · "10%" hoặc "50.000 ₫" · đơn tối thiểu · startDate–endDate
    │       ├── usedCount              ("Đã dùng: 42"; không có giới hạn lượt, C3)
    │       ├── StatusTag state        (RUNNING xanh, SCHEDULED xanh dương, EXPIRED xám, INACTIVE đỏ)
    │       ├── Switch isActive        (bật / tắt ngay trên dòng)
    │       └── Button "Sửa"
    └── PromotionFormModal             (Modal dùng chung — V_PromotionManagementForm)
        ├── Input name                 (bắt buộc, ≤ 150)
        ├── Input promoCodeInput       (bắt buộc, tự chuyển in hoa, ^[A-Z0-9]{4,20}$)
        ├── DiscountField              (riêng: SegmentedControl PERCENTAGE | FIXED_AMOUNT + Input số)
        ├── CurrencyInput minOrderValue (không bắt buộc, ≥ 0)
        ├── ProductMultiSelect         (riêng · applicableProductsSelect; rỗng = mọi sản phẩm)
        ├── DateTimeRangePicker        (validityDatePicker; endDate > startDate)
        ├── Switch isActive
        └── Button "Huỷ" / "Lưu"       (savePromoBtn)
```

- **State:** `promotions` Promotion[], `filters` `{ q, state, page }`, `editingPromotion` Promotion | null, `isModalOpen` boolean, `formErrors` object, `submitting` boolean, `togglingId` number | null.
- **API gọi:**
  - `GET /admin/promotions` khi mount và khi đổi bộ lọc.
  - `GET /admin/promotions/:id` khi bấm Sửa.
  - `POST /admin/promotions` (tạo) hoặc `PUT /admin/promotions/:id` (sửa) khi Lưu.
  - `PATCH /admin/promotions/:id/status` khi gạt Switch.
  - `GET /products?includeInactive=false&limit=…` (Trần Ngọc Tuấn) cho ProductMultiSelect, tìm theo tên.
- **Điều hướng:** Không rời trang; Staff vào → ForbiddenPage (Q1: A4 chỉ Admin), OpsSidebar của Staff không có mục này.
- **Trạng thái đặc biệt:**
  - Validate ở form trước khi gửi: PERCENTAGE 1–100, FIXED_AMOUNT > 0, endDate > startDate → `displayErrors()`.
  - Đang tải danh sách: TableSkeleton. Danh sách rỗng: EmptyState "Chưa có khuyến mãi nào" kèm nút "+ Tạo khuyến mãi". Lỗi tải: ErrorMessage kèm nút "Thử lại".
  - Lưu thành công (201 hoặc 200): đóng modal, toast "Đã lưu khuyến mãi" (`showSaveSuccess()`), tải lại danh sách.
  - 409 `PROMO_CODE_TAKEN` → lỗi dưới ô mã.
  - Gạt Switch lỗi → trả Switch về trạng thái cũ, toast lỗi.
  - Sửa mã đang chạy: cảnh báo "Thay đổi chỉ áp dụng cho đơn đặt sau thời điểm lưu".
- **UI guideline:** giờ hiển thị theo Asia/Ho_Chi_Minh, gửi lên server dạng ISO; tiền qua `formatVND()`; chữ qua `t('promotion.*')`.

## 16. SalesReportPage — `/manage/reports` (A5)

**Người phụ trách:** Lê Hoàng Việt (đã kiểm tra lại 17/12/2026) · **Đặc tả:** mục 4.4.2.16 · **Guard:** `RequireRole roles={['ADMIN']}` · Trang đích sau khi Admin đăng nhập.

```text
SalesReportPage
└── OperationsLayout                   (dùng chung)
    ├── ReportFilterBar                (riêng — displayReportOptions)
    │   ├── Select reportTypeSelect    (REVENUE_SUMMARY | TOP_PRODUCTS | CATEGORY_BREAKDOWN)
    │   ├── DateRangePicker            (startDate ≤ endDate, tối đa 366 ngày; mặc định 7 ngày gần nhất)
    │   ├── Select groupBy             (Ngày | Tháng; chỉ hiện với REVENUE_SUMMARY)
    │   └── Button "Tạo báo cáo"       (generateReportBtn)
    └── ReportResult                   (riêng — renderSalesReport)
        ├── REVENUE_SUMMARY
        │   ├── MetricCard             (Doanh thu thuần hàng hóa · Phí giao hàng · Tổng giá trị đơn · Số đơn · Giá trị đơn TB · Tổng giảm giá)
        │   └── RevenueChart           (Recharts: cột = doanh thu thuần hàng hóa, đường = số đơn, theo series)
        ├── TOP_PRODUCTS
        │   └── Table                  (hạng · sản phẩm · số lượng bán · doanh thu thuần hàng hóa)
        ├── CATEGORY_BREAKDOWN
        │   ├── Table                  (danh mục · số lượng · doanh thu thuần hàng hóa · tỉ trọng %)
        │   └── BarChart ngang         (tỉ trọng theo danh mục)
        ├── ReportSkeleton             (khi đang tải)
        └── EmptyState                 ("Không có đơn đã thanh toán trong khoảng này")
```

- **State:** `filters` `{ type, startDate, endDate, groupBy }`, `report` SalesReport | null, `loading` boolean, `error` string | null.
- **API gọi:** `GET /admin/reports/sales?type=&startDate=&endDate=&groupBy=` khi mount (mặc định REVENUE_SUMMARY, 7 ngày) và khi bấm "Tạo báo cáo" (`adjustFilters()`). Bộ lọc lưu trên query string để tải lại trang không mất.
- **Điều hướng:** Bấm tên sản phẩm ở TOP_PRODUCTS → `/manage/products?q=<tên>`. Staff vào → ForbiddenPage (Q1).
- **Trạng thái đặc biệt:**
  - startDate > endDate hoặc quá 366 ngày → lỗi ngay dưới DateRangePicker, không gọi API. Nếu server vẫn trả 400 `VALIDATION_ERROR` thì hiện lỗi ở chỗ đó.
  - Lỗi API (mạng, 5xx): ErrorMessage kèm nút "Thử lại", giữ nguyên bộ lọc.
  - Chỉ tính đơn đã thanh toán (CONFIRMED, SHIPPING, DELIVERED); ghi chú này hiện dưới tiêu đề.
- **UI guideline:** ngày lọc tính theo múi giờ Asia/Ho_Chi_Minh (hợp đồng C4); TOP_PRODUCTS lấy 10 dòng đầu (`limit` mặc định); biểu đồ có tiêu đề trục và tooltip số tiền `formatVND()`; MetricCard lưới 2 cột (mobile), 4 cột từ `lg`; màu dùng token của OperationsLayout.

## Thành phần dùng trong nhiều màn hình (Lê Hoàng Việt, Trần Quốc Tuấn)

Ba thành phần dưới đây nằm trong HomePage (mục 1) và ProductPage (mục 7) nhưng do Việt hoặc Quốc Tuấn làm. Bản nháp do leader soạn, người phụ trách kiểm tra lại.

### ProductReviewList (Lê Hoàng Việt, U9) — trong ProductPage

```text
ProductReviewList
├── ReviewSummary                      (averageRating to + StarRating + "(32 đánh giá)" + 5 thanh tỉ lệ theo sao)
├── ReviewItem × 10 / trang            (authorName · StarRating · ngày · comment)
├── Pagination / Button "Xem thêm"     (dùng chung)
└── EmptyState                         ("Chưa có đánh giá nào")
```

- **API gọi:** `GET /products/:id/reviews?page=&limit=10` khi ProductPage mount. Lỗi API chỉ ẩn danh sách, không làm hỏng ProductPage.
- Không có nút "Viết đánh giá" ở đây: khách viết từ đơn đã giao (màn hình 11).

### VisualTryOnPanel (Trần Quốc Tuấn, U10) — trong ProductPage

Cách sinh ảnh preview sẽ chốt khi bắt đầu làm U10 (module làm cuối, CP4). Cây component và API dưới đây giữ nguyên dù chọn cách nào.

```text
VisualTryOnPanel                       (V_VisualTryOnView; mở bằng "Thử đồ ảo" hoặc ?tryOn=1)
├── PrivacyNotice                      ("Ảnh chỉ dùng để tạo ảnh thử, không được lưu")
├── ImageDropzone                      (tryOnImageInput: .jpg/.png ≤ 5 MB, kéo thả hoặc chọn file)
├── UserImagePreview                   (ảnh vừa chọn, chỉ ở trình duyệt qua URL.createObjectURL)
├── ProductPreview                     (ảnh màu đang chọn của ProductInfoPanel)
├── Button "Tạo ảnh thử"               (generateTryOnBtn)
├── StatusLabel                        (Đang tạo… / lỗi)
└── GeneratedResultPanel               (ảnh preview + Button "Thử ảnh khác" + Button "Thêm vào giỏ")
```

- **State:** `file` File | null, `localUrl` string | null, `status` `'idle' | 'processing' | 'done' | 'error'`, `previewImage` string | null, `error` string | null.
- **API gọi:** `POST /try-on` (multipart: `productId`, `variantId`, `image`), hủy yêu cầu sau 10 giây (AbortController).
- **Trạng thái đặc biệt:**
  - Sai loại file hoặc > 5 MB → `showUploadError()` ngay ở trình duyệt, không gọi API.
  - 400 `INVALID_IMAGE`, 502, 504 hoặc quá 10 giây → thông báo lỗi và nút "Thử lại".
  - Đóng panel, đổi sản phẩm hoặc rời trang → `URL.revokeObjectURL`, xoá `file` và `previewImage` khỏi state.

### RecommendationSection (Trần Quốc Tuấn, U11) — trong HomePage và ProductPage

Cây component ở mục 1 (HomePage). Bổ sung:

- **API gọi:**
  - HomePage: `GET /recommendations?limit=8`.
  - ProductPage: `GET /recommendations?limit=4&excludeProductId=:id`, tiêu đề "Có thể bạn cũng thích".
  - Trên ProductPage, component gọi `POST /activities` `{ productId, activityType: 'VIEW' }` một lần khi mở sản phẩm rồi tải gợi ý. Nếu ghi lượt xem trả lỗi, component vẫn tải gợi ý trong thời gian còn lại.
- **Tiêu đề HomePage:** `source = PERSONALIZED` → "Gợi ý cho bạn"; `BEST_SELLERS` → "Sản phẩm bán chạy".
- **Trạng thái đặc biệt:** quá 2 giây hoặc lỗi → ẩn section (giống mục 1).

**Tích hợp ProductPage:** sau khi tải thành công chi tiết sản phẩm, render component dùng chung một lần, dưới thông tin và đánh giá sản phẩm.

```jsx
import RecommendationSection from '../components/RecommendationSection.jsx';

// Bên trong nhánh render sản phẩm đã tải thành công:
<RecommendationSection productId={product.productId} />
```

Truyền `product.productId` dạng số từ API. Component tự ghi `VIEW` rồi tải tối đa 4 gợi ý, loại sản phẩm đang xem. HomePage dùng cùng component với prop `productId` bỏ trống và tải tối đa 8 gợi ý.
