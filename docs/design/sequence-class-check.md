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

| # | Message trong sequence (3.4) | Từ → Đến | Method trong 4.2 (lớp.method) | Khớp |
|:--:|---|---|---|:--:|
| 1 | | | | |

## U2: Log in

**Người phụ trách:** Trần Quốc Tuấn · **Controller:** C_AuthenticationController

Method trong 4.2.3: `authenticate()`, `verifyPassword()`, `handleFailedLogin()`, `redirectToRoleDashboard()`

| # | Message trong sequence (3.4) | Từ → Đến | Method trong 4.2 (lớp.method) | Khớp |
|:--:|---|---|---|:--:|
| 1 | | | | |

## U3: Log out

**Người phụ trách:** Trần Quốc Tuấn · **Controller:** C_SessionController

Method trong 4.2.3: `logout()`, `validateSession()`, `invalidateSession()`, `clearAuthenticationData()`

| # | Message trong sequence (3.4) | Từ → Đến | Method trong 4.2 (lớp.method) | Khớp |
|:--:|---|---|---|:--:|
| 1 | | | | |

## U4: Update profile

**Người phụ trách:** Trần Quốc Tuấn · **Controller:** C_ProfileController

Method trong 4.2.3: `getProfile()`, `validateProfile()`, `updateProfile()`

| # | Message trong sequence (3.4) | Từ → Đến | Method trong 4.2 (lớp.method) | Khớp |
|:--:|---|---|---|:--:|
| 1 | | | | |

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
