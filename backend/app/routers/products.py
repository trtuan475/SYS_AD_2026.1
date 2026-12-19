from fastapi import APIRouter, Depends, File, Query, UploadFile, status
from pymysql.connections import Connection

from app.db import get_conn, transaction
from app.dependencies.auth import CurrentUser, load_session, require_role
from app.schemas.catalog import (
    CategoryCreate,
    CategoryListResponse,
    CategoryOut,
    ProductDetailOut,
    ProductInput,
    ProductListResponse,
    UploadImageResponse,
)
from app.services import product_service

router = APIRouter(tags=["Products"])


@router.get("/categories", response_model=CategoryListResponse)
def get_categories(conn: Connection = Depends(get_conn)):
    return {"data": product_service.list_categories(conn)}


@router.post("/categories", status_code=status.HTTP_201_CREATED, response_model=CategoryOut)
def create_category(
    body: CategoryCreate,
    _user: CurrentUser = Depends(require_role("STAFF", "ADMIN")),
    conn: Connection = Depends(get_conn),
):
    with transaction(conn):
        return product_service.create_category(conn, body)


@router.get("/products", response_model=ProductListResponse)
def get_products(
    q: str | None = None,
    category_id: int | None = Query(default=None, alias="categoryId"),
    size: str | None = None,
    color: str | None = None,
    min_price: int | None = Query(default=None, alias="minPrice", ge=0),
    max_price: int | None = Query(default=None, alias="maxPrice", ge=0),
    include_inactive: bool = Query(default=False, alias="includeInactive"),
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=100),
    user: CurrentUser | None = Depends(load_session),
    conn: Connection = Depends(get_conn),
):
    allow_inactive = include_inactive and user is not None and user.role in {"STAFF", "ADMIN"}
    data, total = product_service.search_products(
        conn,
        q=q,
        category_id=category_id,
        size=size,
        color=color,
        min_price=min_price,
        max_price=max_price,
        include_inactive=allow_inactive,
        page=page,
        limit=limit,
    )
    return {"data": data, "page": page, "limit": limit, "total": total}


@router.post("/products/upload-image", status_code=status.HTTP_201_CREATED, response_model=UploadImageResponse)
def upload_product_image(
    image: UploadFile = File(...),
    _user: CurrentUser = Depends(require_role("STAFF", "ADMIN")),
):
    content = image.file.read(product_service.PRODUCT_IMAGE_MAX_BYTES + 1)
    return {"url": product_service.save_product_image(content)}


@router.get("/products/{product_id}", response_model=ProductDetailOut)
def get_product_detail(
    product_id: int,
    user: CurrentUser | None = Depends(load_session),
    conn: Connection = Depends(get_conn),
):
    allow_inactive = user is not None and user.role in {"STAFF", "ADMIN"}
    return product_service.get_product_detail(conn, product_id, include_inactive=allow_inactive)


@router.post("/products", status_code=status.HTTP_201_CREATED, response_model=ProductDetailOut)
def create_product(
    body: ProductInput,
    _user: CurrentUser = Depends(require_role("STAFF", "ADMIN")),
    conn: Connection = Depends(get_conn),
):
    with transaction(conn):
        return product_service.create_product(conn, body)


@router.put("/products/{product_id}", response_model=ProductDetailOut)
def update_product(
    product_id: int,
    body: ProductInput,
    _user: CurrentUser = Depends(require_role("STAFF", "ADMIN")),
    conn: Connection = Depends(get_conn),
):
    with transaction(conn):
        return product_service.update_product(conn, product_id, body)


@router.patch("/products/{product_id}/deactivate")
def deactivate_product(
    product_id: int,
    _user: CurrentUser = Depends(require_role("STAFF", "ADMIN")),
    conn: Connection = Depends(get_conn),
):
    with transaction(conn):
        product_service.deactivate_product(conn, product_id)
    return {"status": "INACTIVE"}
