<!--
Mirrored from official marketplace documentation.
Source: https://ezyplatform.com/market/items/ezylogin/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-cai-dat-oauth20-khac
API: https://ezyplatform.com/api/v1/projects/ezylogin/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-cai-dat-oauth20-khac/markdown?lang=vi
Plugin: ezylogin | Fetched: 2026-11-30 | Lang: vi
Do not edit by hand — rerun target/mirror_official_docs.py to refresh.
-->

#Tổng quan về tính năng
Tính năng Cài đặt OAuth2.0 khác cho phép tích hợp hệ thống đăng nhập qua bên thứ ba bất kỳ (ngoài Google và Facebook) sử dụng chuẩn OAuth 2.0, như: Zalo, GitHub, Microsoft, LinkedIn, hoặc hệ thống SSO nội bộ. Đây là công cụ mở rộng giúp tùy biến linh hoạt theo nhu cầu của doanh nghiệp.

#Các trường thông tin chính
![Screenshot 2025-05-16 220913.png](/api/v1/media/afd96c4e5f27b5e8e817f90fea40505e2d7951a43871151442902d8495caa686.png)
- Tên nhà cung cấp: Chọn tên hoặc định danh dịch vụ đăng nhập (có thể là Zalo, LinkedIn, GitHub...).
- Tên hiển thị: Tên sẽ hiển thị trên nút đăng nhập.
- Biểu tượng nút bấm: Đường dẫn tới SVG icon đại diện nhà cung cấp.
- Client ID: Mã định danh ứng dụng do nhà cung cấp cấp phát.
- Client Secret: Mã bảo mật dùng để xác thực ứng dụng.
- Đường dẫn chuyển hướng (redirect_uri): URL callback hệ thống sẽ nhận dữ liệu sau khi người dùng xác thực thành công.
- Đường dẫn xác thực: API URL xác thực người dùng (authorization endpoint).
- Đường dẫn lấy token: API URL lấy access token từ nhà cung cấp.
- Cho phép: Tick để kích hoạt sử dụng nhà cung cấp này trong hệ thống đăng nhập.

#Hướng dẫn sử dụng

**Bước 1: Đăng ký ứng dụng trên nhà cung cấp OAuth2.0**

- Ví dụ: Zalo, LinkedIn, Microsoft, GitHub...

- Khai báo đầy đủ redirect URI giống với đường dẫn callback trong hệ thống

**Bước 2: Cấu hình trên EzyPlatform**

Vào EzyLogin > Cài đặt OAuth2.0 khác

Nhập:

- Tên hiển thị

- Client ID & Secret

- Các endpoint: xác thực, token, callback

- Biểu tượng SVG (nếu có)

Tick Cho phép

**Bước 3: Lưu cấu hình**

- Nhấn Lưu để hoàn tất và kích hoạt nhà cung cấp mới

#Lợi ích chính

- Linh hoạt cao: Kết nối với mọi hệ thống hỗ trợ OAuth2.0 mà không giới hạn nhà cung cấp.

- Tùy biến theo doanh nghiệp: Hỗ trợ tích hợp SSO, cổng nội bộ hoặc mạng xã hội địa phương (Zalo, KakaoTalk…).

- Mở rộng hệ sinh thái: Tăng khả năng tiếp cận người dùng và tối ưu hóa trải nghiệm.