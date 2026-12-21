from fastapi import APIRouter, Depends, Request
from fastapi.responses import JSONResponse, RedirectResponse
from pymysql.connections import Connection

from app.config import settings
from app.db import get_conn, transaction
from app.dependencies.auth import CurrentUser, require_role
from app.errors import AppError
from app.models import checkout_model as model
from app.schemas.checkout import PaymentStatusOut
from app.services import order_service, payment_gateways

router = APIRouter(prefix="/payments", tags=["Payments"])


@router.get("/{merchant_ref}/status", response_model=PaymentStatusOut, response_model_by_alias=True)
def payment_status(
    merchant_ref: str, user: CurrentUser = Depends(require_role("CUSTOMER")), conn: Connection = Depends(get_conn)
):
    p = model.payment_by_ref(conn, merchant_ref)
    if not p or int(p["user_id"]) != user.user_id:
        raise AppError(404, "NOT_FOUND", "Không tìm thấy giao dịch")
    return {
        "merchantTransactionRef": merchant_ref,
        "paymentStatus": p["payment_status"],
        "orderStatus": p["order_status"],
        "providerTransactionRef": p.get("provider_transaction_ref"),
        "amount": model.to_vnd(p["amount"]) if hasattr(model, "to_vnd") else int(p["amount"]),
    }


@router.get("/vnpay/ipn")
def vnpay_ipn(request: Request, conn: Connection = Depends(get_conn)):
    data = dict(request.query_params)
    ref = data.get("vnp_TxnRef", "")
    if not payment_gateways.verify_vnpay(data):
        return {"RspCode": "97", "Message": "Invalid signature"}
    with transaction(conn):
        p = model.payment_by_ref(conn, ref, True)
        if not p or p["gateway"] != "VNPAY":
            return {"RspCode": "01", "Message": "Order not found"}
        if int(data.get("vnp_Amount", "0")) != int(p["amount"]) * 100:
            return {"RspCode": "04", "Message": "Invalid amount"}
        if p["payment_status"] == "SUCCESS":
            return {"RspCode": "00", "Message": "Confirm Success"}
        ok = data.get("vnp_ResponseCode") == "00" and data.get("vnp_TransactionStatus") == "00"
        if ok:
            order_service.process_payment_success(
                conn, p, data.get("vnp_TransactionNo"), data.get("vnp_ResponseCode"), "VNPay payment success"
            )
        else:
            model.update_payment_result(
                conn,
                p["payment_id"],
                "FAILED",
                data.get("vnp_ResponseCode", "FAILED"),
                "VNPay payment failed",
                data.get("vnp_TransactionNo"),
            )
    return {"RspCode": "00", "Message": "Confirm Success"}


@router.post("/momo/ipn")
async def momo_ipn(request: Request, conn: Connection = Depends(get_conn)):
    try:
        data = await request.json()
    except Exception:
        return JSONResponse(status_code=400, content={"message": "Invalid JSON"})
    if not isinstance(data, dict):
        return JSONResponse(status_code=400, content={"message": "Invalid payload"})
    ref = str(data.get("orderId", ""))
    if not payment_gateways.verify_momo(data):
        return JSONResponse(status_code=204, content=None)
    with transaction(conn):
        p = model.payment_by_ref(conn, ref, True)
        if not p or p["gateway"] != "MOMO":
            return JSONResponse(status_code=204, content=None)
        if str(data.get("amount")) != str(int(p["amount"])) or str(data.get("requestId")) != str(
            p["provider_request_id"]
        ):
            return JSONResponse(status_code=204, content=None)
        if p["payment_status"] == "SUCCESS":
            return JSONResponse(status_code=204, content=None)
        if int(data.get("resultCode", -1)) == 0:
            order_service.process_payment_success(
                conn, p, str(data.get("transId", "")), str(data.get("resultCode")), "MoMo payment success"
            )
        else:
            model.update_payment_result(
                conn,
                p["payment_id"],
                "FAILED",
                str(data.get("resultCode")),
                str(data.get("message", "Payment failed")),
                str(data.get("transId", "")),
            )
    return JSONResponse(status_code=204, content=None)


# Browser return chỉ hiển thị kết quả tạm thời, KHÔNG xác nhận thanh toán.
@router.get("/vnpay/return")
def vnpay_return(request: Request):
    return RedirectResponse(settings.vnpay_return_url + "?" + str(request.url.query))


@router.get("/momo/return")
def momo_return(request: Request):
    return RedirectResponse(settings.momo_return_url + "?" + str(request.url.query))
