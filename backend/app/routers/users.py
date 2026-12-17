"""Hồ sơ người dùng (U4): /users/me. Phụ trách: Trần Quốc Tuấn.

PUT /users/me và POST /users/me/avatar: làm tiếp ở CP2.
"""

from fastapi import APIRouter, Depends
from pymysql.connections import Connection

from app.db import get_conn
from app.dependencies.auth import CurrentUser, require_auth
from app.models import user_model
from app.schemas.auth import UserResponse

router = APIRouter(prefix="/users", tags=["Auth"])


@router.get("/me", response_model=UserResponse)
def get_me(user: CurrentUser = Depends(require_auth), conn: Connection = Depends(get_conn)):
    """Frontend gọi khi tải trang để biết currentUser: 200 là đã đăng nhập, 401 là Guest."""
    return {"user": user_model.find_by_id(conn, user.user_id)}
