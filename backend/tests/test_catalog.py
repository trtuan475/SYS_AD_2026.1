"""Test U5 (Browse/Search/Filter) & A1 (Manage Products)."""

from tests.helpers import login_as

CATEGORIES = "/api/v1/categories"
PRODUCTS = "/api/v1/products"
UPLOAD = "/api/v1/products/upload-image"

PNG = b"\x89PNG\r\n\x1a\n" + b"\x00" * 100
EXE = b"MZ\x90\x00" + b"\x00" * 100


def _sample_product(category_id: int = 1) -> dict:
    return {
        "categoryId": category_id,
        "name": "Áo khoác test CP2",
        "description": "Sản phẩm dùng cho kiểm thử tự động",
        "basePrice": 450000,
        "images": ["/uploads/products/test.webp"],
        "variants": [
            {"size": "M", "color": "Đen", "price": 450000, "initialStock": 10},
            {"size": "L", "color": "Trắng", "price": 460000, "initialStock": 5},
        ],
    }


def test_list_categories_public(db_client):
    res = db_client.get(CATEGORIES)
    assert res.status_code == 200
    assert len(res.json()["data"]) >= 5


def test_create_category_staff_and_duplicate_conflict(db_client):
    assert db_client.post(CATEGORIES, json={"name": "Phụ kiện"}).status_code == 401
    login_as(db_client, "CUSTOMER")
    assert db_client.post(CATEGORIES, json={"name": "Phụ kiện"}).status_code == 403

    login_as(db_client, "STAFF")
    res = db_client.post(CATEGORIES, json={"name": "Phụ kiện", "description": "Mũ, thắt lưng"})
    assert res.status_code == 201
    assert res.json()["name"] == "Phụ kiện"

    dup = db_client.post(CATEGORIES, json={"name": "Phụ kiện"})
    assert dup.status_code == 409
    assert dup.json()["error"]["code"] == "CATEGORY_EXISTS"


def test_search_vietnamese_ngram_and_filters(db_client):
    """TC-U5-01: tìm từ 2 ký tự 'áo' và lọc theo giá, size."""
    res = db_client.get(PRODUCTS, params={"q": "áo", "size": "M", "minPrice": 100000, "maxPrice": 500000})
    assert res.status_code == 200
    body = res.json()
    assert body["total"] > 0
    assert all(100000 <= p["basePrice"] <= 500000 for p in body["data"])


def test_exact_product_name_ranks_first_before_pagination(db_client):
    name = "Áo sơ mi trắng công sở"
    params = {"q": name, "limit": 12}
    first = db_client.get(PRODUCTS, params=params)
    second = db_client.get(PRODUCTS, params={**params, "page": 2})

    assert first.status_code == second.status_code == 200
    first_page, second_page = first.json(), second.json()
    assert first_page["data"][0]["name"] == name
    assert first_page["total"] == second_page["total"] > params["limit"]
    first_ids = {product["productId"] for product in first_page["data"]}
    second_ids = {product["productId"] for product in second_page["data"]}
    assert first_ids.isdisjoint(second_ids)


def test_search_invalid_price_range_returns_400(db_client):
    """TC-U5-02."""
    res = db_client.get(PRODUCTS, params={"minPrice": 500000, "maxPrice": 100000})
    assert res.status_code == 400
    assert res.json()["error"]["code"] == "VALIDATION_ERROR"


def test_product_crud_and_deactivate(db_client):
    """TC-A1-01, TC-A1-03, TC-A1-04."""
    login_as(db_client, "CUSTOMER")
    assert db_client.post(PRODUCTS, json=_sample_product()).status_code == 403

    login_as(db_client, "STAFF")
    created = db_client.post(PRODUCTS, json=_sample_product())
    assert created.status_code == 201, created.text
    product = created.json()
    pid = product["productId"]
    assert len(product["variants"]) == 2
    assert product["variants"][0]["availableQuantity"] == 10

    updated_payload = _sample_product()
    updated_payload["name"] = "Áo khoác test CP2 (Updated)"
    updated = db_client.put(f"{PRODUCTS}/{pid}", json=updated_payload)
    assert updated.status_code == 200
    assert updated.json()["name"] == "Áo khoác test CP2 (Updated)"

    deact = db_client.patch(f"{PRODUCTS}/{pid}/deactivate")
    assert deact.status_code == 200

    # Guest không thấy sản phẩm INACTIVE
    db_client.post("/api/v1/auth/logout")
    assert db_client.get(f"{PRODUCTS}/{pid}").status_code == 404


def test_create_product_duplicate_variant_returns_409(db_client):
    """TC-A1-02."""
    login_as(db_client, "STAFF")
    payload = _sample_product()
    payload["variants"] = [
        {"size": "M", "color": "Đen", "price": 200000, "initialStock": 5},
        {"size": "m", "color": "đen", "price": 200000, "initialStock": 5},
    ]
    res = db_client.post(PRODUCTS, json=payload)
    assert res.status_code == 409
    assert res.json()["error"]["code"] == "DUPLICATE_VARIANT"


def test_upload_product_image(db_client):
    login_as(db_client, "STAFF")
    ok = db_client.post(UPLOAD, files={"image": ("ao.png", PNG, "image/png")})
    assert ok.status_code == 201
    assert ok.json()["url"].startswith("/uploads/products/")

    bad = db_client.post(UPLOAD, files={"image": ("virus.png", EXE, "image/png")})
    assert bad.status_code == 400
    assert bad.json()["error"]["code"] == "INVALID_FILE_TYPE"
