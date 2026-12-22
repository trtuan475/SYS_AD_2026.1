# Detailed Design — Catalog & Inventory Module (CP1)

> Owner: Tran Ngoc Tuan (Module 2: U5, A1, A2)
> Cross-reviewer: Nguyen The Chau (Cart/Order/Payment)

---

## 1. Class ↔ Sequence Diagram Alignment & Cross-Module Interface

### 1.1. Method Alignment Check (Section 3.4 ↔ Section 4.2)

| Class | Method in Part 4 | Alignment Status | Notes / Additions for CP1 |
|---|---|---|---|
| `M_Category` | `getCategories()`, `saveCategory()` | Aligned | Added `findById()` for product validation |
| `M_Product` | `retrieveProducts()`, `findMatchingProducts()`, `retrieveProductDetails()`, `getAvailableProducts()`, `findAllProducts()`, `findProduct()`, `saveProduct()`, `deactivateProduct()`, `updateAvailability()` | Aligned | `findMatchingProducts()` supports pagination + `FULLTEXT` search |
| `M_ProductVariant` | `getVariants()`, `checkProductAvailability()`, `validateQuantity()` | Aligned | `saveVariants()` added inside product creation transaction |
| `M_Inventory` | `findStock()`, `saveStock()`, `reserveStock()` | **Updated** | Added `releaseStock()` and `commitStock()` (required by Order module) |
| `C_Product` | `getProducts()`, `searchProducts()`, `getProductDetails()`, `getProductList()`, `getProduct()`, `validate()`, `saveProduct()`, `deactivateProduct()` | **Updated** | Added `uploadProductImage()` for image upload API |
| `C_Inventory` | `getStock()`, `validate()`, `updateStock()`, `updateAvailability()` | Aligned | Added `listInventory()` for `InventoryManagementPage` table |

### 1.2. Inventory Transaction Contract (For Nguyen The Chau — Order Module)

**Đã chốt (C2, 16/12/2026) — Cách B:** `quantity` là **tổng số hàng thực có trong kho**; số còn bán được = `quantity - reserved_quantity`. DB chặn sai lệch bằng `CHECK (reserved_quantity <= quantity)`.

To prevent overselling (NFR Section 3.5), `backend/app/services/inventory_service.py` exports three functions that **must run inside the caller's MySQL transaction (`conn`)**. Items are processed in ascending `variantId` order to avoid deadlocks when two orders touch the same variants.

| Hàm | Khi nào gọi | Thay đổi | `quantity` | `reserved_quantity` |
|---|---|---|:--:|:--:|
| `reserve_stock` (`reserveStock`) | Tạo đơn `PENDING` (U7) | Chỉ khi `quantity - reserved_quantity >= qty`; không đủ → 409 `OUT_OF_STOCK`, rollback cả đơn | giữ nguyên | `+= qty` |
| `release_stock` (`releaseStock`) | Đơn `PENDING` bị huỷ hoặc quá hạn 15 phút (thanh toán thất bại thì **chưa** release, khách còn được thử lại — xem order-state-machine.md) | Trả lại hàng đang giữ | giữ nguyên | `-= qty` |
| `commit_stock` (`commitStock`) | IPN thanh toán thành công (`PENDING → CONFIRMED`) | Hàng thực sự rời kho | `-= qty` | `-= qty` |

Ví dụ: tồn 10. Khách A giữ 3 → (10, 3), còn bán 7. Khách B giữ 2 → (10, 5), còn bán 5. A thanh toán → (7, 2), còn bán 5. Đơn B hết hạn → (7, 0), còn bán 7.

```python
# backend/app/services/inventory_service.py
# items: list[StockItem], StockItem = {"variant_id": int, "quantity": int}
# Sắp xếp items theo variant_id tăng dần trước khi chạy.


def reserve_stock(conn, items) -> None:
    """1. Tạo đơn PENDING (U7). Mỗi item:
    UPDATE inventory SET reserved_quantity = reserved_quantity + %s
    WHERE variant_id = %s AND quantity - reserved_quantity >= %s
    cursor.rowcount == 0 → raise AppError(409, "OUT_OF_STOCK", ..., {"variantId": ..., "available": ...})
    """


def release_stock(conn, items) -> None:
    """2. Đơn PENDING bị huỷ / hết hạn.
    UPDATE inventory SET reserved_quantity = reserved_quantity - %s WHERE variant_id = %s
    """


def commit_stock(conn, items) -> None:
    """3. Thanh toán thành công (order -> CONFIRMED).
    UPDATE inventory SET quantity = quantity - %s, reserved_quantity = reserved_quantity - %s
    WHERE variant_id = %s
    """
```

Hàm không tự `commit`: bên gọi bọc trong `with transaction(conn):` (`backend/app/db.py`).

**Hệ quả cho các màn hình và API khác:**

- **U5 (ProductPage, ProductCatalogPage):** còn hàng / hết hàng tính theo `availableQuantity = quantity - reserved_quantity`, không dùng `quantity`.
- **A2 (`PATCH /inventory/:id`):** nhân viên đặt `quantity` = số đếm được trên kệ. Nếu giá trị mới `< reserved_quantity` → 409 (TC-A2-03).
- **Module Order:** không `UPDATE inventory` trực tiếp, chỉ gọi 3 hàm trên.
