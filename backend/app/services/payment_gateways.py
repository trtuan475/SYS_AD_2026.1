import hashlib
import hmac
from datetime import datetime
from urllib.parse import urlencode

from app.config import settings


def vnpay_create_url(merchant_ref: str, amount: int, order_info: str) -> str:
    if not settings.vnpay_tmn_code or not settings.vnpay_hash_secret or not settings.vnpay_ipn_url:
        if settings.dev_mock_payments:
            return f"{settings.vnpay_return_url}?mockRef={merchant_ref}"
        raise RuntimeError("VNPay chưa được cấu hình đầy đủ (TMN_CODE, HASH_SECRET, IPN_URL)")
    from zoneinfo import ZoneInfo

    now = datetime.now(ZoneInfo("Asia/Ho_Chi_Minh"))
    params = {
        "vnp_Version": "2.1.0",
        "vnp_Command": "pay",
        "vnp_TmnCode": settings.vnpay_tmn_code,
        "vnp_Amount": str(amount * 100),
        "vnp_CurrCode": "VND",
        "vnp_TxnRef": merchant_ref,
        "vnp_OrderInfo": order_info,
        "vnp_OrderType": "other",
        "vnp_Locale": "vn",
        "vnp_ReturnUrl": settings.vnpay_return_url,
        "vnp_IpAddr": "127.0.0.1",
        "vnp_CreateDate": now.strftime("%Y%m%d%H%M%S"),
    }
    raw = urlencode(sorted(params.items()))
    params["vnp_SecureHash"] = hmac.new(settings.vnpay_hash_secret.encode(), raw.encode(), hashlib.sha512).hexdigest()
    return settings.vnpay_payment_url + "?" + urlencode(params)


def verify_vnpay(params: dict) -> bool:
    secret = settings.vnpay_hash_secret
    if not secret:
        return False

    received = params.get("vnp_SecureHash", "")
    if not received:
        return False

    data = {key: value for key, value in params.items() if key not in ("vnp_SecureHash", "vnp_SecureHashType")}
    raw = urlencode(sorted(data.items()))
    expected = hmac.new(secret.encode(), raw.encode(), hashlib.sha512).hexdigest()
    return hmac.compare_digest(str(received).lower(), expected.lower())


def momo_signature(data: dict, keys: list[str]) -> str:
    raw = "&".join(f"{k}={data.get(k, '')}" for k in keys)
    return hmac.new(settings.momo_secret_key.encode(), raw.encode(), hashlib.sha256).hexdigest()


async def momo_create(merchant_ref: str, request_id: str, amount: int, order_info: str) -> str:
    import json
    import urllib.request

    if not all((settings.momo_partner_code, settings.momo_access_key, settings.momo_secret_key, settings.momo_ipn_url)):
        if settings.dev_mock_payments:
            return f"{settings.momo_return_url}?mockRef={merchant_ref}"
        raise RuntimeError("MoMo chưa được cấu hình đầy đủ")
    body = {
        "partnerCode": settings.momo_partner_code,
        "accessKey": settings.momo_access_key,
        "requestId": request_id,
        "amount": str(amount),
        "orderId": merchant_ref,
        "orderInfo": order_info,
        "redirectUrl": settings.momo_return_url,
        "ipnUrl": settings.momo_ipn_url,
        "requestType": "captureWallet",
        "extraData": "",
    }
    keys = [
        "accessKey",
        "amount",
        "extraData",
        "ipnUrl",
        "orderId",
        "orderInfo",
        "partnerCode",
        "redirectUrl",
        "requestId",
        "requestType",
    ]
    body["signature"] = momo_signature(body, keys)
    req = urllib.request.Request(
        settings.momo_api_url,
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=15) as response:
        result = json.loads(response.read())
    if int(result.get("resultCode", -1)) != 0 or not result.get("payUrl"):
        raise RuntimeError("MoMo không tạo được giao dịch: " + str(result.get("message", "unknown")))
    return result["payUrl"]


def verify_momo(data: dict) -> bool:
    access_key = settings.momo_access_key
    secret_key = settings.momo_secret_key
    if not access_key or not secret_key:
        return False

    received = data.get("signature", "")
    if not received:
        return False

    keys = [
        "accessKey",
        "amount",
        "extraData",
        "message",
        "orderId",
        "orderInfo",
        "orderType",
        "partnerCode",
        "payType",
        "requestId",
        "responseTime",
        "resultCode",
        "transId",
    ]
    # MoMo IPN body does not contain accessKey; use the server configuration.
    signed_data = {**data, "accessKey": access_key}
    raw = "&".join(f"{key}={signed_data.get(key, '')}" for key in keys)
    expected = hmac.new(secret_key.encode(), raw.encode(), hashlib.sha256).hexdigest()
    return hmac.compare_digest(str(received), expected)
