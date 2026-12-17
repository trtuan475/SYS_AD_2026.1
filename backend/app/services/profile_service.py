"""Hồ sơ người dùng (U4, C_ProfileController): sửa thông tin, đổi ảnh đại diện."""

import logging
import secrets
from pathlib import Path

from pymysql.connections import Connection

from app.config import settings
from app.errors import AppError
from app.models import user_model
from app.schemas.auth import UpdateProfileRequest

logger = logging.getLogger(__name__)

AVATAR_MAX_BYTES = 2 * 1024 * 1024
AVATAR_FOLDER = "avatars"


def update_profile(conn: Connection, user_id: int, data: UpdateProfileRequest) -> dict:
    user_model.update_profile(conn, user_id, data.full_name, data.phone_number, data.shipping_address)
    return user_model.find_by_id(conn, user_id)


def detect_image_type(content: bytes) -> str | None:
    """Nhận loại ảnh theo nội dung (magic bytes), không tin đuôi file. Trả đuôi file hoặc None."""
    if content.startswith(b"\xff\xd8\xff"):
        return "jpg"
    if content.startswith(b"\x89PNG\r\n\x1a\n"):
        return "png"
    if len(content) >= 12 and content[:4] == b"RIFF" and content[8:12] == b"WEBP":
        return "webp"
    return None


def _avatar_dir() -> Path:
    path = Path(settings.upload_dir) / AVATAR_FOLDER
    path.mkdir(parents=True, exist_ok=True)
    return path


def _delete_old_avatar(url: str | None) -> None:
    """Xoá file ảnh cũ nếu do hệ thống lưu (/uploads/avatars/<tên>). Lỗi chỉ ghi log."""
    prefix = f"/uploads/{AVATAR_FOLDER}/"
    if not url or not url.startswith(prefix):
        return
    name = url.removeprefix(prefix)
    if "/" in name or "\\" in name or name.startswith("."):
        return
    try:
        (_avatar_dir() / name).unlink(missing_ok=True)
    except OSError:
        logger.exception("Không xoá được ảnh đại diện cũ %s", name)


def update_avatar(conn: Connection, user_id: int, content: bytes) -> dict:
    """Kiểm tra ảnh (.jpg, .png, .webp theo nội dung, ≤ 2 MB), lưu với tên ngẫu nhiên, cập nhật user.avatar."""
    if len(content) > AVATAR_MAX_BYTES:
        raise AppError(400, "FILE_TOO_LARGE", "Ảnh tối đa 2 MB")
    ext = detect_image_type(content)
    if ext is None:
        raise AppError(400, "INVALID_FILE_TYPE", "Chỉ nhận ảnh .jpg, .png hoặc .webp")

    old_avatar = user_model.find_by_id(conn, user_id)["avatar"]
    name = f"{secrets.token_hex(16)}.{ext}"
    path = _avatar_dir() / name
    path.write_bytes(content)
    try:
        user_model.update_avatar(conn, user_id, f"/uploads/{AVATAR_FOLDER}/{name}")
    except Exception:
        path.unlink(missing_ok=True)
        raise
    _delete_old_avatar(old_avatar)
    return user_model.find_by_id(conn, user_id)
