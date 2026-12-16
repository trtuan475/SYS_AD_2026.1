# Order state machine – Nguyễn Thế Châu

## 1. Order statuses

Only the following order statuses are valid:

- `PENDING`: order created; stock reserved; payment not yet confirmed. The reservation expires `ORDER_EXPIRE_MINUTES` (15) minutes after creation (`orders.expires_at`).
- `CONFIRMED`: payment was verified successfully by a provider IPN (or an explicitly approved offline-payment process).
- `SHIPPING`: staff handed the order to the carrier and tracking information is recorded.
- `DELIVERED`: delivery has been completed.
- `CANCELLED`: order was cancelled before completion.

Payment status is a separate state machine: `PENDING`, `SUCCESS`, `FAILED`. A failed payment attempt does not automatically cancel the order; the customer may retry until the order reservation expires.

## 2. Allowed transitions

| Current | Next | Who/what may perform it | Required conditions |
|---|---|---|---|
| PENDING | CONFIRMED | Verified payment IPN only | Signature, merchant reference, provider, amount and order must match; payment is not already processed. |
| PENDING | CANCELLED | Customer, Admin, expiry worker | Customer owns order; or authorized admin; or expiry reached. Release reserved stock in same DB transaction. |
| CONFIRMED | SHIPPING | STAFF / ADMIN | Carrier and tracking number are recorded; shipment row created/updated. |
| CONFIRMED | CANCELLED | — | Not supported in this release; requires refund and committed-stock restoration workflow. |
| SHIPPING | DELIVERED | STAFF / ADMIN | Shipment delivery is confirmed; set delivered timestamps. |
| DELIVERED | — | Nobody | Terminal state. |
| CANCELLED | — | Nobody | Terminal state. |

A Staff user cannot force `PENDING → CONFIRMED`; only a verified payment callback can confirm an online payment. Cancelling a paid `CONFIRMED` order is intentionally disabled until refund and stock-restoration are implemented. No transition from `SHIPPING` to `CANCELLED` is supported in this version.

## 3. Payment and stock rules

1. Order creation, order items, payment attempt, cart snapshot and inventory reservation must be coordinated using a single MySQL transaction where all modules share the same connection.
2. Reserve stock before exposing the payment URL. Use row locks or atomic conditional updates in Trần Ngọc Tuấn's inventory module (C2, docs/design/catalog-design.md).
3. On verified success IPN: mark payment `SUCCESS`, move order `PENDING → CONFIRMED`, commit reserved stock, remove only the purchased variants from the cart (`clearPurchasedItems`; items added during payment stay) and record `PURCHASE` activity (C4) in one transaction.
4. On verified failure IPN: mark that payment attempt `FAILED`; keep the order `PENDING` and reservation until retry or expiry (15 minutes after creation; a retry does not extend it).
5. On timeout: lock the order; if still `PENDING` and expired, set order `CANCELLED`, release stock and mark pending payment attempts `FAILED` with a timeout response. A success callback arriving after expiry is recorded as `SUCCESS` for reconciliation/refund, but it does not revive the order or re-commit stock. Payment table remains limited to three statuses.
6. A duplicate IPN is idempotent. It must not decrement stock or clear cart twice.
7. A late success callback for an already-cancelled/expired order must be recorded for reconciliation and must not silently revive the order or double-commit stock. Trigger a manual reconciliation/refund workflow.

## 4. Notifications

No email/SMS notification in this release (A3 `notifyCustomer` removed from scope, 17/12/2026). Customers see status changes on OrderTrackingPage.

## 5. Shipment rules

- Shipment is created when the order moves to `SHIPPING`.
- `shipment.order_id` is unique: one shipment record per order in this version.
- Tracking updates change shipment fields and may update `delivery_status`.
- Moving order to `DELIVERED` also sets shipment `delivery_status='DELIVERED'` and `delivered_at`.
- Customer can read tracking data only for their own order.

## 6. Concurrency

Use `SELECT ... FOR UPDATE` for the order/payment rows inside the callback transaction. Use unique constraints on merchant references and provider references. All state changes must be conditional on the expected current state.
