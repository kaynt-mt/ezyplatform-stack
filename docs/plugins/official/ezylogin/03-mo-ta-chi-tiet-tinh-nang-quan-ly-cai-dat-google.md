<!--
Mirrored from official marketplace documentation.
Source: https://ezyplatform.com/market/items/ezylogin/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-cai-dat-google
API: https://ezyplatform.com/api/v1/projects/ezylogin/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-cai-dat-google/markdown?lang=vi
Plugin: ezylogin | Fetched: 2026-11-30 | Lang: vi
Do not edit by hand — rerun target/mirror_official_docs.py to refresh.
-->

#Tổng quan về tính năng
Tính năng Cài đặt Google cho phép tích hợp phương thức đăng nhập bằng tài khoản Google vào hệ thống. Điều này giúp người dùng đăng nhập nhanh chóng mà không cần tạo tài khoản thủ công, đồng thời tăng trải nghiệm người dùng và mức độ bảo mật.

#Các trường thông tin chính
![Screenshot 2025-05-16 220847.png](/api/v1/media/481338575a1c111dc61e8b903f4be740e577deff8da8c45d427e457203585cd9.png)
- Tên hiển thị: Tên của nhà cung cấp hiển thị trên nút đăng nhập (mặc định là "google").
- Biểu tượng nút bấm: Đường dẫn tới icon SVG cho nút đăng nhập bằng Google.
- Client ID: Mã định danh ứng dụng đăng ký với Google Developer Console.
- Client Secret: Mã bảo mật tương ứng với Client ID. Dùng để xác thực khi kết nối API Google.
- Đường dẫn chuyển hướng (redirect_uri): Đường dẫn mà Google sẽ chuyển hướng về sau khi người dùng xác thực. Thường có dạng`/ezylogin/callback/google`.
- Đường dẫn xác thực: (Tùy chọn) Đường dẫn để gọi API xác thực, nếu hệ thống yêu cầu riêng.
- Đường dẫn lấy token: API endpoint dùng để lấy access token từ Google `(https://accounts.google.com/o/oauth2/token)`.
- Cho phép: Tick chọn để kích hoạt/cho phép sử dụng tính năng đăng nhập bằng Google.

#Hướng dẫn sử dụng
Bước 1: Tạo ứng dụng Google OAuth

- Truy cập Google Cloud Console

- Tạo OAuth 2.0 Client ID

- Cung cấp redirect_uri đúng với hệ thống (ví dụ: `https://yourdomain.com/ezylogin/callback/google`)

Bước 2: Cấu hình trong EzyPlatform

- Truy cập EzyLogin > Cài đặt Google

- Nhập đầy đủ các trường: Client ID, Client Secret, redirect URI, token URL

- Tải lên icon SVG nếu muốn tùy chỉnh giao diện

- Tick Cho phép để kích hoạt chức năng

Bước 3: Lưu cấu hình

- Nhấn Lưu để hoàn tất thiết lập

#Lợi ích chính

- Đăng nhập nhanh: Giảm số bước người dùng phải thực hiện khi tạo tài khoản mới.

- Bảo mật cao: Sử dụng xác thực OAuth 2.0 từ Google.

- Tăng chuyển đổi: Người dùng dễ quyết định đăng nhập khi không phải nhớ thêm mật khẩu.