import asyncio
import hashlib
import hmac
import os
import re
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from urllib.parse import parse_qs, urlencode, urlsplit
from uuid import uuid4
from zoneinfo import ZoneInfo

import pytest
from playwright.async_api import async_playwright
from playwright.sync_api import expect

PRODUCT_NAME = "Áo sơ mi trắng công sở"
PRODUCT_ID = 7
VARIANT_ID = 13
PROMOTION_CODE = "SALE15"
RECIPIENT = {
    "recipientName": "Khách kiểm thử",
    "shippingAddress": "12 Nguyễn Huệ, Quận 1",
    "contactPhone": "0901234567",
}
ROLE_HOME = {"customer1": "/", "staff1": "/manage/orders", "admin1": "/manage/reports"}


@pytest.fixture(autouse=True)
def require_local_test_site(base_url):
    host = urlsplit(base_url or "").hostname
    if host not in {"localhost", "127.0.0.1", "::1"}:
        pytest.fail("Dùng --base-url trỏ đến ứng dụng test trên loopback.", pytrace=False)


@pytest.fixture
def seed_password():
    password = os.environ.get("SEED_ACCOUNT_PASSWORD")
    if not password:
        pytest.fail("Thiếu SEED_ACCOUNT_PASSWORD của bộ seed test local.", pytrace=False)
    return password


def new_customer():
    username = f"e2e_{uuid4().hex[:16]}"
    return {"username": username, "email": f"{username}@example.test", "password": "LocalE2e9Password"}


def login(page, username, password, landing_path):
    page.goto("/login")
    page.get_by_label(re.compile(r"^Tên đăng nhập hoặc email\s*\*?$")).fill(username)
    page.get_by_label(re.compile(r"^Mật khẩu\s*\*?$")).fill(password)
    page.get_by_role("button", name="Đăng nhập", exact=True).click()
    if landing_path == "/":
        page.wait_for_url(lambda url: urlsplit(url).path == "/")
    else:
        expect(page).to_have_url(re.compile(rf"{re.escape(landing_path)}$"))


def response_json(response, status):
    assert response.status == status, f"{response.url}: HTTP {response.status}, cần HTTP {status}"
    return response.json()


def sign_in_test_buyer(request):
    customer = new_customer()
    response_json(request.post("/api/v1/auth/register", data=customer), 201)
    response_json(
        request.post("/api/v1/auth/login", data={"identifier": customer["username"], "password": customer["password"]}),
        200,
    )


def complete_mock_payment(request, base_url, checkout, *, success=True):
    # Stand in for VNPay using the key configured for this disposable test backend.
    secret = os.environ.get("E2E_VNPAY_TEST_SECRET")
    assert secret, "Thiếu E2E_VNPAY_TEST_SECRET cho backend test local."
    order = checkout["order"]
    payment = order["payments"][0]
    return_url = urlsplit(checkout["paymentUrl"])
    origin = urlsplit(base_url)
    assert (return_url.scheme, return_url.netloc, return_url.path) == (origin.scheme, origin.netloc, "/payment/result")
    ref = payment["merchantTransactionRef"]
    assert parse_qs(return_url.query).get("mockRef") == [ref]

    response_code = "00" if success else "24"
    payload = {
        "vnp_TxnRef": ref,
        "vnp_Amount": str(payment["amount"] * 100),
        "vnp_TransactionNo": str(order["orderId"]),
        "vnp_ResponseCode": response_code,
        "vnp_TransactionStatus": response_code,
    }
    query = urlencode(sorted(payload.items()))
    payload["vnp_SecureHash"] = hmac.new(secret.encode(), query.encode(), hashlib.sha512).hexdigest()
    reply = response_json(request.get("/api/v1/payments/vnpay/ipn", params=payload), 200)
    assert reply["RspCode"] == "00"
    status = response_json(request.get(f"/api/v1/payments/{ref}/status"), 200)
    assert status["paymentStatus"] == ("SUCCESS" if success else "FAILED")
    assert status["orderStatus"] == ("CONFIRMED" if success else "PENDING")


def deliver_in_staff_ui(staff, order_id):
    row = staff.get_by_test_id(f"manage-order-{order_id}")
    expect(row.get_by_test_id("order-status")).to_have_text("Đã xác nhận")
    row.get_by_test_id("order-update-status").click()
    dialog = staff.get_by_role("dialog")
    dialog.get_by_test_id("order-next-status").select_option("SHIPPING")
    dialog.get_by_test_id("shipment-carrier").fill("Giao hàng kiểm thử")
    dialog.get_by_test_id("shipment-tracking-number").fill(f"E2E-{order_id}")
    dialog.get_by_test_id("order-save-status").click()
    expect(row.get_by_test_id("order-status")).to_have_text("Đang giao")

    row.get_by_test_id("order-update-status").click()
    dialog.get_by_test_id("order-next-status").select_option("DELIVERED")
    dialog.get_by_test_id("order-save-status").click()
    expect(row.get_by_test_id("order-status")).to_have_text("Đã giao")


def test_e2e_01_customer_purchase_and_review(page, new_context, seed_password, base_url):
    customer = new_customer()
    page.goto("/register")
    page.get_by_label(re.compile(r"^Tên đăng nhập\s*\*?$")).fill(customer["username"])
    page.get_by_label(re.compile(r"^Email\s*\*?$")).fill(customer["email"])
    page.get_by_label(re.compile(r"^Mật khẩu\s*\*?$")).fill(customer["password"])
    page.get_by_label(re.compile(r"^Nhập lại mật khẩu\s*\*?$")).fill(customer["password"])
    page.get_by_role("button", name="Đăng ký", exact=True).click()
    expect(page).to_have_url(re.compile(r"/login$"))
    login(page, customer["email"], customer["password"], "/")

    page.goto("/products")
    search = page.get_by_test_id("catalog-search")
    with page.expect_response(
        lambda response: urlsplit(response.url).path == "/api/v1/products"
        and parse_qs(urlsplit(response.url).query).get("q") == [PRODUCT_NAME]
    ) as results:
        search.fill(PRODUCT_NAME)
        search.press("Enter")
    assert results.value.ok
    page.get_by_role("link", name=PRODUCT_NAME, exact=True).click()
    expect(page).to_have_url(re.compile(rf"/products/{PRODUCT_ID}$"))
    page.get_by_test_id("product-color-white").click()
    page.get_by_test_id("product-size-m").click()
    with page.expect_response(
        lambda response: urlsplit(response.url).path == "/api/v1/cart/items" and response.request.method == "POST"
    ) as added:
        page.get_by_test_id("product-add-to-cart").click()
    assert added.value.status == 201
    page.goto("/cart")
    expect(page.get_by_text(PRODUCT_NAME, exact=True)).to_be_visible()
    page.get_by_test_id("cart-checkout").click()

    for field, value in RECIPIENT.items():
        page.get_by_test_id(f"checkout-{field}").fill(value)
    page.get_by_test_id("checkout-promotion-code").fill(PROMOTION_CODE)
    page.get_by_role("radio", name="VNPay", exact=True).check()
    with page.expect_response(
        lambda response: urlsplit(response.url).path == "/api/v1/orders" and response.request.method == "POST"
    ) as created:
        page.get_by_test_id("checkout-place-order").click()
    assert created.value.status == 201
    expect(page).to_have_url(re.compile(r"/payment/result\?"))
    # The full-page redirect can discard the POST response body in Chromium.
    payment_url = page.url
    orders = response_json(page.request.get("/api/v1/orders"), 200)["items"]
    assert len(orders) == 1  # This customer was created at the start of the test.
    order = orders[0]
    assert order["discountAmount"] > 0
    complete_mock_payment(page.request, base_url, {"order": order, "paymentUrl": payment_url})
    expect(page.get_by_test_id("payment-result-status")).to_have_text("Thanh toán thành công", timeout=15000)
    page.get_by_test_id("payment-view-orders").click()

    order_id = order["orderId"]
    row = page.get_by_test_id(f"customer-order-{order_id}")
    expect(row.get_by_test_id("order-status")).to_have_text("Đã xác nhận")
    staff = new_context().new_page()
    login(staff, "staff1", seed_password, ROLE_HOME["staff1"])
    deliver_in_staff_ui(staff, order_id)

    page.reload()
    expect(row.get_by_test_id("order-status")).to_have_text("Đã giao")
    row.get_by_role("button", name="Xem chi tiết").click()
    page.get_by_role("dialog").get_by_test_id("order-review").click()
    expect(page).to_have_url(re.compile(rf"/orders/{order_id}/review$"))
    item = page.get_by_test_id(f"review-product-{PRODUCT_ID}")
    item.get_by_role("button", name="Viết đánh giá").click()
    page.get_by_test_id("review-rating-5").click()
    comment = f"Đánh giá E2E cho đơn {order_id}"
    page.get_by_test_id("review-comment").fill(comment)
    with page.expect_response(
        lambda response: urlsplit(response.url).path == "/api/v1/reviews" and response.request.method == "POST"
    ) as submitted:
        page.get_by_test_id("review-submit").click()
    assert submitted.value.status == 201
    page.goto(f"/products/{PRODUCT_ID}")
    expect(page.get_by_text(comment, exact=True)).to_be_visible()


def revenue_totals(admin, day):
    admin.get_by_test_id("report-type").select_option("REVENUE_SUMMARY")
    admin.get_by_test_id("report-start-date").fill(day)
    admin.get_by_test_id("report-end-date").fill(day)
    def matches_report(response):
        url = urlsplit(response.url)
        params = parse_qs(url.query)
        return (
            url.path == "/api/v1/admin/reports/sales"
            and params.get("type") == ["REVENUE_SUMMARY"]
            and params.get("startDate") == [day]
            and params.get("endDate") == [day]
        )

    with admin.expect_response(matches_report) as report:
        admin.get_by_test_id("report-run").click()
    totals = response_json(report.value, 200)["data"]
    assert totals["orderCount"] >= 0
    displayed = admin.get_by_test_id("report-total-revenue")
    amount_pattern = r"[.\s,]*".join(str(totals["netRevenue"]))
    expect(displayed).to_have_text(re.compile(rf"^{amount_pattern}\s*₫$"))
    return totals


def test_e2e_02_staff_delivery_and_admin_sales(page, new_context, seed_password, base_url):
    admin = new_context().new_page()
    login(admin, "admin1", seed_password, ROLE_HOME["admin1"])
    day = datetime.now(ZoneInfo("Asia/Ho_Chi_Minh")).date().isoformat()
    before = response_json(
        admin.request.get(
            "/api/v1/admin/reports/sales",
            params={"type": "REVENUE_SUMMARY", "startDate": day, "endDate": day, "groupBy": "DAY"},
        ),
        200,
    )["data"]

    buyer = new_context().request
    sign_in_test_buyer(buyer)
    response_json(buyer.post("/api/v1/cart/items", data={"variantId": VARIANT_ID, "quantity": 1}), 201)
    checkout = response_json(buyer.post("/api/v1/orders", data={**RECIPIENT, "paymentMethod": "VNPAY"}), 201)
    complete_mock_payment(buyer, base_url, checkout)

    order = checkout["order"]
    login(page, "staff1", seed_password, ROLE_HOME["staff1"])
    deliver_in_staff_ui(page, order["orderId"])
    admin.reload()
    after = revenue_totals(admin, day)
    assert after["orderCount"] == before["orderCount"] + 1
    assert after["netRevenue"] == before["netRevenue"] + order["subtotal"] - order["discountAmount"]
    assert after["orderTotal"] == before["orderTotal"] + order["totalAmount"]


@pytest.mark.parametrize(
    ("username", "path"),
    [
        ("customer1", "/manage"),
        ("customer1", "/manage/orders"),
        ("customer1", "/manage/products"),
        ("customer1", "/manage/inventory"),
        ("customer1", "/manage/promotions"),
        ("customer1", "/manage/reports"),
        ("staff1", "/manage/promotions"),
        ("staff1", "/manage/reports"),
    ],
)
def test_e2e_03_wrong_role_sees_forbidden(page, username, path, seed_password):
    login(page, username, seed_password, ROLE_HOME[username])
    page.goto(path)
    expect(page.get_by_role("heading", name="Bạn không có quyền truy cập", exact=True)).to_be_visible()
    expect(page).to_have_url(re.compile(rf"{re.escape(path)}$"))


def test_e2e_03_guest_is_redirected_to_login(page):
    page.goto("/profile")
    expect(page).to_have_url(re.compile(r"/login\?redirect=%2Fprofile$"))
    expect(page.get_by_role("button", name="Đăng nhập", exact=True)).to_be_visible()


def test_e2e_04_mock_payment_failure(page, base_url):
    sign_in_test_buyer(page.request)
    response_json(page.request.post("/api/v1/cart/items", data={"variantId": VARIANT_ID, "quantity": 1}), 201)
    checkout = response_json(
        page.request.post("/api/v1/orders", data={**RECIPIENT, "paymentMethod": "VNPAY"}), 201
    )

    complete_mock_payment(page.request, base_url, checkout, success=False)
    page.goto(checkout["paymentUrl"])
    expect(page.get_by_test_id("payment-result-status")).to_have_text("Thanh toán chưa thành công")

    page.get_by_test_id("payment-view-orders").click()
    order_id = checkout["order"]["orderId"]
    row = page.get_by_test_id(f"customer-order-{order_id}")
    expect(row.get_by_text("Thanh toán: Thanh toán thất bại", exact=True)).to_be_visible()
    row.get_by_role("button", name="Xem chi tiết").click()
    expect(page.get_by_role("dialog").get_by_role("button", name="Thanh toán lại")).to_be_visible()

    cancelled = response_json(page.request.post(f"/api/v1/orders/{order_id}/cancel"), 200)
    assert cancelled["orderStatus"] == "CANCELLED"
    assert cancelled["paymentStatus"] == "FAILED"


async def place_orders_concurrently(base_url, storage_states):
    async with async_playwright() as playwright:
        buyers = [
            await playwright.request.new_context(base_url=base_url, storage_state=state)
            for state in storage_states
        ]
        responses = await asyncio.gather(
            *(buyer.post("/api/v1/orders", data={**RECIPIENT, "paymentMethod": "VNPAY"}) for buyer in buyers)
        )
        return [(response.status, await response.json()) for response in responses]


def test_e2e_05_two_buyers_compete_for_last_item(new_context, base_url, seed_password):
    buyers = [new_context().request for _ in range(2)]
    for buyer in buyers:
        sign_in_test_buyer(buyer)

    product = response_json(buyers[0].get("/api/v1/products/30"), 200)
    variant = next(variant for variant in product["variants"] if variant["size"] == "S" and variant["color"] == "Be")
    variant_id = variant["variantId"]
    assert variant["availableQuantity"] == 1, "Cần DB test mới với biến thể blazer S/Be còn đúng 1 món"
    for buyer in buyers:
        response_json(buyer.post("/api/v1/cart/items", data={"variantId": variant_id, "quantity": 1}), 201)

    staff = new_context().request
    response_json(
        staff.post("/api/v1/auth/login", data={"identifier": "staff1", "password": seed_password}), 200
    )
    inventory_url = f"/api/v1/inventory/{variant_id}"
    assert response_json(staff.get(inventory_url), 200)["reservedQuantity"] == 0

    storage_states = [buyer.storage_state() for buyer in buyers]
    # The synchronous Playwright fixture owns the event loop on this thread.
    with ThreadPoolExecutor(max_workers=1) as executor:
        results = executor.submit(asyncio.run, place_orders_concurrently(base_url, storage_states)).result()
    assert sorted(status for status, _ in results) == [201, 409], results
    winner = next(index for index, (status, _) in enumerate(results) if status == 201)
    assert results[1 - winner][1]["error"]["code"] == "OUT_OF_STOCK"
    assert response_json(buyers[1 - winner].get("/api/v1/orders"), 200)["items"] == []

    reserved = response_json(staff.get(inventory_url), 200)
    assert (reserved["quantity"], reserved["reservedQuantity"], reserved["availableQuantity"]) == (1, 1, 0)
    complete_mock_payment(buyers[winner], base_url, results[winner][1])
    sold = response_json(staff.get(inventory_url), 200)
    assert (sold["quantity"], sold["reservedQuantity"], sold["availableQuantity"]) == (0, 0, 0)
