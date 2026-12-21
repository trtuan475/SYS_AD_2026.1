from uuid import UUID, uuid4

from fastapi import Cookie, Depends, Response

from app.config import settings
from app.dependencies.auth import CurrentUser, load_session


def ensure_visitor_id(
    response: Response,
    vid: str | None = Cookie(default=None),
    user: CurrentUser | None = Depends(load_session),
) -> str | None:
    """Nhận diện khách; tài khoản đã đăng nhập dùng user_id."""
    if user is not None:
        return None
    if vid:
        try:
            parsed = UUID(vid)
            if parsed.version == 4 and str(parsed) == vid:
                return vid
        except ValueError:
            pass

    visitor_id = str(uuid4())
    response.set_cookie(
        "vid", visitor_id, max_age=31536000, httponly=True, samesite="lax", secure=settings.cookie_secure, path="/"
    )
    return visitor_id
