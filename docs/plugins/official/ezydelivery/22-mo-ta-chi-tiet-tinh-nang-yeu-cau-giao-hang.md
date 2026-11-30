<!--
Mirrored from official marketplace documentation.
Source: https://ezyplatform.com/market/items/ezydelivery/docs/mo-ta-chi-tiet-tinh-nang-yeu-cau-giao-hang
API: https://ezyplatform.com/api/v1/projects/ezydelivery/docs/mo-ta-chi-tiet-tinh-nang-yeu-cau-giao-hang/markdown?lang=vi
Plugin: ezydelivery | Fetched: 2026-11-30 | Lang: vi
Do not edit by hand — rerun target/mirror_official_docs.py to refresh.
-->

# Mô tả chi tiết tính năng yêu cầu giao hàng

Tính năng `Các yêu cầu giao hàng` giúp người dùng tạo, theo dõi và quản lý các yêu cầu gửi hàng hóa từ người tạo đến người nhận trong hệ thống EzyPlatform. Tính năng này đặc biệt hữu ích cho các doanh nghiệp bán lẻ, thương mại điện tử hoặc trung tâm xử lý đơn hàng có nhu cầu điều phối giao nhận nội bộ hoặc qua đối tác vận chuyển.
#Giao diện hiển thị danh sách các yêu cầu giao hàng
Giao diện bảng quản lý sẽ hiển thị danh sách tất cả các yêu cầu giao hàng đã được tạo:

-`"#"`: STT hoặc mã số định danh của yêu cầu giao hàng
-Người tạo: Tên tài khoản hoặc nhân viên đã tạo yêu cầu
-Tổng công nợ: Tổng giá trị hoặc chi phí cần thanh toán liên quan đến yêu cầu này
-Người nhận: Tên người nhận hàng
-Số điện thoại: Số điện thoại người nhận để liên hệ khi giao hàng
-Địa chỉ: Địa chỉ giao hàng cụ thể
-Phương thức: Phương thức vận chuyển hoặc giao nhận (ví dụ: nội bộ, đối tác giao hàng)
-Tạo lúc: Thời gian tạo yêu cầu
-Các ghi chú: Thông tin ghi chú thêm cho yêu cầu (nếu có)
-Trạng thái: Trạng thái xử lý của yêu cầu (ví dụ: đã tạo, đang xử lý, đã hoàn tất)
-Được xử lý lúc: Thời gian hoàn tất xử lý (nếu có)
-Các hành động: Các nút thao tác như xem chi tiết, chỉnh sửa, xóa...
Ngoài ra, người dùng cũng có thể nhập từ khóa liên quan (tên người nhận, số điện thoại, địa chỉ...) để lọc nhanh hoặc chọn các giá trị như “Đã được tạo”, “Đã được xử lý” từ dropdown bên phải để lọc danh sách hiển thị theo tiến trình xử lý.
#Hướng dẫn sử dụng
Thông thường, sau khi bạn nhận được thông báo có phần hàng mới từ hệ thống, bạn có thể truy cập ngay vào mục `Yêu cầu giao hàng` tại trang website để điền thông tin giao đến người nhận cuối cùng. Tuy nhiên, bạn cũng có thể tạo trước nếu đã biết nhu cầu vận chuyển.

![ycgh 2.png](/api/v1/media/f74ede0053b6a21121708b9c95175b8273207ab3a74587c7b5819eb8698d2674.png)
![ycgh 1.png](/api/v1/media/483c51b2a0d9dc7e11ed5788fb870dcb0236fd1bcca9d7aa7ec84409b8dcae57.png)
Lúc này, việc tạo yêu cầu sẽ giúp đội vận hành biết được thông tin người nhận cuối cùng, phương thức giao mong muốn và thời gian xử lý phù hợp, quản trị viên có thể xem chi tiết và duyệt được xử lí cho yêu cầu đã tạo.
![ycgh 3.png](/api/v1/media/df1a6dcfe13746918da03fb4ac0e68ea4697a282305357b4634c6aa116e74e7d.png)
![ycgh 4.png](/api/v1/media/fece4fe0c7dea0c8cf30c6f7545eddc6c8ebb44d105fd835b6aa08c5840e912d.png)
#Lưu ý 

-Sau khi yêu cầu được tạo, quản trị viên nên thường xuyên kiểm tra trạng thái "Mới tạo" để xử lý nhanh và cập nhật thời gian xử lý.
- Nếu thông tin đã được xử lý bởi kho vận hoặc đối tác giao hàng, tránh chỉnh sửa trễ gây sai lệch vận hành.