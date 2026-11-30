<!--
Mirrored from official marketplace documentation.
Source: https://ezyplatform.com/market/items/consulting/docs/huong-dan-hien-thi-them-tieu-de-hoac-noi-dung-cac-dich-vu-tren-menu-trang-website
API: https://ezyplatform.com/api/v1/projects/consulting/docs/huong-dan-hien-thi-them-tieu-de-hoac-noi-dung-cac-dich-vu-tren-menu-trang-website/markdown?lang=vi
Plugin: consulting | Fetched: 2026-11-30 | Lang: vi
Do not edit by hand — rerun target/mirror_official_docs.py to refresh.
-->

# Giới thiệu
Việc hiển thị rõ ràng và trực quan các `dịch vụ` mà doanh nghiệp cung cấp không chỉ giúp khách hàng dễ dàng nắm bắt thông tin, mà còn góp phần khẳng định năng lực chuyên môn, tạo dựng uy tín và tăng tỷ lệ chuyển đổi ngay từ lần truy cập đầu tiên.
![kq dv 1.png](/api/v1/media/44e4ebb0b1144d351180e4cea5708e5dabb9de9d5e56677436c902e073d26325.png)
Thông qua hệ thống quản trị bài viết, quản trị viên có thể tạo mới, cập nhật và quản lý danh sách các dịch vụ hiển thị trên website. Mỗi bài viết dịch vụ bao gồm: tiêu đề dịch vụ, mô tả chi tiết, hình ảnh minh họa ( nếu có), trạng thái hiển thị, thứ tự ưu tiên, và các trường nội dung mở rộng khác.
![gd dv.png](/api/v1/media/136818fcb2734154ca4348f44d89a6c632cc67022d1efc405d92f2b5db77364d.png)
Tại phần tính năng `Posts` thường sẽ phân ra nhiều loại bài viết trước tiên để có thể xác định nhanh được loại bài viết nào bạn cần lọc trên thanh loại và trạng thái cần lọc để hiển thị các danh sách bài viết được lọc có trong bảng một cách nhanh chóng. Trong phần hướng dẫn này, bạn sẽ được thực hiện từng bước cụ thể để thiết lập và hiển thị các dịch vụ một cách sinh động, khoa học và tối ưu trải nghiệm người dùng trên giao diện website.
# Qui trình thực hiện
## Thực hiện bài dịch vụ chưa có bài mẫu sẵn
Đầu tiên, khi bạn muốn thiết lập bài dịch vụ về 1 chủ đề cụ thể thì bạn cần truy cập vào trang quản trị, tại cột menu các tính năng vào phần tính năng Posts > chọn mục Create để thêm mới bài viết.
![gd dv.png](/api/v1/media/136818fcb2734154ca4348f44d89a6c632cc67022d1efc405d92f2b5db77364d.png)
Tiếp theo, bạn có thể cập nhật lại các thông tin cụ thể trong trình soạn thảo về chủ đề, nội dung, hình ảnh,... và cập nhật trạng thái, loại bài viết,... trong ô setting.Sau khi, hoàn tất thiết lập các nội dung bạn click chọn cập nhật để kích hoạt bài dịch vụ hiển thị trên trang web.Ví dụ, hiển thị như hình dưới đây:
![them dv.png](/api/v1/media/73130e1d36b4eac22cb8e0c8b20e656eb8ed275c505b08cee6d6d652a0c0dd5a.png)
![them dv (2).png](/api/v1/media/068a8a6e306e34562573f744600f2344ff59b78c94b50201e49d454d2ee35a2c.png)
## Thực hiện bài dịch vụ dựa theo bài có sẵn
Đầu tiên, khi bạn muốn thiết lập bài dịch vụ về 1 chủ đề cụ thể thì bạn cần truy cập vào trang quản trị, tại cột menu các tính năng vào phần tính năng Posts > chọn mục List > chọn loại bài viết, trạng thái posts type, status để dễ dàng tìm kiếm bài viết đã cập nhật sẵn một cách nhanh chóng.
![gd dv.png](/api/v1/media/136818fcb2734154ca4348f44d89a6c632cc67022d1efc405d92f2b5db77364d.png)
Tiếp theo, bạn có thể click chọn 1 bài blog sẽ hiển thị edit/review để chỉnh sửa/ xem trước hoặc tại cột hành động hành động bạn có thể click vào biểu tượng chỉnh sửa để cập nhật lại các thông tin cụ thể, trong trình soạn thảo về chủ đề, nội dung, hình ảnh,... và cập nhật trạng thái, loại bài viết,... trong ô setting. Sau khi, hoàn tất thiết lập các nội dung bạn click chọn cập nhật để kích hoạt bài dịch vụ hiển thị trên trang web.
Ví dụ, chủ đề bài dịch vụ " Tư vấn doanh nghiệp" của luật vicca sẽ hiển thị như sau:
![cs dv.png](/api/v1/media/c588f52bbc0c87fdff024ed4d3bbbd919bac11f704bab47f5a6f0a44f3d518d2.png)
![cs dv 2.png](/api/v1/media/e42bb5df56663fa7de18090c7daa16462960c428837a843e8ed6f51a591f63e5.png)
![kq dv 2.png](/api/v1/media/93a73111fe7e85feddff567e8d98dcb7617b2bac6d9aa2dbd029c0e509d999a2.png)
![kq dv 3.png](/api/v1/media/a5f872de096500884624d55d45c3f21d9711895ddff39082b71dcc5f84b05005.png)
Lưu ý: thông thường sau khi cập nhật xong bài viết sẽ hiển thị ở trạng thái nháp và bạn cần kiểm tra kĩ mục trạng thái đã được chọn đã xuất bản hay chưa, nếu chưa cần click chọn để được hiển thị.Ngoài ra, bạn có thể xem trước bài dịch vụ được tạo bằng cách click vào biểu tượng con mắt tại góc phải của trang để xem chi tiết nội dung bài viết vừa cập nhật.
![cs dv.png](/api/v1/media/c588f52bbc0c87fdff024ed4d3bbbd919bac11f704bab47f5a6f0a44f3d518d2.png)
![chi tiet dv.png](/api/v1/media/fb6f9dd19a4145b415181ef205663106e7044ef3c193de1a8688b5289c80c0ce.png)
## Thêm hoặc thay đổi tiêu đề các dịch vụ
Tương tự với các bài hướng dẫn trước,khi bạn muốn thêm hoặc thay đổi tiêu đề các thành viên đã được tạo sẵn bạn cần truy cập vào trang quản trị của trang web mà bạn cần thay đổi > tại cột menu các tính năng click chọn phần tính năng `Ezysupport` > chọn mục `các đoạn trang` > chọn ` trang chung ( tiêu đề các dịch vụ) ` sẽ chuyển sang tính năng các bài viết.
![gd td dv.png](/api/v1/media/f46edf6a12e946b9e3dffb45f71c212898b96efd9c7800e0e397793dd888c875.png)
Tiếp theo, tại tính năng các bài viết sẽ hiển thị giao diện " Sửa bài viết " bạn có thể thêm hoặc thay đổi tiêu đề các thành viên cần thiết. Sau khi chỉnh sửa xong, bạn có thể click “Cập nhật” để lưu lại thay đổi hoặc chọn trạng thái " Đã xuất bản " để được hiển thị tiêu đề các thành viên trên trang web.
![chi tiet td dv.png](/api/v1/media/83183dd1e04aa446cbaac2c5e0f9a2746a84f825ece76da60c4dbb6d3c2f80a6.png)
![xem truoc dv.png](/api/v1/media/90ff6894234551129c02364fc418dc0c433a2c4172312526ed25b79f307eb679.png)
**Lưu ý**: bạn có thể sử dụng icon chuẩn theo đường link này (https://fontawesome.com/v6/search?ic=brands) để hiển thị icon chính xác.
Với hướng dẫn này, bạn đã có được cái nhìn tổng quan về tầm quan trọng của việc đưa bài dịch vụ vào menu trang chủ. Hãy cùng theo dõi các hướng dẫn chi tiết phía trên để thực hiện thay đổi này một cách hiệu quả, tạo nên một trải nghiệm người dùng liền mạch và chuyên nghiệp cho website của bạn!