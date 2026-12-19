import secrets
from pathlib import Path

import pymysql
from pymysql.connections import Connection

from app.config import settings
from app.errors import AppError
from app.models import product_model
from app.schemas.catalog import CategoryCreate, ProductInput
from app.services.profile_service import detect_image_type

PRODUCT_IMAGE_MAX_BYTES = 5 * 1024 * 1024
PRODUCT_IMAGE_FOLDER = "products"


def list_categories(conn: Connection) -> list[dict]:
    return product_model.list_categories(conn, active_only=True)


def create_category(conn: Connection, data: CategoryCreate) -> dict:
    try:
        cat_id = product_model.create_category(conn, data.name, data.description)
    except pymysql.err.IntegrityError as exc:
        raise AppError(409, "CATEGORY_EXISTS", "Tên danh mục đã tồn tại") from exc
    return product_model.find_category_by_id(conn, cat_id)


def search_products(
    conn: Connection,
    *,
    q: str | None = None,
    category_id: int | None = None,
    size: str | None = None,
    color: str | None = None,
    min_price: int | None = None,
    max_price: int | None = None,
    include_inactive: bool = False,
    page: int = 1,
    limit: int = 20,
) -> tuple[list[dict], int]:
    if min_price is not None and max_price is not None and min_price > max_price:
        raise AppError(400, "VALIDATION_ERROR", "Giá tối thiểu không được lớn hơn giá tối đa")
    return product_model.search_products(
        conn,
        q=q.strip() if q else None,
        category_id=category_id,
        size=size.strip() if size else None,
        color=color.strip() if color else None,
        min_price=min_price,
        max_price=max_price,
        include_inactive=include_inactive,
        page=page,
        limit=limit,
    )


def get_product_detail(conn: Connection, product_id: int, include_inactive: bool = False) -> dict:
    product = product_model.find_product_detail(conn, product_id, include_inactive=include_inactive)
    if product is None:
        raise AppError(404, "NOT_FOUND", "Không tìm thấy sản phẩm")
    return product


def _ensure_unique_variants(data: ProductInput) -> None:
    seen: set[tuple[str, str]] = set()
    for v in data.variants:
        key = (v.size.lower(), v.color.lower())
        if key in seen:
            raise AppError(409, "DUPLICATE_VARIANT", f"Biến thể trùng lặp: {v.size} / {v.color}")
        seen.add(key)


def create_product(conn: Connection, data: ProductInput) -> dict:
    if product_model.find_category_by_id(conn, data.category_id) is None:
        raise AppError(400, "INVALID_CATEGORY", "Danh mục không tồn tại")
    _ensure_unique_variants(data)

    product_id = product_model.create_product(
        conn,
        category_id=data.category_id,
        name=data.name,
        description=data.description,
        base_price=data.base_price,
        images=data.images,
        status=data.status,
    )
    for v in data.variants:
        product_model.create_variant_with_inventory(
            conn,
            product_id=product_id,
            size=v.size,
            color=v.color,
            price=v.price,
            initial_stock=v.initial_stock,
        )
    return product_model.find_product_detail(conn, product_id, include_inactive=True)


def update_product(conn: Connection, product_id: int, data: ProductInput) -> dict:
    if product_model.find_product_detail(conn, product_id, include_inactive=True) is None:
        raise AppError(404, "NOT_FOUND", "Không tìm thấy sản phẩm")
    if product_model.find_category_by_id(conn, data.category_id) is None:
        raise AppError(400, "INVALID_CATEGORY", "Danh mục không tồn tại")
    _ensure_unique_variants(data)

    product_model.update_product(
        conn,
        product_id,
        category_id=data.category_id,
        name=data.name,
        description=data.description,
        base_price=data.base_price,
        images=data.images,
        status=data.status,
    )
    for v in data.variants:
        product_model.upsert_variant_with_inventory(
            conn,
            product_id=product_id,
            size=v.size,
            color=v.color,
            price=v.price,
            initial_stock=v.initial_stock,
        )
    return product_model.find_product_detail(conn, product_id, include_inactive=True)


def deactivate_product(conn: Connection, product_id: int) -> None:
    if not product_model.deactivate_product(conn, product_id):
        raise AppError(404, "NOT_FOUND", "Không tìm thấy sản phẩm")


def save_product_image(content: bytes) -> str:
    if len(content) > PRODUCT_IMAGE_MAX_BYTES:
        raise AppError(400, "FILE_TOO_LARGE", "Ảnh tối đa 5 MB")
    ext = detect_image_type(content)
    if ext is None:
        raise AppError(400, "INVALID_FILE_TYPE", "Chỉ nhận ảnh .jpg, .png hoặc .webp")
    folder = Path(settings.upload_dir) / PRODUCT_IMAGE_FOLDER
    folder.mkdir(parents=True, exist_ok=True)
    name = f"{secrets.token_hex(16)}.{ext}"
    (folder / name).write_bytes(content)
    return f"/uploads/{PRODUCT_IMAGE_FOLDER}/{name}"
