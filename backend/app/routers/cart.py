from fastapi import APIRouter, Depends, Response
from pymysql.connections import Connection

from app.db import get_conn, transaction
from app.dependencies.auth import CurrentUser, require_role
from app.models import checkout_model as model
from app.schemas.checkout import CartItemCreate, CartItemUpdate, CartOut
from app.services import cart_service

router = APIRouter(prefix="/cart", tags=["Cart"])


@router.get("", response_model=CartOut)
def get_cart(user: CurrentUser = Depends(require_role("CUSTOMER")), conn: Connection = Depends(get_conn)):
    return cart_service.get_cart(conn, user.user_id)


@router.delete("", status_code=204)
def clear_cart(user: CurrentUser = Depends(require_role("CUSTOMER")), conn: Connection = Depends(get_conn)):
    with transaction(conn):
        model.clear_cart(conn, user.user_id)
    return Response(status_code=204)


@router.post("/items", response_model=CartOut, status_code=201)
def add_item(
    body: CartItemCreate, user: CurrentUser = Depends(require_role("CUSTOMER")), conn: Connection = Depends(get_conn)
):
    with transaction(conn):
        return cart_service.add_item(conn, user.user_id, body.variant_id, body.quantity)


@router.patch("/items/{cart_item_id}", response_model=CartOut)
def update_item(
    cart_item_id: int,
    body: CartItemUpdate,
    user: CurrentUser = Depends(require_role("CUSTOMER")),
    conn: Connection = Depends(get_conn),
):
    with transaction(conn):
        return cart_service.update_item(conn, user.user_id, cart_item_id, body.quantity)


@router.delete("/items/{cart_item_id}", response_model=CartOut)
def delete_item(
    cart_item_id: int, user: CurrentUser = Depends(require_role("CUSTOMER")), conn: Connection = Depends(get_conn)
):
    with transaction(conn):
        return cart_service.remove_item(conn, user.user_id, cart_item_id)
