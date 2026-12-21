from dataclasses import replace
from urllib.parse import parse_qs, urlparse

from app.services import payment_gateways


def test_vnpay_create_url_contains_valid_signature(monkeypatch):
    monkeypatch.setattr(
        payment_gateways,
        "settings",
        replace(
            payment_gateways.settings,
            vnpay_tmn_code="TESTCODE",
            vnpay_hash_secret="test-secret",
            vnpay_ipn_url="https://example.com/ipn",
            vnpay_payment_url="https://sandbox.vnpayment.vn/paymentv2/vpcpay.html",
            vnpay_return_url="http://localhost:5173/payment/result",
        ),
    )

    url = payment_gateways.vnpay_create_url("SHOP101ABC", 200000, "Test order")
    params = {key: value[0] for key, value in parse_qs(urlparse(url).query).items()}

    assert params["vnp_TxnRef"] == "SHOP101ABC"
    assert params["vnp_Amount"] == "20000000"
    assert payment_gateways.verify_vnpay(params) is True


def test_vnpay_invalid_signature_is_rejected(monkeypatch):
    monkeypatch.setattr(
        payment_gateways,
        "settings",
        replace(
            payment_gateways.settings,
            vnpay_hash_secret="test-secret",
        ),
    )

    data = {
        "vnp_TxnRef": "SHOP101ABC",
        "vnp_Amount": "20000000",
        "vnp_ResponseCode": "00",
        "vnp_TransactionStatus": "00",
        "vnp_SecureHash": "invalid-signature",
    }

    assert payment_gateways.verify_vnpay(data) is False


def test_vnpay_tampered_amount_invalidates_signature(monkeypatch):
    monkeypatch.setattr(
        payment_gateways,
        "settings",
        replace(
            payment_gateways.settings,
            vnpay_tmn_code="TESTCODE",
            vnpay_hash_secret="test-secret",
            vnpay_ipn_url="https://example.com/ipn",
            vnpay_payment_url="https://sandbox.vnpayment.vn/paymentv2/vpcpay.html",
            vnpay_return_url="http://localhost:5173/payment/result",
        ),
    )

    url = payment_gateways.vnpay_create_url("SHOP101ABC", 200000, "Test order")
    params = {key: value[0] for key, value in parse_qs(urlparse(url).query).items()}

    params["vnp_Amount"] = "1"

    assert payment_gateways.verify_vnpay(params) is False


def test_vnpay_rejects_when_secret_is_empty(monkeypatch):
    monkeypatch.setattr(
        payment_gateways,
        "settings",
        replace(payment_gateways.settings, vnpay_hash_secret=""),
    )
    assert (
        payment_gateways.verify_vnpay(
            {
                "vnp_TxnRef": "SHOP101ABC",
                "vnp_Amount": "20000000",
                "vnp_SecureHash": "signature-made-with-empty-key",
            }
        )
        is False
    )


def test_momo_signature_is_deterministic(monkeypatch):
    monkeypatch.setattr(
        payment_gateways,
        "settings",
        replace(
            payment_gateways.settings,
            momo_access_key="test-access",
            momo_secret_key="test-secret",
        ),
    )

    data = {
        "amount": "200000",
        "orderId": "SHOP101ABC",
        "requestId": "REQUEST-001",
    }
    keys = ["accessKey", "amount", "orderId", "requestId"]

    signature_1 = payment_gateways.momo_signature(data, keys)
    signature_2 = payment_gateways.momo_signature(data, keys)

    assert signature_1 == signature_2
    assert len(signature_1) == 64


def test_momo_invalid_signature_is_rejected(monkeypatch):
    monkeypatch.setattr(
        payment_gateways,
        "settings",
        replace(
            payment_gateways.settings,
            momo_access_key="test-access",
            momo_secret_key="test-secret",
        ),
    )

    data = {
        "amount": "200000",
        "extraData": "",
        "message": "Success",
        "orderId": "SHOP101ABC",
        "orderInfo": "Test order",
        "orderType": "momo_wallet",
        "partnerCode": "MOMO",
        "payType": "qr",
        "requestId": "REQUEST-001",
        "responseTime": "1730000000000",
        "resultCode": 0,
        "transId": "TRANS-001",
        "signature": "invalid-signature",
    }

    assert payment_gateways.verify_momo(data) is False


def test_momo_rejects_when_secret_is_empty(monkeypatch):
    monkeypatch.setattr(
        payment_gateways,
        "settings",
        replace(
            payment_gateways.settings,
            momo_access_key="test-access",
            momo_secret_key="",
        ),
    )
    assert (
        payment_gateways.verify_momo(
            {
                "amount": "200000",
                "orderId": "SHOP101ABC",
                "signature": "signature",
            }
        )
        is False
    )


def test_momo_rejects_when_access_key_is_empty(monkeypatch):
    monkeypatch.setattr(
        payment_gateways,
        "settings",
        replace(
            payment_gateways.settings,
            momo_access_key="",
            momo_secret_key="test-secret",
        ),
    )
    assert (
        payment_gateways.verify_momo(
            {
                "amount": "200000",
                "orderId": "SHOP101ABC",
                "signature": "signature",
            }
        )
        is False
    )


def test_momo_ipn_uses_configured_access_key(monkeypatch):
    monkeypatch.setattr(
        payment_gateways,
        "settings",
        replace(
            payment_gateways.settings,
            momo_access_key="configured-access",
            momo_secret_key="test-secret",
        ),
    )
    data = {
        "amount": "200000",
        "extraData": "",
        "message": "Success",
        "orderId": "SHOP101ABC",
        "orderInfo": "Test order",
        "orderType": "momo_wallet",
        "partnerCode": "MOMO",
        "payType": "qr",
        "requestId": "REQUEST-001",
        "responseTime": "1730000000000",
        "resultCode": 0,
        "transId": "TRANS-001",
    }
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
    signed_data = {**data, "accessKey": "configured-access"}
    data["signature"] = payment_gateways.momo_signature(signed_data, keys)
    assert "accessKey" not in data
    assert payment_gateways.verify_momo(data) is True
