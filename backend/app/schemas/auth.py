"""Schema của Auth & User (U1–U4), theo RegisterRequest, LoginRequest, User trong openapi.yaml."""

import re
from datetime import datetime
from typing import Literal

from pydantic import field_validator

from app.schemas.base import CamelModel

USERNAME_RE = re.compile(r"^[A-Za-z0-9_]{3,50}$")
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
# Số Việt Nam 10 số bắt đầu bằng 0, hoặc số quốc tế +<mã nước><số> (openapi.yaml, UpdateProfileRequest)
PHONE_RE = re.compile(r"^(0[0-9]{9}|\+[1-9][0-9]{7,14})$")
PASSWORD_RULE = "Mật khẩu 8–72 ký tự, gồm chữ hoa, chữ thường và số"


def check_password(value: str) -> str:
    """Quy tắc mật khẩu mục 4.4.2.2. Giới hạn 72 byte vì bcrypt bỏ phần sau byte thứ 72."""
    ok = (
        len(value) >= 8
        and len(value.encode("utf-8")) <= 72
        and re.search(r"[A-Z]", value)
        and re.search(r"[a-z]", value)
        and re.search(r"[0-9]", value)
    )
    if not ok:
        raise ValueError(PASSWORD_RULE)
    return value


class RegisterRequest(CamelModel):
    # Trường lạ như role, status bị bỏ qua: tài khoản tự đăng ký luôn là CUSTOMER, ACTIVE (TC-U1-07)
    username: str
    email: str
    password: str

    @field_validator("username")
    @classmethod
    def _username(cls, value: str) -> str:
        if not USERNAME_RE.fullmatch(value):
            raise ValueError("Username 3–50 ký tự, chỉ gồm chữ không dấu, số và dấu gạch dưới")
        return value

    @field_validator("email")
    @classmethod
    def _email(cls, value: str) -> str:
        value = value.strip().lower()
        if len(value) > 255 or not EMAIL_RE.fullmatch(value):
            raise ValueError("Email không đúng định dạng")
        return value

    @field_validator("password")
    @classmethod
    def _password(cls, value: str) -> str:
        return check_password(value)


class LoginRequest(CamelModel):
    identifier: str
    password: str

    @field_validator("identifier")
    @classmethod
    def _identifier(cls, value: str) -> str:
        value = value.strip()
        if not value or len(value) > 255:
            raise ValueError("Nhập username hoặc email")
        return value

    @field_validator("password")
    @classmethod
    def _password(cls, value: str) -> str:
        if not value or len(value.encode("utf-8")) > 72:
            raise ValueError("Nhập mật khẩu")
        return value


class UpdateProfileRequest(CamelModel):
    """U4. Chỉ 3 trường này; userId, email, role, status gửi kèm bị bỏ qua (TC-U4-05).
    Trường tuỳ chọn gửi null hoặc chuỗi rỗng thì xoá giá trị."""

    full_name: str
    phone_number: str | None = None
    shipping_address: str | None = None

    @field_validator("full_name")
    @classmethod
    def _full_name(cls, value: str) -> str:
        value = value.strip()
        if not 2 <= len(value) <= 120:
            raise ValueError("Họ tên 2–120 ký tự")
        return value

    @field_validator("phone_number")
    @classmethod
    def _phone_number(cls, value: str | None) -> str | None:
        value = (value or "").strip()
        if not value:
            return None
        if not PHONE_RE.fullmatch(value):
            raise ValueError("Số điện thoại gồm 10 số bắt đầu bằng 0, hoặc dạng +84...")
        return value

    @field_validator("shipping_address")
    @classmethod
    def _shipping_address(cls, value: str | None) -> str | None:
        value = (value or "").strip()
        if not value:
            return None
        if len(value) > 500:
            raise ValueError("Địa chỉ tối đa 500 ký tự")
        return value


class User(CamelModel):
    """Không bao giờ có password_hash."""

    user_id: int
    username: str
    email: str
    full_name: str | None = None
    phone_number: str | None = None
    shipping_address: str | None = None
    avatar: str | None = None
    role: Literal["CUSTOMER", "STAFF", "ADMIN"]
    status: Literal["ACTIVE", "INACTIVE"]
    created_at: datetime


class UserResponse(CamelModel):
    user: User


class LoginResponse(CamelModel):
    user: User
    redirect_to: str
