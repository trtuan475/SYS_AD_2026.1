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

To prevent overselling (NFR Section 3.5), `backend/src/services/inventory.service.js` exports three functions that **must run inside the caller's MySQL transaction (`conn`)** using row-level locking (`SELECT ... FOR UPDATE`):

```js
// 1. Called when creating a PENDING order (U7)
// Locks rows, verifies quantity >= qty, then: quantity -= qty, reserved_quantity += qty
// Throws AppError(409, 'OUT_OF_STOCK', ...) if any item is insufficient.
export async function reserveStock(conn, items /* [{ variantId, quantity }] */) {}

// 2. Called when payment fails, times out, or PENDING order is CANCELLED
// Restores stock: quantity += qty, reserved_quantity -= qty
export async function releaseStock(conn, items /* [{ variantId, quantity }] */) {}

// 3. Called when payment SUCCEEDS (order -> CONFIRMED)
// Finalizes deduction: reserved_quantity -= qty
export async function commitStock(conn, items /* [{ variantId, quantity }] */) {}