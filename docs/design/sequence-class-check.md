# Đối chiếu sequence diagram ↔ class

> Hạn: CP1 (16/12/2026). Mỗi người làm use case của mình.
>
> Mục tiêu: mọi message trong sequence diagram (mục 3.4) phải có method tương ứng trong lớp ở mục 4.2. Cột "Method trong 4.2.3" đã được điền sẵn từ báo cáo. Việc của bạn là mở sequence diagram của use case, ghi từng message vào bảng và đánh dấu khớp hay thiếu.

**Cách điền:**
1. Mở sequence diagram của use case trong [báo cáo](../report/SYSAD_Report_Part1-4.md), mục 3.4.
2. Với mỗi message gửi tới Controller hoặc Model, ghi lại tên message và method tương ứng.
3. Cột "Khớp": ✅ nếu khớp, ❌ nếu thiếu hoặc sai tên. Gặp ❌ thì sửa lớp hoặc sơ đồ, rồi ghi vào [design-changelog.md](design-changelog.md).
4. Method có trong lớp nhưng không xuất hiện trong sơ đồ nào: ghi ở dòng cuối bảng, cột "Message" để `—`.

## U1: Register

**Người phụ trách:** Trần Quốc Tuấn · **Controller:** C_RegistrationController

Method trong 4.2.3: `validateInput()`, `checkEmailAvailability()`, `register()`

Lifeline trong sơ đồ ứng với lớp: `UserDatabase` = `M_User`, `UserSession` = `M_UserSession` (bảng ở mục 4.2.1). Message trả về (nét đứt) không ghi.

| # | Message trong sequence (3.4) | Từ → Đến | Method trong 4.2 (lớp.method) | Khớp |
|:--:|---|---|---|:--:|
| 1 | `register(data)` | RegisterPage → RegistrationController | `C_RegistrationController.register()` | ✅ |
| 2 | `validateInput(data)` | RegistrationController → chính nó | `C_RegistrationController.validateInput()` | ✅ |
| 3 | `findByEmail(email)` | RegistrationController → UserDatabase | `M_User.findByEmail()`, gọi qua `C_RegistrationController.checkEmailAvailability()` | ✅ |
| 4 | `createAccount(data)` | RegistrationController → UserDatabase | `M_User.createAccount()`; mật khẩu được hash bcrypt trong `register()` trước khi gọi | ✅ |
| 5 | (không có trong sơ đồ) kiểm tra trùng username | RegistrationController → UserDatabase | **Bổ sung** `C_RegistrationController.checkUsernameAvailability()` → `M_User.findUser(username)` | ✅ bổ sung |
| 6 | — | — | `C_RegistrationController.checkEmailAvailability()`: không vẽ riêng, là bước trung gian của message 3 | ✅ |

**Ghi chú:** báo cáo yêu cầu username là duy nhất (mục 4.3.2, 4.4.2.2) nhưng sơ đồ chỉ kiểm tra email, nên bổ sung message 5. Hai request đăng ký trùng gửi cùng lúc vẫn được chặn bởi `UNIQUE` trong DB (trả 409).

## U2: Log in

**Người phụ trách:** Trần Quốc Tuấn · **Controller:** C_AuthenticationController

Method trong 4.2.3: `authenticate()`, `verifyPassword()`, `handleFailedLogin()`, `redirectToRoleDashboard()`

Lifeline trong sơ đồ ứng với lớp: `UserDatabase` = `M_User`, `UserSession` = `M_UserSession` (bảng ở mục 4.2.1). Message trả về (nét đứt) không ghi.

| # | Message trong sequence (3.4) | Từ → Đến | Method trong 4.2 (lớp.method) | Khớp |
|:--:|---|---|---|:--:|
| 1 | `authenticate(credentials)` | LoginPage → AuthenticationController | `C_AuthenticationController.authenticate()` | ✅ |
| 2 | `findUser(email)` | AuthenticationController → UserDatabase | `M_User.findUser()`. **Sửa đầu vào** thành "email, username hoặc user_id", vì U2 cho đăng nhập bằng username hoặc email | ✅ đã sửa |
| 3 | `verifyPassword()` | AuthenticationController → chính nó | `C_AuthenticationController.verifyPassword()` (bcrypt compare) | ✅ |
| 4 | `createSession(userId)` | AuthenticationController → UserSession | `M_UserSession.createSession()`: trả token cho cookie, lưu SHA-256 của token (C1) | ✅ |
| 5 | `authenticationFailed()` (trả về) | AuthenticationController → LoginPage | `C_AuthenticationController.handleFailedLogin()`: sai thông tin → 401 `INVALID_CREDENTIALS`, tài khoản khoá → 403 `ACCOUNT_INACTIVE` | ✅ |
| 6 | — | — | `C_AuthenticationController.redirectToRoleDashboard()`: gọi trong `authenticate()` để trả `redirectTo` kèm `authenticationSuccessful(role)` | ✅ |
| 7 | (không có trong sơ đồ) huỷ session cũ khi đăng nhập lại | AuthenticationController → UserSession | `M_UserSession.invalidateSession(session_id)` (C1) | ✅ bổ sung |

## U3: Log out

**Người phụ trách:** Trần Quốc Tuấn · **Controller:** C_SessionController

Method trong 4.2.3: `logout()`, `validateSession()`, `invalidateSession()`, `clearAuthenticationData()`

Lifeline trong sơ đồ ứng với lớp: `UserDatabase` = `M_User`, `UserSession` = `M_UserSession` (bảng ở mục 4.2.1). Message trả về (nét đứt) không ghi.

| # | Message trong sequence (3.4) | Từ → Đến | Method trong 4.2 (lớp.method) | Khớp |
|:--:|---|---|---|:--:|
| 1 | `logout(sessionId)` | AccountPage → SessionController | `C_SessionController.logout()` | ✅ |
| 2 | `invalidateSession(userId)` | SessionController → UserSession | `M_UserSession.invalidateSession()`. **Sửa đầu vào** từ `user_id` thành `session_id`, khớp `C_SessionController.invalidateSession(session_id)` và cho phép đăng nhập nhiều thiết bị (C1) | ✅ đã sửa |
| 3 | `clearAuthenticationData()` | SessionController → chính nó | `C_SessionController.clearAuthenticationData()`: trả `Set-Cookie: sid=; Max-Age=0` | ✅ |
| 4 | — | — | `C_SessionController.invalidateSession()`: bước trung gian của message 2; cũng dùng khi đăng nhập lại (U2 dòng 7) | ✅ |
| 5 | — | — | `C_SessionController.validateSession()` → `M_UserSession.validateSession()`: chạy ở middleware `loadSession` cho mọi request, không thuộc riêng U3 | ✅ |
| 6 | (không có trong sơ đồ) gia hạn session khi còn hoạt động | middleware → UserSession | **Bổ sung** `M_UserSession.refreshExpiry(session_id)`: đẩy `expiry_time` thêm 30 phút; `validateSession()` đổi session quá hạn sang `EXPIRED` | ✅ bổ sung |
| 7 | (không có trong sơ đồ) huỷ mọi session của tài khoản | → UserSession | **Bổ sung** `M_UserSession.invalidateUserSessions(user_id)`: dùng khi tài khoản bị khoá (`M_User.updateStatus()`) | ✅ bổ sung |

**Ghi chú:** bước 5 của use case U3 "Update user status" được hiểu là cập nhật trạng thái **session** thành `INVALIDATED`. `user.status` (ACTIVE/INACTIVE) là trạng thái khoá tài khoản, không đổi khi đăng xuất.

## U4: Update profile

**Người phụ trách:** Trần Quốc Tuấn · **Controller:** C_ProfileController

Method trong 4.2.3: `getProfile()`, `validateProfile()`, `updateProfile()`

Lifeline trong sơ đồ ứng với lớp: `UserDatabase` = `M_User`, `UserSession` = `M_UserSession` (bảng ở mục 4.2.1). Message trả về (nét đứt) không ghi.

| # | Message trong sequence (3.4) | Từ → Đến | Method trong 4.2 (lớp.method) | Khớp |
|:--:|---|---|---|:--:|
| 1 | `getProfile(userId)` | ProfilePage → ProfileController | `C_ProfileController.getProfile()`; `userId` lấy từ `req.currentUser`, không lấy từ request | ✅ |
| 2 | `findUser(userId)` | ProfileController → UserDatabase | `M_User.findUser()` | ✅ |
| 3 | `updateProfile(data)` | ProfilePage → ProfileController | `C_ProfileController.updateProfile(user_id, user_profile)`; `user_id` lấy từ session | ✅ |
| 4 | `validateProfile(data)` | ProfileController → chính nó | `C_ProfileController.validateProfile()` | ✅ |
| 5 | `updateUser(data)` | ProfileController → UserDatabase | `M_User.updateUser(user_id, data)`: chỉ ghi `full_name`, `phone_number`, `shipping_address`, `avatar` | ✅ |
| 6 | (không có trong sơ đồ) đổi ảnh đại diện | ProfilePage → ProfileController | **Bổ sung** `C_ProfileController.uploadAvatar(user_id, file)`: kiểm tra loại file, ≤ 2 MB, lưu file rồi gọi `M_User.updateUser()` | ✅ bổ sung |
| 7 | — | — | `M_User.updatePassword()`: không có use case nào dùng (báo cáo không có đổi/quên mật khẩu). Giữ trong lớp, không làm API ở bản này | ✅ |
| 8 | — | — | `M_User.updateStatus()`: không thuộc U1–U4; dùng để khoá tài khoản (seed, test TC-U2-04), kèm `invalidateUserSessions()` | ✅ |

**Ghi chú:** use case U4 và V_ProfileForm có avatar nhưng sơ đồ chỉ có một lần gửi form, nên bổ sung message 6 ứng với `POST /users/me/avatar`.

## U5: Browse and search product

**Người phụ trách:** Trần Ngọc Tuấn · **Controller:** C_ProductController

Method trong 4.2.3: `getProducts()`, `searchProducts()`, `getProductDetails()`

| # | Message trong sequence (3.4) | Từ → Đến | Method trong 4.2 (lớp.method) | Khớp |
|:--:|---|---|---|:--:|
| 1 | `getProducts()` | V_ProductCatalogView → C_ProductController | `C_ProductController.getProducts()` | ✅ |
| 2 | `retrieveProducts()` | C_ProductController → M_Product | `M_Product.retrieveProducts()` | ✅ |
| 3 | `searchProducts(keywords, filters)` | V_ProductCatalogView → C_ProductController | `C_ProductController.searchProducts()` | ✅ |
| 4 | `findMatchingProducts(keywords, filters)` | C_ProductController → M_Product | `M_Product.findMatchingProducts()` | ✅ |
| 5 | `getProductDetails(product_id)` | V_ProductDetailView → C_ProductController | `C_ProductController.getProductDetails()` | ✅ |
| 6 | `retrieveProductDetails(product_id)` | C_ProductController → M_Product | `M_Product.retrieveProductDetails()` | ✅ |

## U6: Manage shopping cart

**Người phụ trách:** Nguyễn Thế Châu · **Controller:** C_CartController

Method trong 4.2.3: `addToCart()`, `checkProductAvailability()`, `updateCart()`, `calculateCartTotal()`

| # | Message trong sequence (3.4) | Từ → Đến | Method trong 4.2 (lớp.method) | Khớp |
|:--:|---|---|---|:--:|
| 1 | | | | |

## U7: Place order and make payment

**Người phụ trách:** Nguyễn Thế Châu · **Controller:** C_OrderController

Method trong 4.2.3: `validateCart()`, `placeOrder()`, `processPayment()`

| # | Message trong sequence (3.4) | Từ → Đến | Method trong 4.2 (lớp.method) | Khớp |
|:--:|---|---|---|:--:|
| 1 | | | | |

## U8: Track order

**Người phụ trách:** Nguyễn Thế Châu · **Controller:** C_OrderController

Method trong 4.2.3: `getCustomerOrders()`, `trackOrder()`

| # | Message trong sequence (3.4) | Từ → Đến | Method trong 4.2 (lớp.method) | Khớp |
|:--:|---|---|---|:--:|
| 1 | | | | |

## U9: Submit product review

**Người phụ trách:** Lê Hoàng Việt · **Controller:** C_ReviewController

Method trong 4.2.3: `checkReviewEligibility()`, `validateReview()`, `submitReview()`

| # | Message trong sequence (3.4) | Từ → Đến | Method trong 4.2 (lớp.method) | Khớp |
|:--:|---|---|---|:--:|
| 1 | | | | |

## U10: Visual Try-On

**Người phụ trách:** Phan Hoàng Quân · **Controller:** C_TryOnController

Method trong 4.2.3: `validateImage()`, `startTryOn()`, `generateTryOnPreview()`

| # | Message trong sequence (3.4) | Từ → Đến | Method trong 4.2 (lớp.method) | Khớp |
|:--:|---|---|---|:--:|
| 1 | | | | |

## U11: Receive personalized product recommendation

**Người phụ trách:** Phan Hoàng Quân · **Controller:** C_RecommendationController

Method trong 4.2.3: `getCustomerActivity()`, `rankRecommendedProducts()`, `requestRecommendations()`, `getProductDetails()`

| # | Message trong sequence (3.4) | Từ → Đến | Method trong 4.2 (lớp.method) | Khớp |
|:--:|---|---|---|:--:|
| 1 | | | | |

## A1: Manage products

**Người phụ trách:** Trần Ngọc Tuấn · **Controller:** C_ProductController

Method trong 4.2.3: `getProductList()`, `getProduct()`, `validate()`, `saveProduct()`, `deactivateProduct()`

| # | Message trong sequence (3.4) | Từ → Đến | Method trong 4.2 (lớp.method) | Khớp |
|:--:|---|---|---|:--:|
| 1 | `getProductList()` | V_ProductManagementForm → C_ProductController | `C_ProductController.getProductList()` | ✅ |
| 2 | `findAllProducts()` | C_ProductController → M_Product | `M_Product.findAllProducts()` | ✅ |
| 3 | `getProduct(product_id)` | V_ProductManagementForm → C_ProductController | `C_ProductController.getProduct()` | ✅ |
| 4 | `saveProduct(product_data)` | V_ProductManagementForm → C_ProductController | `C_ProductController.saveProduct()` | ✅ |
| 5 | `validate(product_data)` | C_ProductController → C_ProductController | `C_ProductController.validate()` | ✅ |
| 6 | `saveProduct(product_data)` | C_ProductController → M_Product | `M_Product.saveProduct()` | ✅ |
| 7 | `deactivateProduct(product_id)` | V_ProductManagementForm → C_ProductController | `C_ProductController.deactivateProduct()` | ✅ |
| 8 | — (bổ sung ở CP1 cho upload ảnh) | V_ProductManagementForm → C_ProductController | `C_ProductController.uploadProductImage()` | ❌ (đã ghi changelog) |

## A2: Manage inventory

**Người phụ trách:** Trần Ngọc Tuấn · **Controller:** C_InventoryController

Method trong 4.2.3: `getStock()`, `validate()`, `updateStock()`, `updateAvailability()`

| # | Message trong sequence (3.4) | Từ → Đến | Method trong 4.2 (lớp.method) | Khớp |
|:--:|---|---|---|:--:|
| 1 | `getStock(variant_id)` | V_InventoryManagementView → C_InventoryController | `C_InventoryController.getStock()` | ✅ |
| 2 | `findStock(variant_id)` | C_InventoryController → M_Inventory | `M_Inventory.findStock()` | ✅ |
| 3 | `updateStock(variant_id, qty)` | V_InventoryManagementView → C_InventoryController | `C_InventoryController.updateStock()` | ✅ |
| 4 | `validate(qty)` | C_InventoryController → C_InventoryController | `C_InventoryController.validate()` | ✅ |
| 5 | `saveStock(variant_id, qty)` | C_InventoryController → M_Inventory | `M_Inventory.saveStock()` | ✅ |
| 6 | `updateAvailability(variant_id)` | C_InventoryController → M_Product | `M_Product.updateAvailability()` | ✅ |
| 7 | — (bổ sung ở CP1 giao tiếp với Order) | C_OrderController → M_Inventory | `M_Inventory.releaseStock()`, `M_Inventory.commitStock()` | ❌ (đã ghi changelog) |

## A3: Process orders

**Người phụ trách:** Nguyễn Thế Châu · **Controller:** C_OrderController

Method trong 4.2.3: `getOrderList()`, `getOrder()`, `updateStatus()`, `validateTransition()`

| # | Message trong sequence (3.4) | Từ → Đến | Method trong 4.2 (lớp.method) | Khớp |
|:--:|---|---|---|:--:|
| 1 | | | | |

## A4: Manage promotions

**Người phụ trách:** Lê Hoàng Việt · **Controller:** C_PromotionController

Method trong 4.2.3: `getPromotionList()`, `getPromotion()`, `validate()`, `savePromotion()`, `setActiveStatus()`

| # | Message trong sequence (3.4) | Từ → Đến | Method trong 4.2 (lớp.method) | Khớp |
|:--:|---|---|---|:--:|
| 1 | | | | |

## A5: View sales reports

**Người phụ trách:** Lê Hoàng Việt · **Controller:** C_ReportController

Method trong 4.2.3: `getReport()`, `getOrders()`, `getPayments()`, `calculateMetrics()`

| # | Message trong sequence (3.4) | Từ → Đến | Method trong 4.2 (lớp.method) | Khớp |
|:--:|---|---|---|:--:|
| 1 | | | | |
