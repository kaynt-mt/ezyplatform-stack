<!--
Mirrored from official marketplace documentation.
Source: https://ezyplatform.com/market/items/ezypayment/docs/paypal-integration
API: https://ezyplatform.com/api/v1/projects/ezypayment/docs/paypal-integration/markdown?lang=vi
Plugin: ezypayment | Fetched: 2026-11-30 | Lang: vi
Do not edit by hand — rerun target/mirror_official_docs.py to refresh.
-->

# Chuẩn bị

Bạn sẽ cần đăng ký tài khoản với Paypal [tại đây](https://www.paypal.com/).

# Tích hợp sandbox

Đầu tiên bạn sẽ cần tạo API Credential theo các bước sau:

1. Truy cập vào: https://developer.paypal.com/home
2. Nhấn vào nút Get API Credentials, sau đó bạn sẽ di chuyển đến trang https://developer.paypal.com/dashboard/

![Screenshot 2024-03-14 at 11.23.36.png](/api/v1/media/99400970b379d40e713c1eba664154dab2c162fbc5d3ba5de997ce548b7091ac.png)

3. Chọn chế độ là sandbox ở phía đầu bên phải.

![Screenshot 2024-03-14 at 11.23.59.png](/api/v1/media/46b7c1df8ec6a0411a385999ea034fbadeee16782f4cdf2d2da77996d608f2c8.png)

4. Kéo xuống một chút bạn sẽ thấy các menu, trong đó có một menu có tên [API credentials](https://developer.paypal.com/dashboard/applications/sandbox), bạn hãy nhấn vào đó.

![Screenshot 2024-03-14 at 11.25.54.png](/api/v1/media/6162ef9ed786fd5dd9498eda608d5c11b2ab719e290f57d0019842078f40134f.png)

5. Bây giờ bạn sẽ di chuyển đến màn hình https://developer.paypal.com/dashboard/applications/sandbox
6. Ở đây bạn sẽ thấy thông tin về `Client ID` và `Secret`, hãy sao chép 2 thông tin này ra một chỗ nào đó.

Tiếp theo hãy trở lại với ezyplatform. Trong giao diện admin bạn sẽ tìm đến menu `E-Commerce &gt; Payment Services` chọn thay đổi Sepay và điền các thông tin như sau:

1. Name: PAYPAL.
2. Version: Bạn có thể để trống.
3. Bank: Bạn có thể lựa chọn một ngân hàng bất kỳ
3. Currency: Bạn hãy lựa chọn tiền USD.
4. Service URL: Bạn hãy điền: https://sandbox.paypal.com
5. Service API URL: Bạn hãy điền https://api-m.sandbox.paypal.com
6. Callback URL: Bạn hãy để mặc định.
7. Client key: Là `Client ID` bạn vừa sao chép.
8. Secret key: Là `Secret` bạn vừa sao chép.
9. Status: Bạn lựa chọn Activated.


Sau khi cài đặt xong, từ giao diện web, bạn hãy tạo một đơn hàng và lựa chọn thanh toán qua Paypal, sau đó có sẽ có một màn hình lựa chọn các phương thức thanh toán hiện ra kiểu thế này:

![Screenshot 2024-03-14 at 11.38.36.png](/api/v1/media/191367b657afaa66b128efcbbe0aed7fbc5e28e75bf0c046815ad522fe696845.png)

Bạn hãy chọn `PayPal`. Bạn có thể lấy danh sách tài khoản sandbox [tại đây](https://developer.paypal.com/dashboard/accounts) để đăng nhập và thanh toán.

Ngoài ra bạn cũng có thể lấy thông tin các tài khoản thẻ [tại đây](https://developer.paypal.com/tools/sandbox/card-testing/) để có thể kiểm thử các trường hợp thanh toán thành công hay lỗi.

# Tích hợp môi trường thật


Đầu tiên bạn sẽ cần tạo API Credential cho môi trường thật theo các bước sau:

1. Quay trở lại https://developer.paypal.com/dashboard/applications/sandbox
3. Chọn chế độ là live ở phía đầu bên phải.
6. Sao chép `Client ID` và `Secret` ra một chỗ nào đó.

Tiếp theo hãy trở lại với ezyplatform. Trong giao diện admin bạn sẽ tìm đến menu `E-Commerce &gt; Payment Services` chọn thay đổi Sepay và điền các thông tin như sau:

1. Name: PAYPAL.
2. Version: Bạn có thể để trống.
3. Bank: Bạn có thể lựa chọn một ngân hàng bất kỳ
3. Currency: Bạn hãy lựa chọn tiền USD.
4. Service URL: Bạn hãy điền: https://paypal.com
5. Service API URL: Bạn hãy điền https://api-m.paypal.com
6. Callback URL: Bạn hãy để mặc định.
7. Client key: Là `Client ID` bạn vừa sao chép.
8. Secret key: Là `Secret` bạn vừa sao chép.
9. Status: Bạn lựa chọn Activated.

Hãy thử thanh toán một đơn hàng giá trị thấp để chắc chắn rằng bạn đã tích hợp thành công.

Chúc mừng bạn đã hoàn thành việc tích hợp thanh toán với Paypal!