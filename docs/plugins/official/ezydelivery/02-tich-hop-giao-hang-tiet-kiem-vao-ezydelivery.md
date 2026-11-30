<!--
Mirrored from official marketplace documentation.
Source: https://ezyplatform.com/market/items/ezydelivery/docs/tich-hop-giao-hang-tiet-kiem-vao-ezydelivery
API: https://ezyplatform.com/api/v1/projects/ezydelivery/docs/tich-hop-giao-hang-tiet-kiem-vao-ezydelivery/markdown?lang=vi
Plugin: ezydelivery | Fetched: 2026-11-30 | Lang: vi
Do not edit by hand — rerun target/mirror_official_docs.py to refresh.
-->

# Tạo tài khoản

Để tích hợp được với API của giao hàng tiết kiệm, trước tiên bạn cần [tạo một tài khoản](https://giaohangtietkiem.vn/).

# Khởi chạy trình tạo đơn vận chuyển

Các đơn hàng khi được tạo sẽ phải trải qua một quá trình nặng nề để có thể phân tách được thành các đơn vận chuyển, chính vì vậy mà chúng tôi đã khởi tạo một tiến trình ở admin. Bạn sẽ cần truy cập vào menu `E-Commerce &gt; Settings` sau đó nhấn start hoặc restart `Delivery Order Creator`.

# Tích hợp sandbox

Để tích hợp sandbox bạn sẽ cần API của môi trường sandbox, bạn có thể tạo tài khoản sandbox [ở đây](https://khachhang-staging.ghtklab.com/web/dang-ky) và sau đó lấy API Key. Nếu bạn không thể tạo được tài khoản sandbox, hãy chat liên hệ với GHTK để nhận được sự hỗ trợ kịp thời.

Sau khi có được API Key, hãy truy cập vào admin, menu `EzyDelivery &gt; Delivery Services` và chọn thay đổi GHTK, sau đó điền các thông tin như sau:

Code: GHTK
Name: GHTK
Version: 1.5
Delivery Fee Currency: VNĐ
Minimum Delivery Fee: Tùy theo cài đặt của bạn, ví dụ: 0 hoặc 300000
Logo: Bỏ qua
Banner: Bỏ qua
Service URL: https://khachhang-staging.ghtklab.com/
Service API URL: https://services-staging.ghtklab.com
Callback URL: Để mặc định
Client Key: Tạo ngẫu nhiên
Secret Key: Là API Key
Status: Activated

Sau khi cập nhật thông tin cài đặt, bạn có thể trở lại gia