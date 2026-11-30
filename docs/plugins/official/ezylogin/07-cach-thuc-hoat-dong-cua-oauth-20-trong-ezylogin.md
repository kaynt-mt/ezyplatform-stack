<!--
Mirrored from official marketplace documentation.
Source: https://ezyplatform.com/market/items/ezylogin/docs/cach-thuc-hoat-dong-cua-oauth-20-trong-ezylogin
API: https://ezyplatform.com/api/v1/projects/ezylogin/docs/cach-thuc-hoat-dong-cua-oauth-20-trong-ezylogin/markdown?lang=vi
Plugin: ezylogin | Fetched: 2026-11-30 | Lang: vi
Do not edit by hand — rerun target/mirror_official_docs.py to refresh.
-->

# Cách thức hoạt động của OAuth 2.0 trong EzyLogin

OAuth 2.0 là chuẩn ủy quyền cho phép một ứng dụng truy cập tài nguyên của người dùng thông qua token, thay vì yêu cầu ứng dụng đó biết mật khẩu của người dùng. Trong EzyLogin, OAuth 2.0 được triển khai theo hướng Authorization Code Flow: client chuyển người dùng tới EzyLogin để xác thực và cấp `code`, sau đó client đổi `code` lấy `access_token` và `refresh_token`, rồi dùng `access_token` để lấy thông tin người dùng.

# Kiến trúc tổng quát

```mermaid
sequenceDiagram
    participant User as Người dùng
    participant Client as Ứng dụng client
    participant EzyLogin as EzyLogin
    participant Store as Dữ liệu OAuth

    Client->>EzyLogin: GET /oauth2/auth<br/>client_id, redirect_uri, scope, response_type, state
    EzyLogin->>EzyLogin: Kiểm tra đăng nhập người dùng
    EzyLogin->>Store: Kiểm tra client, redirect_uri, scope
    alt Client yêu cầu phê duyệt
        EzyLogin-->>User: Hiển thị trang phê duyệt
        User->>EzyLogin: POST /oauth2/auth/approve
    end
    EzyLogin->>Store: Tạo hoặc lấy authorization code
    EzyLogin-->>Client: Redirect về redirect_uri?code=...&state=...

    Client->>EzyLogin: POST /v1/oauth2/token<br/>grant_type=authorization_code
    EzyLogin->>Store: Kiểm tra client_secret, redirect_uri, code
    EzyLogin->>Store: Tạo hoặc lấy refresh_token và access_token
    EzyLogin-->>Client: access_token, refresh_token, expires_in, scope

    Client->>EzyLogin: GET /v1/oauth2/user<br/>Authorization: Bearer access_token
    EzyLogin->>Store: Kiểm tra access_token
    EzyLogin-->>Client: Thông tin người dùng theo scope
```

# Luồng cấp authorization code

Client bắt đầu bằng cách redirect người dùng tới:

```http
GET /oauth2/auth
```

Các tham số chính:

- `client_id`: định danh client đã đăng ký trong EzyLogin.
- `redirect_uri`: URL nhận kết quả sau khi cấp quyền.
- `scope`: danh sách quyền client muốn truy cập.
- `response_type`: kiểu phản hồi, thường là `code`.
- `state`: giá trị client gửi kèm để chống giả mạo request và khôi phục trạng thái phía client.
- `user_locale`: ngôn ngữ hoặc locale của người dùng nếu client truyền vào.

EzyLogin xử lý theo thứ tự:

1. Yêu cầu người dùng đã đăng nhập.
2. Kiểm tra `client_id` đang hoạt động.
3. Nếu cấu hình client bắt buộc phê duyệt, chuyển người dùng tới trang approve.
4. Kiểm tra `scope`, `response_type` và `redirect_uri`.
5. Tạo hoặc lấy lại authorization code gắn với client và người dùng.
6. Redirect về `redirect_uri` kèm `code` và `state`.

Ví dụ redirect sau khi thành công:

```text
https://client.example.com/callback?code=AUTH_CODE&state=STATE
```

# Luồng phê duyệt

```mermaid
flowchart TD
    A[Client gọi /oauth2/auth] --> B{Client có bắt buộc phê duyệt?}
    B -- Không --> C[Kiểm tra scope, response_type, redirect_uri]
    B -- Có --> D[Hiển thị trang /oauth2/auth/approve]
    D --> E[Người dùng bấm approve]
    E --> C
    C --> F[Tạo hoặc lấy authorization code]
    F --> G[Redirect về redirect_uri kèm code và state]
```

Khi `approvalPrompt` của client được cấu hình ở chế độ bắt buộc, EzyLogin không cấp code ngay. Thay vào đó, hệ thống render trang phê duyệt để người dùng xác nhận yêu cầu. Sau khi người dùng approve, EzyLogin mới tiếp tục kiểm tra request và cấp authorization code.

# Luồng đổi token

Sau khi nhận được `code`, client gọi:

```http
POST /v1/oauth2/token
```

Với `grant_type=authorization_code`, request cần các tham số:

- `client_id`
- `client_secret`
- `redirect_uri`
- `code`
- `grant_type`

EzyLogin sẽ:

1. Kiểm tra `client_id` và `client_secret`.
2. Kiểm tra `redirect_uri` thuộc danh sách đã đăng ký.
3. Kiểm tra `grant_type`.
4. Với `authorization_code`, kiểm tra `code` có thuộc client hiện tại không.
5. Tạo hoặc lấy `refresh_token`.
6. Tạo hoặc lấy `access_token`.
7. Trả về token dạng Bearer.

Response có dạng:

```json
{
  "token_type": "Bearer",
  "access_token": "...",
  "refresh_token": "...",
  "expires_in": 3600,
  "scope": "profile email"
}
```

# Luồng refresh token

```mermaid
sequenceDiagram
    participant Client as Ứng dụng client
    participant EzyLogin as EzyLogin
    participant Store as Dữ liệu OAuth

    Client->>EzyLogin: POST /v1/oauth2/token<br/>grant_type=refresh_token
    EzyLogin->>Store: Kiểm tra client_id, client_secret, redirect_uri
    EzyLogin->>Store: Kiểm tra refresh_token thuộc client
    EzyLogin->>Store: Tạo hoặc lấy access_token mới
    EzyLogin-->>Client: access_token, refresh_token, expires_in, scope
```

Với `grant_type=refresh_token`, client gửi `refresh_token` thay cho `code`. EzyLogin kiểm tra refresh token còn hợp lệ và thuộc đúng client, sau đó trả về access token để client tiếp tục gọi API.

# Luồng lấy thông tin người dùng

Client gọi:

```http
GET /v1/oauth2/user
Authorization: Bearer ACCESS_TOKEN
```

Request cũng yêu cầu `client_secret`. EzyLogin kiểm tra client secret, trích xuất access token từ header `Authorization`, xác thực token thuộc client tương ứng, sau đó trả về thông tin người dùng theo các scope mà client được cấp.

# Các view

| View | Method | Mục đích |
|---|---:|---|
| /oauth2/auth | GET | Điểm bắt đầu luồng authorization code. Kiểm tra client và cấp code hoặc chuyển tới trang phê duyệt. |
| /oauth2/auth/approve | GET | Hiển thị trang phê duyệt quyền truy cập OAuth 2.0. |
| /oauth2/auth/approve | POST | Xử lý khi người dùng approve, sau đó cấp authorization code. |
| /oauth2/login | GET | Redirect người dùng tới URL đăng nhập OAuth 2.0 của provider bên ngoài nếu có `providerName`. |
| /oauth20-client-ids | GET | Trang quản trị danh sách OAuth 2.0 client. |
| /oauth20-client-ids/add | GET | Trang thêm OAuth 2.0 client. |
| /oauth20-client-ids/{id} | GET | Trang chi tiết OAuth 2.0 client. |
| /oauth20-client-ids/{id}/edit | GET | Trang chỉnh sửa OAuth 2.0 client. |
| /settings/oauth20 | GET | Trang cấu hình OAuth 2.0 provider bên ngoài. |

# Các API

| API | Method | Mục đích |
|---|---:|---|
| /v1/oauth2/token | POST | Đổi authorization code hoặc refresh token lấy access token. |
| /v1/oauth2/user | GET | Lấy thông tin người dùng bằng Bearer access token. |
| /ezylogin/api/v1/{providerName}/oauth20-url | GET | Lấy URL đăng nhập OAuth 2.0 theo provider. |
| /api/v1/oauth20-client-ids | GET | Lấy danh sách OAuth 2.0 client có phân trang và bộ lọc. |
| /api/v1/oauth20-client-ids/add | POST | Tạo OAuth 2.0 client. |
| /api/v1/oauth20-client-ids/{id} | PUT | Cập nhật OAuth 2.0 client. |
| /api/v1/oauth20-client-ids/{id} | DELETE | Xóa OAuth 2.0 client và redirect URI liên quan. |
| /api/v1/settings/oauth20/save | PUT | Lưu cấu hình OAuth 2.0 provider bên ngoài. |

# Điểm cần lưu ý

EzyLogin kiểm soát chặt các bước quan trọng của OAuth 2.0: client phải hợp lệ, `client_secret` phải đúng khi đổi token, `redirect_uri` phải nằm trong danh sách đã đăng ký, `scope` phải được client cho phép, và token phải thuộc đúng client khi dùng để lấy thông tin người dùng. Luồng hiện tại tập trung vào `authorization_code` và `refresh_token`, với access token kiểu Bearer.