"""Hồ sơ người dùng (U4): /users/me, /users/me/avatar. Phụ trách: Trần Quốc Tuấn.

Không có user_id trong URL: luôn thao tác trên tài khoản đang đăng nhập.
"""

from fastapi import APIRouter, Depends, File, UploadFile
from pymysql.connections import Connection

from app.db import get_conn
from app.dependencies.auth import CurrentUser, require_auth
from app.models import user_model
from app.schemas.auth import UpdateProfileRequest, UserResponse
from app.services import profile_service

router = APIRouter(prefix="/users", tags=["Auth"])


@router.get("/me", response_model=UserResponse)
def get_me(user: CurrentUser = Depends(require_auth), conn: Connection = Depends(get_conn)):
    """Frontend gọi khi tải trang để biết currentUser: 200 là đã đăng nhập, 401 là Guest."""
    return {"user": user_model.find_by_id(conn, user.user_id)}


@router.put("/me", response_model=UserResponse)
def update_me(
    body: UpdateProfileRequest,
    user: CurrentUser = Depends(require_auth),
    conn: Connection = Depends(get_conn),
):
    """C_ProfileController.updateProfile(): sửa họ tên, số điện thoại, địa chỉ của chính mình."""
    return {"user": profile_service.update_profile(conn, user.user_id, body)}


@router.post("/me/avatar", response_model=UserResponse)
def update_my_avatar(
    avatar: UploadFile = File(...),
    user: CurrentUser = Depends(require_auth),
    conn: Connection = Depends(get_conn),
):
    """C_ProfileController.uploadAvatar(): .jpg, .png, .webp (theo nội dung file), tối đa 2 MB."""
    content = avatar.file.read(profile_service.AVATAR_MAX_BYTES + 1)
    return {"user": profile_service.update_avatar(conn, user.user_id, content)}
