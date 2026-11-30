<!--
Mirrored from official marketplace documentation.
Source: https://ezyplatform.com/market/items/ezypayment/docs/vnpay-integration
API: https://ezyplatform.com/api/v1/projects/ezypayment/docs/vnpay-integration/markdown?lang=vi
Plugin: ezypayment | Fetched: 2026-11-30 | Lang: vi
Do not edit by hand — rerun target/mirror_official_docs.py to refresh.
-->

# Tích hợp VNPay

Để có thể tích hợp VNPay bạn sẽ cần thực hiện trước một số bước sau:

Tạo loại tiền VNĐ bằng cách truy cập vào admin và lựa chọn menu `E-Commerce &gt; Currencies`, nhấn nút tạo và sau đó điền các thông tin như sau:

![Screenshot 2024-03-08 at 09.52.19.png](/api/v1/media/8a0d6d4fb721172d6787e857e8a9d2478b1a1f74676dc0cb04c1024861805917.png)

# Môi trường sandbox

Để có thể tích hợp môi trường sandbox bạn sẽ cần tạo một ngân hàng có tên NCB bằng cách truy cập vào admin và tìm đến menu `E-Commerce &gt; Banks`, nhấn nút tạo, sau đó điền các thông tin như sau:

![Screenshot 2024-03-08 at 09.48.33.png](/api/v1/media/7502a2706ee01b2a46059d95ff43d6c2b589bcc886647d72cca2c504aebaa00a.png)

Tích hợp môi trường sandbox tương đối đơn giản. Bạn vào giao diện admin, tìm đến menu `E-Commerce &gt; Payment Services`. Sau đó chọn thay đổi VNPay từ danh sách và điền các thông tin như sau:

1. Name: VNPay.
2. Version: 2.1.0.
3. Bank: Bạn hãy lựa chọn NCB.
4. Currency: Bạn hãy lựa chọn tiền VNĐ.
5. Service URL: Bạn hãy điền: https://sandbox.vnpayment.vn/paymentv2/vpcpay.html
6. Service API URL: Bạn hãy điền https://sandbox.vnpayment.vn/merchant_webapi
7. Callback URL: Bạn hãy để mặc định.
8. Client key: Bạn có thể là: `DEMOV210`.
9. Secret key: Bạn có tạo một chuỗi ngẫu nhiên.
10. Status: Bạn lựa chọn `Activated`.

Bạn hãy lưu lại, sau đó thử checkout một đơn hàng sẽ thấy có thêm lựa chọn thanh toán là VNPay. Hãy lựa chọn thanh toán qua VNPay sau đó sử dụng tài khoản sau để thanh toán:

```
Ngân hàng: NCB
Số thẻ: 9704198526191432198
Tên chủ thẻ:NGUYEN VAN A
Ngày phát hành:07/15
Mật khẩu OTP:123456
```

Hoặc bạn có thể lựa chọn bất kỳ tài khoản nào [tại đây](https://sandbox.vnpayment.vn/apis/vnpay-demo/).

# Môi trường thật

Tích hợp môi trường thật tương đối phức tạp, bạn sẽ cần ký hợp đồng với VNPay và tích hợp cùng với đội ngũ kỹ thuật thông qua một loạt các bước.

## Các bước để ký được hợp đồng.

1\. Đầu tiên bạn phải là một doanh nghiệp có pháp nhân.
2\. Bạn hãy để lại thông tin liên hệ [tại đây](https://vnpay.vn/lien-he). Sau đó chờ đợi nhân viên của VNPay liên lạc với bạn qua email.
3\. Nhân viên của VNPay sẽ gửi cho bạn email kèm theo `Mẫu đăng ký sử dụng dịch vụ` và `Hợp đồng sử dụng dịch vụ`. Bạn sẽ cần điền cả hai mẫu này, ký, đóng dấu và gửi cho họ. Lưu ý rằng ở bước này VNPay yêu cầu rất nhiều thứ để xác minh doanh nghiệp của bạn, từ chụp ảnh, quay phim văn phòng, giấy phép đăng ký kinh doanh, chứng minh sở hữu tên miền ... Bạn nên đưa hết các tập tin vào một nơi ví dụ một folder google driver và chia sẻ cho họ. Ngoài ra website của bạn cũng phải mặc định thanh toán là tiền VNĐ, hiển thị đầy đủ thông tin doanh nghiệp như địa chỉ, mã số thuế tại chân website thì mới được chấp nhận.
4\. Sau khi ký được hợp đồng thì nhân viên của VNPay sẽ gửi cho bạn một email về thông tin môi trường sandbox và khởi tạo một nhóm chat Skype, bạn hãy tham gia vào nhóm này để bắt đầu đến bước tích hợp kỹ thuật.

## Các bước tích hợp kỹ thuật

1\. Bạn sẽ cần triển khai ezyplatform lên một server nào đó, có tên miền và kết nối https, giả sử là `example.com`.
2\. Sau khi nhận được thông tin về môi trường sandbox được gửi qua email bạn hãy tìm đến menu `E-Commerce &gt; Payment Services` của `example.com`. Sau đó chọn thay đổi VNPay từ danh sách và điền các thông tin như sau:

1. Name: VNPay.
2. Version: 2.1.0.
3. Bank: Bạn hãy lựa chọn NCB.
4. Currency: Bạn hãy lựa chọn tiền VNĐ.
5. Service URL: Bạn hãy điền: https://sandbox.vnpayment.vn/paymentv2/vpcpay.html
6. Service API URL: Bạn hãy điền https://sandbox.vnpayment.vn/merchant_webapi
7. Callback URL: Bạn hãy để mặc định.
8. Client key: Là mã định danh `vnp_TmnCode` bạn nhận được trong email.
9. Secret key: Là mã bảo mật `secretKey` bạn nhận được trong email.
10. Status: Bạn lựa chọn `Activated`.

Hãy lưu lại.

3\. Bây giờ hãy đăng nhập vào url: [https://sandbox.vnpayment.vn/vnpaygw-sit-testing/order/instruction](https://sandbox.vnpayment.vn/vnpaygw-sit-testing/order/instruction). Sử dụng tên đăng nhập và mật khẩu bạn nhận được trong email thông tin môi trường sandbox.
4\. Hay truy cập vào phần cấu hình IPN url [https://sandbox.vnpayment.vn/vnpaygw-sit-testing/ipn](https://sandbox.vnpayment.vn/vnpaygw-sit-testing/ipn). Giả sử tên miền của bạn là example.com thì hãy điền giá trị của IPN là: `https://example.com/payment/verify/VNPAY` và lưu lại.
5\. Kiểm thử, bước này cực kỳ khó hiểu nên bạn hãy tập trung nhé, hãy đọc thật kỹ [hướng dẫn này](https://sandbox.vnpayment.vn/vnpaygw-sit-testing/order/instruction) trước khi bắt đầu và hãy ghi nhớ thật kỹ.

- Bạn phải thực hiện tạo mới 2 giao dịch tới bước OTP thì dừng lại. Để có dữ liệu tạo case test.
- Bạn phải test đến khi nào tất cả các test thành công thì mới được.
- Bạn hãy ghi nhớ order Id và thời gian nhấn nút test để lúc nghiệm thu có thể xem logs tại nginx và điền vào biên bản nghiệm thu.

6\. Sau khi kiểm thử xong hãy thông báo cho đội kỹ thuật của VNPay trong nhóm Skype.
7\. Đội ngũ kỹ thuật của VNPay sẽ kiểm tra, nếu không có vấn đề gì họ sẽ gửi cho bạn các IP và yêu cầu bạn thêm vào white list, các IP có thể là:

Môi trường sandbox: `113\.160\.92\.202`.
Môi trường production:

```
113\.52\.45\.78
116\.97\.245\.130
42\.118\.107\.252
113\.20\.97\.250
203\.171\.19\.146
103\.220\.87\.4
103\.220\.86\.4
```

8\. Bạn sẽ cần cài [EzyDefence](https://ezyplatform.com/market/items/ezydefence), kích hoạt, khởi động lại và sau đó di chuyển đến menu `EzyDefence &gt; Whitelist` và bổ sung thêm môt bản ghi chứa tất cả các IP ở trên thế này:

![Screenshot 2024-03-08 at 11.08.25.png](/api/v1/media/f1505951f6b22bcf11e7e904d059549e2f1af8cf4905ee8851bc699faa9e944c.png)

9\. Quay trở lại nhóm skype và thông báo cho đội ngũ kỹ thuật của VNPay để họ xác nhận rằng các IP ngoài whitelist không thể gọi được API.
10\. Nếu không có vấn đề gì họ sẽ gửi cho bạn một biên bản nghiệm thu, hãy điền các thông tin cần thiết, ký, đóng dấu và gửi cho họ.
11\. Sau khi nhận được biên bản nghiệm thu, họ sẽ gửi cho bạn một email khác có chứa thông tin của môi trường thật.
12\. Bạn sẽ cần tạo một ngân hàng có tên VNPAYQR bằng cách truy cập vào admin và tìm đến menu `E-Commerce &gt; Banks`, nhấn nút tạo, sau đó điền các thông tin như sau:

![Screenshot 2024-03-08 at 11.18.15.png](/api/v1/media/39a94effd4c8efca1c6447b3581c70ba155c497401ddcb2902b8e2c20029a223.png)

Hãy lưu ý để trạng thái là `Archived` để tránh hiển thị ngân hàng ra giao diện website cho người dùng cuối.

13\. Cập nhật lại thông tin của cài đặt VNPay bằng cách quay lại menu `E-Commerce &gt; Payment Services` của `example.com`. Sau đó chọn thay đổi VNPay từ danh sách và điền các thông tin như sau:

1. Name: VNPay.
2. Version: 2.1.0.
3. Bank: Bạn hãy lựa chọn VNPAYQR.
4. Currency: Bạn hãy lựa chọn tiền VNĐ.
5. Service URL: Bạn hãy điền: https://pay.vnpay.vn/vpcpay.html
6. Service API URL: Bạn hãy điền https://pay.vnpay.vn/merchant_webapi
7. Callback URL: Bạn hãy để mặc định.
8. Client key: Là mã định danh `vnp_TmnCode` bạn nhận được trong email môi trường thật.
9. Secret key: Là mã bảo mật `secretKey` bạn nhận được trong email môi trường thật.
10. Status: Bạn lựa chọn `Activated`.

14\. Hãy thử kiểm tra lại bằng cách tạo một giao dịch thật với một số tiền nhỏ.

Chúc mừng bạn đã tích hợp thành công VNPay!