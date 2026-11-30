<!--
Mirrored from official marketplace documentation.
Source: https://ezyplatform.com/market/items/ezypayment/docs/tich-hop-pay2s
API: https://ezyplatform.com/api/v1/projects/ezypayment/docs/tich-hop-pay2s/markdown?lang=vi
Plugin: ezypayment | Fetched: 2026-11-30 | Lang: vi
Do not edit by hand — rerun target/mirror_official_docs.py to refresh.
-->

# Pay2S là gì?

Pay2S – Giải pháp thanh toán tự động và quản lý dòng tiền cho doanh nghiệp

- Hỗ trợ tạo mã QR thanh toán chính xác, tiện lợi.
- Nhận thông báo giao dịch tức thời qua Telegram, Zalo, SMS, Lark…
- Theo dõi và đối soát dòng tiền dễ dàng theo từng kênh bán hàng.
- Tích hợp API ngân hàng, hỗ trợ thanh toán tự động qua Open Banking.
- Phù hợp cho doanh nghiệp có nhu cầu xử lý nhiều giao dịch chuyển khoản.

Chi tiết hơn bạn có thể tham khảo tại trang chủ của [Pay2S](https://pay2s.vn/).

Với EzyPlatform Payment, bạn có thể chỉ mất vài phút là đã có thể tích hợp xong Pay2S.

# Tạo tài khoản Pay2S

Bạn có thể đăng ký tài khoản Pay2S [tại đây](https://pay2s.vn/client/signup). Sau khi đăng ký xong tài khoản, bạn có thể [lựa chọn 1 gói](https://pay2s.vn/client/plans) phù hợp, ví dụ gói thấp nhất là basic:

![Screenshot 2025-06-05 at 15.52.43.png](/api/v1/media/c3365348536ef3fb873df959d508410fa893f1b3125f3596329e71c2555f488a.png)

Tiếp theo bạn sẽ cần [liên kết đến một tài khoản ngân hàng](https://pay2s.vn/client/banks). Sau khi liên kết tài khoản ngân hàng xong, bạn sẽ cần [thêm mới một webhook](https://pay2s.vn/client/add-webhook).

![Screenshot 2025-06-05 at 15.56.12.png](/api/v1/media/4aca4ddc9a9e2325eef171e14fda24c22d80b9dd409a2c38415fd59074257d8f.png)

Bạn có thể chọn `sự kiện` là nhận tiền và `webhook endpoint` là url được ghép bới `https://[tên miền của bạn]/payment/verify/PAY2S`, ví dụ tên miền của tôi là `tvd12.com` thì `webhook endpoint` sẽ là `https://domain-cua-ban.com/payment/verify/PAY2S`.

Sau khi tạo webhook xong, bạn có thể truy cập vào [danh sách webhooks](https://pay2s.vn/client/webhooks), nhấn vào biểu tượng chiếc chìa khoá tại dòng webhook vừa thêm để lấy khoá bí mật.

![Screenshot 2025-06-05 at 15.59.52.png](/api/v1/media/48b30ad4e20f68d891d89d6ac448d470ec6bbbf8e5a00b54eb47ece97113d9d5.png)

Hãy lưu khoá bí mật này lại.

# Cài đặt Pay2S tại admin

1. Bạn sẽ cần triển khai ezyplatform trên một máy chủ có tên miền và sử dụng https.
2. Trong giao diện admin bạn sẽ tìm đến menu `E-Commerce > Payment Services` chọn thay đổi Pay2S và điền các thông tin như sau:

1. Name: Pay2S.
2. Version: 1.0.0.
3. Bank: Bạn hãy lựa chọn một trong những ngân hàng có liên kết với Pay2S.
4. Currency: Bạn hãy lựa chọn tiền VNĐ.
5. Service URL: Bạn hãy điền: https://pay2s.vn/
6. Service API URL: Bạn hãy điền https://pay2s.vn/
7. Callback URL: Bạn hãy để mặc định.
8. Client key: Bạn hãy tạo ngẫu nhiên.
9. Secret key: Chính là khoá bí mật bạn đã lấy từ Pay2S
10. Status: Bạn lựa chọn Archived.

![Screenshot 2025-06-05 at 16.05.38.png](/api/v1/media/8cb30aa4dbc85491857453008c9f9f3e23812eaf529a4d83ddd943bc7e87bb23.png)

Vậy là xong, khi người dùng thanh toán dịch vụ với QR code do bạn tạo tới tài khoản ngân hàng mà bạn đã liên kết với Pay2S thì EzyPlatform EzyPayment sẽ giúp bạn tự động cập nhật trạng thái đơn hàng và công nợ của khách.