<!--
Mirrored from official marketplace documentation.
Source: https://ezyplatform.com/market/items/accounting/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-cac-thay-doi-so-luong
API: https://ezyplatform.com/api/v1/projects/accounting/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-cac-thay-doi-so-luong/markdown?lang=vi
Plugin: accounting | Fetched: 2026-11-30 | Lang: vi
Do not edit by hand — rerun target/mirror_official_docs.py to refresh.
-->

# Mô tả chi tiết tính năng quản lý các thay đổi số lượng

Tính năng `quản lý các thay đổi số lượng` là một chức năng cho phép người dùng theo dõi và quản lý các biến động về số lượng trong hệ thống. Tính năng này giúp ghi lại các thay đổi số lượng từ các đơn hàng, giao hàng hoặc các hoạt động khác, cho phép người dùng theo dõi lịch sử thay đổi và trạng thái xử lý của chúng.
Khi đơn hàng đã được giao nó sẽ làm tăng số lượng của các dữ liệu về vận đơn và cửa hàng cuối cùng là phản ánh qua tổng quan.
# Giao diện hiển thị các danh mục thay đổi số lượng
![gd tay đổi sl.png](/api/v1/media/f13229c095a08b9b987679d38ddd0eeb073ea31f72c58e561ce8c993c9b36bb7.png)
-Id: Mã định danh của bản ghi thay đổi
-Từ: Nguồn của thay đổi (ví dụ: Vận đơn 26, Vận đơn 8)
-Đến: Đối tượng nhận thay đổi (ví dụ: young monkeys)
-Số lượng: Giá trị số lượng thay đổi (ví dụ: 10,000, 1)
-Ghi chú: Thông tin bổ sung về nguồn thay đổi
-Trạng thái: Trạng thái hiện tại của thay đổi (ví dụ: Đã được xử lý)
-Tạo lúc: Thời gian tạo bản ghi thay đổi
-Được xử lý lúc: Thời gian bản ghi được xử lý
-Các hành động: Các thao tác có thể thực hiện như xem chi tiết
# Xem chi tiết các thay đổi số lượng
![xem chi tiết slg.png](/api/v1/media/741c8001fce7f6def293cdbde36a04cb1a1d37878b12081ff6b538420078c0ad.png)
Khi cần xem thông tin chi tiết về các thay đổi số lượng,bạn chỉ cần nhấp vào biểu tượng con mắt ở cột hành động trong danh sách. Hệ thống sẽ hiển thị một trang mới chứa thông tin đầy đủ các thông tin bao gồm: "mã định danh (Id), nguồn thay đổi, đối tượng nhận, số lượng thay đổi, ghi chú kỹ thuật, trạng thái xử lý, cùng với các thông tin thời gian như ngày phát sinh, thời điểm tạo, cập nhật và xử lý". Các thông tin này giúp người dùng theo dõi chính xác lịch sử và quá trình xử lý của bản ghi thay đổi số lượng trong hệ thống.
![chi tiết ch.png](/api/v1/media/e9d26e56d200385f23791679da7c04375b69f0d46e188a361fa764e1f52fd71f.png)
![chi tiết vd 1.png](/api/v1/media/55613fc4996a1a98e7dbb4f0b5573d3b925e00261a029b45d146b3b21f1a6156.png)
Ngoài ra, bạn cũng có thể xem chi tiết các vận đơn, thông tin chi tiết của cửa hàng ngay tại giao diện của tính năng này.
# Lưu ý

-Phân biệt rõ các nguồn thay đổi số lượng khác nhau (từ đơn hàng đã giao hoặc từ trọng lượng đã giao), ảnh hưởng đến giá trị số lượng hiển thị.
-Luôn kiểm tra trạng thái xử lý của bản ghi ("Đã được xử lý" hoặc "Chờ xử lý") để xác định liệu thay đổi đã được áp dụng vào hệ thống hay chưa.
-Có thể tồn tại độ trễ nhỏ giữa thời gian tạo và thời gian xử lý bản ghi, thông thường chỉ vài giây.
-Các thay đổi số lượng thường liên kết với các vận đơn cụ thể, thể hiện mối quan hệ giữa các module trong hệ thống.
-Trường "Ghi chú" chứa thông tin kỹ thuật quan trọng về quy trình xử lý, luôn bắt đầu bằng "from:" và có thể được sử dụng để truy vết nguồn gốc của thay đổi.