from fastapi import APIRouter, Depends, Query
from pymysql.connections import Connection

from app.db import get_conn, transaction
from app.dependencies.auth import CurrentUser, require_role
from app.schemas.catalog import InventoryItemOut, InventoryListResponse, InventoryUpdateRequest
from app.services import inventory_service

router = APIRouter(prefix="/inventory", tags=["Inventory"])


@router.get("", response_model=InventoryListResponse)
def get_inventory_list(
    low_stock_only: bool = Query(default=False, alias="lowStockOnly"),
    threshold: int = Query(default=5, ge=0),
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=20, ge=1, le=100),
    _user: CurrentUser = Depends(require_role("STAFF", "ADMIN")),
    conn: Connection = Depends(get_conn),
):
    data, total = inventory_service.list_inventory(
        conn, low_stock_only=low_stock_only, threshold=threshold, page=page, limit=limit
    )
    return {"data": data, "page": page, "limit": limit, "total": total}


@router.get("/{variant_id}", response_model=InventoryItemOut)
def get_inventory_detail(
    variant_id: int,
    _user: CurrentUser = Depends(require_role("STAFF", "ADMIN")),
    conn: Connection = Depends(get_conn),
):
    return inventory_service.get_stock(conn, variant_id)


@router.patch("/{variant_id}", response_model=InventoryItemOut)
def update_inventory(
    variant_id: int,
    body: InventoryUpdateRequest,
    _user: CurrentUser = Depends(require_role("STAFF", "ADMIN")),
    conn: Connection = Depends(get_conn),
):
    with transaction(conn):
        return inventory_service.update_stock(conn, variant_id, body.quantity)
