# Thiết kế xác thực và phân quyền (C1)

> Phụ trách: Trần Quốc Tuấn · **Đã chốt 16/12/2026** · Use case U1–U4
>
> File liên quan: [migration 001](../../backend/db/migrations/001_auth_create_user.sql), [openapi.yaml](../api/openapi.yaml) (tag Auth), [rbac-matrix.md](rbac-matrix.md).

Mọi module dùng chung phần này. Ai cần biết "người đang gọi API là ai" thì đọc mục 4.

## 1. Mật khẩu

- Hash bằng **bcrypt, cost 10** (thư viện `bcrypt`). Chỉ lưu `password_hash`, không bao giờ trả về API hay ghi log.
- Quy tắc (mục 4.4.2.2): 8–72 ký tự, có ít nhất 1 chữ hoa, 1 chữ thường và 1 chữ số. Giới hạn 72 vì bcrypt bỏ qua phần sau byte thứ 72.
- Đăng nhập sai không nói rõ sai username hay sai mật khẩu: luôn trả `401 INVALID_CREDENTIALS`.
- Tài khoản `INACTIVE` nhập đúng mật khẩu thì trả `403 ACCOUNT_INACTIVE`. Sai mật khẩu vẫn trả 401 như thường.

## 2. Session

| Mục | Quyết định |
|---|---|
| Token | 32 byte ngẫu nhiên (`secrets.token_urlsafe(32)`), dạng base64url, gửi trong cookie `sid` |
| Lưu trong DB | `user_session.session_id` = SHA-256 (hex) của token. Lộ bảng session cũng không đăng nhập được |
| Cookie | `HttpOnly; SameSite=Lax; Path=/`; thêm `Secure` khi chạy HTTPS (CP4). Không đặt `Max-Age`: đóng trình duyệt là mất cookie |
| Hết hạn | **30 phút không hoạt động**. `expiry_time` = lần gọi API hợp lệ gần nhất + 30 phút |
| Gia hạn | Mỗi request hợp lệ đẩy `expiry_time` lùi lại. Để đỡ ghi DB, chỉ cập nhật khi còn dưới 25 phút |
| Hết hạn thì | Middleware đổi `status` thành `EXPIRED`, xoá cookie, trả `401 SESSION_EXPIRED` |
| Đăng xuất | `status` thành `INVALIDATED`, xoá cookie. Luôn trả 204, kể cả khi không có session |
| Đăng nhập lại | Có cookie `sid` cũ thì huỷ session cũ trước khi tạo session mới |
| Nhiều thiết bị | Cho phép. Mỗi lần đăng nhập là một session riêng |
| Khoá tài khoản | Admin đổi `user.status` sang `INACTIVE` thì đổi luôn mọi session `ACTIVE` của user đó thành `INVALIDATED` |
| Dọn dẹp | Không cần job riêng ở bản này; session cũ bị xoá theo user (F1) hoặc dọn tay |

Vòng đời session:

```mermaid
stateDiagram-v2
    [*] --> ACTIVE: đăng nhập (U2)
    ACTIVE --> ACTIVE: request hợp lệ, gia hạn 30 phút
    ACTIVE --> EXPIRED: quá 30 phút không hoạt động
    ACTIVE --> INVALIDATED: đăng xuất (U3), đăng nhập lại, hoặc bị khoá tài khoản
    EXPIRED --> [*]
    INVALIDATED --> [*]
```

## 3. Chống CSRF

Cookie `SameSite=Lax` không được gửi kèm request `POST/PUT/PATCH/DELETE` từ trang web khác. Thêm vào đó, mọi API ghi dữ liệu chỉ nhận `Content-Type: application/json`, nên form HTML của trang khác không gửi được. Bản này không dùng CSRF token.

Riêng IPN của VNPay, MoMo không dùng cookie mà xác thực bằng chữ ký (xem [payment-integration.md](../payment-integration.md)).

## 4. Dependency xác thực dùng chung (hợp đồng cho các module)

File: `backend/app/dependencies/auth.py` (Trần Quốc Tuấn viết ở CP2). Backend dùng FastAPI ([ADR 001](../adr/001-tech-stack.md)), nên "middleware" của bản thiết kế là các dependency:

| Dependency | Tương ứng bản Node cũ | Hành vi |
|---|---|---|
| `load_session` | `loadSession` | Chạy cho mọi request cần biết người dùng, **không chặn**. Có session hợp lệ thì trả `CurrentUser`, không có thì trả `None` (Guest) |
| `require_auth` | `requireAuth` | Không có session → 401 `UNAUTHENTICATED`; hết hạn → 401 `SESSION_EXPIRED`. Trả `CurrentUser` |
| `require_role(*roles)` | `requireRole(...roles)` | Như `require_auth`, thêm sai role → 403 `FORBIDDEN` |

```python
from fastapi import APIRouter, Depends

from app.dependencies.auth import CurrentUser, load_session, require_auth, require_role

router = APIRouter()

# Chỉ cần đăng nhập
@router.get("/users/me")
def get_profile(user: CurrentUser = Depends(require_auth)): ...

# Cần role: chưa đăng nhập → 401 UNAUTHENTICATED; sai role → 403 FORBIDDEN
@router.get("/cart")
def get_cart(user: CurrentUser = Depends(require_role("CUSTOMER"))): ...

@router.patch("/admin/orders/{order_id}/status")
def update_status(order_id: int, user: CurrentUser = Depends(require_role("STAFF", "ADMIN"))): ...

# Guest vẫn dùng được, nhưng cần biết có đăng nhập hay không
@router.get("/recommendations")
def get_recommendations(user: CurrentUser | None = Depends(load_session)): ...
```

Dữ liệu người dùng hiện tại:

```python
@dataclass(frozen=True)
class CurrentUser:
    user_id: int      # 12
    role: str         # "CUSTOMER" | "STAFF" | "ADMIN"
    username: str     # "tuantq"
```

Quy tắc khi dùng:

- **Luôn lấy `user_id` từ `current_user`** (giá trị dependency trả về), không bao giờ nhận `userId` từ body hay query. Ví dụ giỏ hàng, đơn hàng của "tôi" thì lọc theo `current_user.user_id`.
- Truy cập tài nguyên của người khác (đơn, giỏ, đánh giá) thì trả **404**, không trả 403, để không lộ tài nguyên đó có tồn tại.
- `require_role` đã gồm `require_auth`, không cần dùng cả hai.
- Viết test: dùng helper `login_as(client, role)` trong `backend/tests/helpers.py` (CP2) để lấy cookie của tài khoản seed.
- Thư viện: `bcrypt` (hash mật khẩu), `secrets` và `hashlib` có sẵn trong Python (tạo token, SHA-256).

Mã lỗi xác thực dùng chung (theo Q3 trong [rbac-matrix.md](rbac-matrix.md)):

| HTTP | `error.code` | Khi nào |
|:--:|---|---|
| 401 | `UNAUTHENTICATED` | Không có cookie `sid`, hoặc session không tồn tại / đã huỷ |
| 401 | `SESSION_EXPIRED` | Session quá 30 phút không hoạt động |
| 401 | `INVALID_CREDENTIALS` | Đăng nhập sai username/email hoặc mật khẩu |
| 403 | `FORBIDDEN` | Đã đăng nhập nhưng sai role |
| 403 | `ACCOUNT_INACTIVE` | Đăng nhập đúng mật khẩu nhưng tài khoản đã bị khoá |
| 409 | `EMAIL_TAKEN`, `USERNAME_TAKEN` | Đăng ký trùng email hoặc username (không phân biệt hoa thường) |

Frontend: gặp 401 ở bất kỳ API nào thì xoá `currentUser` và chuyển tới `/login?redirect=<trang hiện tại>`.

## 5. Sau khi đăng nhập đi đâu

`redirectToRoleDashboard()` trả `redirectTo` trong response đăng nhập:

| Role | `redirectTo` |
|---|---|
| CUSTOMER | `/` (hoặc trang trong `?redirect=` nếu có) |
| STAFF | `/manage/orders` |
| ADMIN | `/manage/reports` |

Frontend chỉ chấp nhận `?redirect=` là đường dẫn nội bộ (bắt đầu bằng `/`, không phải `//`), tránh bị chuyển hướng sang trang khác.

## 6. Tài khoản seed (CP2)

File `backend/db/seeds/001_auth_seed.sql`, chỉ dùng cho môi trường dev. Mật khẩu ghi ở biến `SEED_ACCOUNT_PASSWORD` trong `backend/.env.example`, không ghi trong tài liệu này. Nạp bằng `python -m app.dbtool seed` (Docker tự chạy khi backend khởi động).

| username | role |
|---|---|
| `customer1` (email `customer1@test.vn`) | CUSTOMER |
| `staff1` | STAFF |
| `admin1` | ADMIN |
| `customer2` | CUSTOMER, `status = 'INACTIVE'` (để test tài khoản bị khoá, TC-U2-04) |

## 7. Ngoài phạm vi bản này

Quên mật khẩu, đổi mật khẩu, xác thực email, đăng nhập Google: không có trong báo cáo Part 1–4. Giới hạn số lần đăng nhập sai (rate limit) làm ở CP4.
