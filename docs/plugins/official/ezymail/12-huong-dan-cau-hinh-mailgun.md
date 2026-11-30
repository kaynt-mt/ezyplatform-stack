<!--
Mirrored from official marketplace documentation.
Source: https://ezyplatform.com/market/items/ezymail/docs/huong-dan-cau-hinh-mailgun
API: https://ezyplatform.com/api/v1/projects/ezymail/docs/huong-dan-cau-hinh-mailgun/markdown?lang=vi
Plugin: ezymail | Fetched: 2026-11-30 | Lang: vi
Do not edit by hand — rerun target/mirror_official_docs.py to refresh.
-->

#Giới thiệu 
Trong bất kỳ website nào, đặc biệt là website bán hàng, email không chỉ là công cụ thông báo mà còn là một phần quan trọng trong trải nghiệm khách hàng. Từ việc xác nhận đơn hàng, khôi phục mật khẩu đến các thông báo chăm sóc sau mua, tất cả đều cần một hệ thống gửi email ổn định và đáng tin cậy.

Tuy nhiên, nếu sử dụng các dịch vụ email thông thường như Gmail, bạn sẽ dễ gặp phải các vấn đề như giới hạn số lượng gửi, tỷ lệ vào spam cao hoặc thiếu khả năng mở rộng khi hệ thống phát triển.

Chính vì vậy, các doanh nghiệp thường lựa chọn những dịch vụ chuyên dụng như **Mailgun** để đảm bảo email được gửi nhanh, ổn định và có khả năng kiểm soát tốt hơn. Trong bài viết này, bạn sẽ được hướng dẫn chi tiết từng bước để cấu hình Mailgun và tích hợp vào website một cách hiệu quả.
#Mailgun là gì?
Mailgun là dịch vụ gửi email (SMTP/API) chuyên dùng cho:

- Gửi email giao dịch (OTP, reset password)
- Gửi email marketing
- Tự động hóa email từ hệ thống
#Tạo tài khoản Mailgun
![1.png](/api/v1/media/2d4f7c90f732f25fed4bbcb930ce318ca13d6d3d4feb5233bd3693d912bdf220.png)
![2.png](/api/v1/media/4724150c355a5a8fb7f3fa06b8184076ac9093a6d7e3fbe39ac34082342f9781.png)
- Truy cập vào đường link [Mailgun](https://signup.mailgun.com/new/signup)
- Đăng ký tài khoản
- Xác minh email + thông tin cơ bản
👉 Sau khi đăng nhập, bạn sẽ vào Dashboard

#Thêm Domain gửi email
![3.png](/api/v1/media/bf69cc950a82745d93de00aa11c0ae4e882cbf3e484057de0bf21a570e5e2e39.png)
![4.png](/api/v1/media/e8e48edae306ca863a97eb15a2d86ec355f39970e3167fd11654049e59c8e202.png)

Truy cập:
***Sending → Domains → Add New Domain***
Khuyến nghị:

👉 Nên dùng subdomain riêng:

mail.yourdomain.com

Ví dụ:

mail.fashion.ezyplatform.com
#Cấu hình DNS (BẮT BUỘC)
![6.png](/api/v1/media/3bd3790149b2acfcf852f9899d863bf71ad84fe28d478424e933c429a9d51d90.png)
Sau khi tạo domain, Mailgun sẽ cung cấp các bản ghi DNS.

Bạn cần thêm các record sau:
🔹 1. TXT (SPF)
- Name: mail.yourdomain.com
- Value: v=spf1 include:mailgun.org ~all

👉 Giúp xác thực server gửi email

🔹 2. TXT (DKIM)
- Name: mx._domainkey.mail.yourdomain.com
- Value: (chuỗi dài Mailgun cung cấp)

👉 Giúp email không bị spam

🔹 3. MX Records
- Name: mail.yourdomain.com
- Value: mxa.mailgun.org (priority 10)
- Value: mxb.mailgun.org (priority 10)

👉 Dùng cho nhận email (optional)

🔹 4. CNAME (Tracking)
- Name: email.mail.yourdomain.com
- Value: mailgun.org

👉 Dùng tracking open/click

📌 Lưu ý quan trọng
- Thêm DNS tại nơi quản lý domain (Cloudflare, GoDaddy, VPS…)
- Nếu dùng Cloudflare → để DNS Only (màu xám)
- Không bật Proxy (màu cam)
⏳ Sau khi thêm DNS
- Chờ 5–30 phút (có thể lâu hơn)
- Quay lại Mailgun → bấm:
- Check status

👉 Khi thành công: **Verified ✅**
#Lấy thông tin API keys

![12.png](/api/v1/media/e693cbd37ef4847703aab2771ee34a21033b420727ff9d02ca0ed9f456bcadc4.png)
![13.png](/api/v1/media/c906ced58bf3e1c27a4f9838a844af875f5db1f3fd73fc3d2a32b991f8da08dd.png)
***Send → Domain → Domain setting → Sending keys***
Copy key dạng: "key-xxxxxxxxxxxxxxxxxxxx"

📌 Nếu bạn KHÔNG thấy key

👉 Có 2 trường hợp:

❌ Đang ở sandbox domain

(ảnh của bạn đang là sandbox)

👉 Vẫn dùng được nhưng:

- Bị giới hạn
- Chỉ gửi được email whitelist
❌ Chưa tạo key

👉 Bấm: Create API Key

#Cấu hình Mailgun vào website
📍 Với EzyPlatform
![11.png](/api/v1/media/c9ed0cd2b54e18bb55efd3a4fbc8c081a9176209a7411a7ea566ce44de299e2d.png)
![14.png](/api/v1/media/18b5f4cc1a3479b28b50ce71454c030ad50d88a247de8162c0f8adc26501b5e3.png)
Truy cập:

***Admin → EzyMail → Cài đặt → Mailgun***
🔧 Nhập cấu hình:
- Tên domain mẫu được tạo sẵn của Mailgun
- Mã API key 
#Test gửi email

Sau khi cấu hình:

👉 Test các chức năng:

- Đăng ký tài khoản
- Quên mật khẩu
- Đặt hàng