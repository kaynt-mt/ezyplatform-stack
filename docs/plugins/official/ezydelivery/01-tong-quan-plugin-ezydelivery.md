<!--
Mirrored from official marketplace documentation.
Source: https://ezyplatform.com/market/items/ezydelivery/docs/tong-quan-plugin-ezydelivery
API: https://ezyplatform.com/api/v1/projects/ezydelivery/docs/tong-quan-plugin-ezydelivery/markdown?lang=vi
Plugin: ezydelivery | Fetched: 2026-11-30 | Lang: vi
Do not edit by hand — rerun target/mirror_official_docs.py to refresh.
-->

# Các tính năng
EzyDelivery là một plugin chuyên dụng cho quản lý vận chuyển, được phát triển bởi Young Monkeys và tích hợp sâu vào EzyPlatform, giúp doanh nghiệp tối ưu hóa quy trình giao nhận hàng hóa một cách hiệu quả. Đây cũng sẽ là công cụ hỗ trợ của hầu hết các dự án cần đến hoạt động vận chuyển. Với giao diện quản trị trực quan, EzyDelivery mang đến đầy đủ các tính năng cần thiết như: quét mã đơn, khai báo mã đơn, phân chia mã đơn, quản lý phương tiện, tạo bao hàng, tra cứu vận đơn cùng hàng loạt chức năng mở rộng khác liên quan đến phát hàng và xử lý đơn từ chối. Tất cả được cung cấp dưới dạng một giải pháp miễn phí nhưng vô cùng mạnh mẽ, hỗ trợ doanh nghiệp theo dõi và điều hành hoạt động vận chuyển của mình từ lúc tạo mã đơn cho đến khi hàng được giao tận tay khách hàng, đảm bảo minh bạch và tăng tốc độ xử lý trong mọi khâu bạn đã có thể cài đặt thành công và cung cấp cho bạn hàng trăm tính năng lớn nhỏ, ví dụ như các tính năng như sau:

1.Xác định hoặc cập nhật trạng thái nhanh chóng bằng mã QR của đơn hàng.
2.Khai báo các đơn hàng vào hệ thống bằng cách nhập thủ công hoặc thông qua file dữ liệu.
3.Quản lý danh sách các vận đơn bị từ chối (do lỗi địa chỉ, khách không nhận, hoặc lý do khác).
4.Quản lý phương tiện vận chuyển (xe tải, xe máy, container, v.v.) trong quá trình giao nhận hàng.
5.Xác định hoặc cập nhật trạng thái nhanh chóng bằng mã QR của bao hàng .
6.Phân loại và phân chia các mã đơn hàng đến từng kho, từng tuyến giao, hoặc từng nhân viên giao hàng.
7.Quản lý quá trình giao hàng đến tay khách nhận.
8.Tìm kiếm và kiểm tra thông tin chi tiết của một hoặc nhiều vận đơn trong hệ thống.
9.Quản lý những đơn hàng đã tạo mã nhưng chưa rõ hoặc chưa cập nhật thông tin khách nhận.
10.Quản lý tài khoản và phân quyền người dùng trong hệ thống.
11.Thiết lập và quản lý các loại hình dịch vụ (giao nhanh, giao tiết kiệm, giao quốc tế, v.v.) mà hệ thống hỗ trợ.
12.Tùy chỉnh các cấu hình hệ thống liên quan đến quy trình vận chuyển.
13.Quản lý, phân quyền và theo dõi hiệu quả hoạt động giao nhận hàng hóa.
14.Quản lý trọng lượng, số lượng đơn, nơi đi và nơi đến của bao hàng.

# Giao diện hiển thị các tính năng
Bạn có thể xem danh sách menu cho các tính năng này trong giao diện quản trị:

![giao diện các tính năng nhỏ.png](/api/v1/media/5ff3df040fdd6d2e441eaffc0d7e2f8a8243ed621778fb36cd6de6c82a0bc035.png)
![giao diện quét mã đơn.png](/api/v1/media/db967e59b6c714e19e960b623edf91f2db587510945df2fa369731fb388242df.png)
![giao diện khai báo mã đơn.png](/api/v1/media/79c1625099cb4b36525b0ce7126bb6580235d9f92e7078ddefe9d5dc5af3580d.png)
![giao diện mã đơn bị từ chối.png](/api/v1/media/7f6512ef345f0e34e0a74ef489976cc8d28bdfc0d6bb97a1d76335967974ca09.png)
![giao diện các bao hàng.png](/api/v1/media/f91b76f909ec3597c3d0eff14cb5e91bf6029003098ffe075b03e6da96f2a0b1.png)
![giao diện các phương tiện.png](/api/v1/media/ea6e29d5517cb4322e1d43c8b4f80338e6ea9d7156009df095e4a76b63b30234.png)
![giao diện quét mã bao hàng.png](/api/v1/media/e4a7c04ce863bff9bd5fa5b55f45d4bdd878c179fd47c8bb1c324570cf7d73d5.png)
![giao diện phân chia mã đơn.png](/api/v1/media/80040319cc9687203030cbab78b7bac0ce7d12e119a88837bf02092ae4608550.png)
![giao diện quản lý người dùng.png](/api/v1/media/53700beef088ccf90e6f3398cd806ce75196ba225b469c03fdba2c771dec490a.png)
![giao diện các phần hàng.png](/api/v1/media/bc64fc2740b184f9147523752c31b0e5d5482a8f024a9bf5adca7bc88fbd25c5.png)
![giao diện tra cứu mã vận đơn.png](/api/v1/media/5ae073b156ab2dd55f83c8205f6c4f42d0a4b7321f4a5b2e20330f6a560758d7.png)
![giao diện các đơn chưa xác định.png](/api/v1/media/b877f72a73ffa6275de19991500bb648eaaee7e3767c7e598876dc71d4701410.png)
![giao diện quản lý các dv vc.png](/api/v1/media/1e3a745479b3b9b9d1458cccf130864909eb6866f840f576e2aeff748992bae1.png)
![giao diện cài đặt (2).png](/api/v1/media/761ce794ed5d0fa98c45142ac1a1e7312f146703b883a124d519524e21e63606.png)
![giao diện cài đặt 2.png](/api/v1/media/2183dce1e13f1ff6b69cbf42994b8b3cf1fa106e69b46748ca79c019febed81e.png)
![giao diện các đại lý.png](/api/v1/media/3d280a7834c3033b4ba13d5961b306d357b55e8eea49797bf5a765cfcfea86a8.png)