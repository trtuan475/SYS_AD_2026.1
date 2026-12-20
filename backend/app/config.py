"""Cấu hình đọc từ biến môi trường (file .env khi chạy trực tiếp, docker-compose khi chạy Docker)."""

import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    app_env: str = os.getenv("APP_ENV", "development")
    port: int = int(os.getenv("PORT", "4000"))
    cors_origin: str = os.getenv("CORS_ORIGIN", "http://localhost:5173")
    db_host: str = os.getenv("DB_HOST", "localhost")
    db_port: int = int(os.getenv("DB_PORT", "3306"))
    db_user: str = os.getenv("DB_USER", "shop")
    db_password: str = os.getenv("DB_PASSWORD", "shop")
    db_name: str = os.getenv("DB_NAME", "clothing_shop")
    order_expire_minutes: int = int(os.getenv("ORDER_EXPIRE_MINUTES", "15"))
    # Thư mục lưu ảnh upload (avatar, ảnh sản phẩm), phục vụ tại /uploads/...
    upload_dir: str = os.getenv("UPLOAD_DIR", "uploads")
    # Bật job chạy định kỳ (huỷ đơn PENDING quá hạn...). Test đặt false.
    run_scheduler: bool = os.getenv("RUN_SCHEDULER", "true").lower() == "true"
    # Session (C1): hết hạn sau số phút không hoạt động; cookie Secure khi chạy HTTPS
    session_idle_minutes: int = int(os.getenv("SESSION_IDLE_MINUTES", "30"))
    cookie_secure: bool = os.getenv("COOKIE_SECURE", "false").lower() == "true"
        # VNPay
    vnpay_payment_url: str = os.getenv(
        "VNPAY_PAYMENT_URL",
        "https://sandbox.vnpayment.vn/paymentv2/vpcpay.html"
    )
    vnpay_tmn_code: str = os.getenv("VNPAY_TMN_CODE", "")
    vnpay_hash_secret: str = os.getenv("VNPAY_HASH_SECRET", "")
    vnpay_return_url: str = os.getenv(
        "VNPAY_RETURN_URL",
        "http://localhost:5173/payment/result"
    )
    vnpay_ipn_url: str = os.getenv("VNPAY_IPN_URL", "")
    # MoMo
    momo_api_url: str = os.getenv(
        "MOMO_API_URL",
        "https://test-payment.momo.vn/v2/gateway/api/create"
    )
    momo_partner_code: str = os.getenv("MOMO_PARTNER_CODE", "")
    momo_access_key: str = os.getenv("MOMO_ACCESS_KEY", "")
    momo_secret_key: str = os.getenv("MOMO_SECRET_KEY", "")
    momo_return_url: str = os.getenv(
        "MOMO_RETURN_URL",
        "http://localhost:5173/payment/result"
    )
    momo_ipn_url: str = os.getenv("MOMO_IPN_URL", "")

    dev_mock_payments: bool = (
        os.getenv("DEV_MOCK_PAYMENTS", "false").lower() == "true"
    )


settings = Settings()
