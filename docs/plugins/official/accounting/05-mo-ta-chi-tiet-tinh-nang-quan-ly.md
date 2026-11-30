<!--
Mirrored from official marketplace documentation.
Source: https://ezyplatform.com/market/items/accounting/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-nguoi-dung-MzEy
API: https://ezyplatform.com/api/v1/projects/accounting/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-nguoi-dung-MzEy/markdown?lang=vi
Plugin: accounting | Fetched: 2026-11-30 | Lang: vi
Do not edit by hand — rerun target/mirror_official_docs.py to refresh.
-->

# Mô tả chi tiết tính năng quản lý người dùng

Tính năng `Quản lý người dùng` cho phép quản trị viên thêm, xem, chỉnh sửa và quản lý thông tin chi tiết của tất cả người dùng trong hệ thống. Giao diện được thiết kế bằng tiếng Việt, hỗ trợ việc quản lý đầy đủ thông tin cá nhân và chuyên môn của người dùng, cùng với các tính năng phân quyền và quản lý tài chính.Trong phần tính năng này, cũng góp phần phụ thuộc vào các tính năng khác giúp quá trình thực hiện việc kế toán trơn tru, chính xác và mang lại hiệu quả tốt hơn.
# Giao diện hiển thị danh mục người dùng
![gd ng dung.png](/api/v1/media/f79a45556fc491b277c09579685b3e0323dff56afa4e6551f66ea807001e05af.png)
-ID: Mã số định danh duy nhất của người dùng
-Tên đăng nhập: Tên tài khoản để đăng nhập vào hệ thống
-Tên hiển thị: Tên hiển thị trong hệ thống
-Điện thoại: Số điện thoại liên hệ
-Email: Địa chỉ email của người dùng
-Số dư: Số dư tài khoản (đơn vị VND)
-Tạo lúc: Thời gian tạo tài khoản
-Các hành động: Các thao tác có thể thực hiện (xem chi tiết, chỉnh sửa)
# Hướng dẫn sử dụng
## Thêm mới người dùng
![thêm mới nd 1.png](/api/v1/media/4c8677c9fec3b1cb0b52c67bc1b78ac0d79f234362cf62d7c6a30c912bbe1fd6.png)
![thêm mới nd 2.png](/api/v1/media/9440a68df39c76f499c35102643b166ca4cdb068cc8e1d9ed5088a1948b28462.png)
Để thêm mới người dùng, bạn cần điền các trường bắt buộc gồm: "tên đăng nhập, email, mật khẩu và xác nhận mật khẩu, sau đó có thể bổ sung thông tin liên hệ, thông tin khách hàng/doanh nghiệp và các điểm đánh giá từ 1-100". Cuối cùng, cần phân quyền người dùng trong số các lựa chọn (Seller, Agency Member, Team Member, Fake Receiver) và click vào nút "Gửi đi" để hoàn tất. 
## Chỉnh sửa thông tin người dùng
![chỉnh sửa nd 1.png](/api/v1/media/84be81d6bc2f96dd82bc69314c5d5f872e1e7d114d6515a754dd4c13ca04096d.png)
![chỉnh sửa nd 2.png](/api/v1/media/1db329270053429dfc9884f276730df4985330f350949af987939b1f660395dd.png)
Tại giao diện chỉnh sửa, hiển thị thông tin giống với hiển thị của thêm người dùng cụ thể các thông tin như: "tên đăng nhập, email, mật khẩu và xác nhận mật khẩu, sau đó có thể bổ sung thông tin liên hệ, thông tin khách hàng/doanh nghiệp và các điểm đánh giá từ 1-100". Cuối cùng, cần phân quyền người dùng trong số các lựa chọn.

# Xem chi tiết thông tin người dùng
![xem chi tiết nd.png](/api/v1/media/e5e59ab6c1cc56fc20416b78c6c71dab55ef9f85899647158aa736787f51274d.png)
![xem chi tiết nd 2.png](/api/v1/media/aeb2e5d068cc0f65564a8435591beaffec11f24b9c6aefc3833784a7a87cc32a.png)
Tương tự với thao tác chỉnh sửa, bạn có thể xem chi tiết người dùng bằng cách click trực tiếp vào danh mục người dùng hoặc click vào biểu tượng con mắt ở cột hành động, trang chi tiết sẽ hiển thị đầy đủ thông tin cá nhân, số dư tài khoản và các công thức áp dụng như tính hoa hồng và giá vận chuyển theo trọng lượng, đồng thời có thể dùng nút "Sửa" để chỉnh sửa thông tin khi cần thiết.
# Lưu ý

-Mật khẩu cần đủ mạnh để tránh bị xâm nhập để đảm bảo tính xác thực và bảo mật.
-Thông tin liên hệ, thông tin khách hàng/doanh nghiệp giúp việc quản lý và liên lạc hiệu quả hơn.
-Điểm đánh giá từ 1-100 có thể dùng để đánh giá năng lực hoặc mức độ uy tín của người dùng.
-Việc phân quyền là cần thiết để kiểm soát quyền truy cập và thao tác của từng người dùng, đảm bảo tính an toàn và bảo mật cho hệ thống.