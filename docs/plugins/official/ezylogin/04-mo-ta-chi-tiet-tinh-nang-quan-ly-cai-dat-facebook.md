<!--
Mirrored from official marketplace documentation.
Source: https://ezyplatform.com/market/items/ezylogin/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-cai-dat-facebook
API: https://ezyplatform.com/api/v1/projects/ezylogin/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-cai-dat-facebook/markdown?lang=vi
Plugin: ezylogin | Fetched: 2026-11-30 | Lang: vi
Do not edit by hand — rerun target/mirror_official_docs.py to refresh.
-->

#Tổng quan về tính năng
Tính năng Cài đặt Facebook cho phép tích hợp đăng nhập bằng tài khoản Facebook vào hệ thống web/app trên EzyPlatform. Việc này giúp người dùng truy cập nhanh chóng, đồng thời giảm rào cản đăng ký và cải thiện trải nghiệm sử dụng.

# Các trường thông tin chính
![Screenshot 2025-05-16 220902.png](/api/v1/media/5f078696f9db11c6803c7019d096f5c17736d15d41ef62e667fe2c60761162ff.png)
- Tên hiển thị: Nhãn hiển thị trên nút đăng nhập (ví dụ: "facebook").
- Biểu tượng nút bấm: Đường dẫn đến biểu tượng SVG cho nút đăng nhập bằng Facebook.
- Client ID: Mã định danh của ứng dụng.
- Client Secret: Mã bí mật dùng để xác thực giữa ứng dụng và API Facebook.
- Đường dẫn chuyển hướng (redirect_uri): URL tiếp nhận phản hồi từ Facebook sau khi xác thực (mặc định: `/ezylogin/callback/facebook`).
- Đường dẫn xác thực: Tùy chọn URL gọi tới API xác thực người dùng (có thể để trống nếu không dùng riêng).
- Đường dẫn lấy token: URL lấy access token từ Facebook (mặc định: `https://graph.facebook.com/v11.0/oauth/access_token`).
- Cho phép: Tick chọn để bật tính năng đăng nhập bằng Facebook trong hệ thống.

#Hướng dẫn sử dụng

**Bước 1: Cấu hình trong EzyLogin**

Truy cập menu EzyLogin > Cài đặt Facebook

Nhập:

- Client ID và Client Secret từ Facebook

- Redirect URI và Token URL đúng định dạng

Tải hoặc thay đổi biểu tượng nút bấm nếu cần

Tick Cho phép

**Bước 2: Lưu cấu hình**

- Nhấn nút Lưu để hoàn tất và kích hoạt

#Lợi ích chính

- Tiện lợi cho người dùng: Đăng nhập chỉ với một cú click, không cần nhập thông tin thủ công.

- Tăng tỉ lệ chuyển đổi: Hạn chế rào cản tạo tài khoản mới, từ đó tăng lượng người dùng thực tế.

- Tích hợp an toàn và nhanh chóng: Dựa trên chuẩn OAuth 2.0 của Meta (Facebook).