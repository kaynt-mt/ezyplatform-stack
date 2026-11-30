<!--
Mirrored from official marketplace documentation.
Source: https://ezyplatform.com/market/items/consulting/docs/huong-dan-hien-thi-google-map-tren-trang-website-Mzg1
API: https://ezyplatform.com/api/v1/projects/consulting/docs/huong-dan-hien-thi-google-map-tren-trang-website-Mzg1/markdown?lang=vi
Plugin: consulting | Fetched: 2026-11-30 | Lang: vi
Do not edit by hand — rerun target/mirror_official_docs.py to refresh.
-->

#Giới thiệu
Việc tích hợp `Google Map` vào website giúp người truy cập nhanh chóng xác định vị trí doanh nghiệp, cửa hàng hoặc chi nhánh, từ đó tạo sự tin cậy và thuận tiện trong việc liên hệ, đến trực tiếp hoặc tìm đường di chuyển. Đây là một tính năng quan trọng, đặc biệt với các trang web giới thiệu doanh nghiệp, dịch vụ hoặc hệ thống cửa hàng đa địa điểm.
![kq gg.png](/api/v1/media/d1099adf8b7adde75543552c436883e87497ec71046ecdac113ed16f2739da3c.png)
Thông qua hệ thống quản trị, bạn có thể dễ dàng gắn mã nhúng (iframe) của bản đồ Google vào các vị trí như chân trang, trang liên hệ, hoặc giao diện chi nhánh. Ngoài ra, việc sử dụng bản đồ trực tiếp giúp tăng trải nghiệm người dùng mà không cần rời khỏi website.
![gd gg .png](/api/v1/media/c5e228f78736624368534fe3ec148f2555737712fe1f47dc805cf433e527f3de.png)
Tại phần tính năng `Posts` thường sẽ phân ra nhiều loại bài viết trước tiên để có thể xác định nhanh được loại bài viết nào bạn cần lọc trên thanh loại và trạng thái cần lọc để hiển thị các danh sách bài viết được lọc có trong bảng một cách nhanh chóng.Trong phần hướng dẫn này, bạn sẽ được thực hiện thêm hoặc thay đổi khu vực hiển thị,  Kiểm tra và đảm bảo bản đồ được hiển thị đúng vị trí tại trang website.
#Qui trình thực hiện
##Thực hiện thao tác trên bài "hiển thị google map trên trang web "chưa có sẵn
Đầu tiên, khi bạn muốn thiết lập bài hiển thị google map trên trang web cụ thể thì bạn cần truy cập vào trang quản trị, tại cột menu các tính năng vào phần tính năng `Posts` > chọn mục `Create` để thêm mới bài viết.
![gd chua co san.png](/api/v1/media/f06a6baa99a1f2f30359d13c059b28d7072ff5c4a12f54f49f1d4c06526c3224.png)
Tiếp theo, bạn có thể cập nhật lại các thông tin cụ thể trong trình soạn thảo về: "chủ đề, nội dung, hình ảnh,dẫn link..." và "cập nhật trạng thái, loại bài viết,... trong ô setting".Sau khi, hoàn tất thiết lập các nội dung bạn click chọn cập nhật để kích hoạt bài hiển thị google map trên trang web.Ví dụ, hiển thị như hình dưới đây:
![them dg.png](/api/v1/media/73130e1d36b4eac22cb8e0c8b20e656eb8ed275c505b08cee6d6d652a0c0dd5a.png)
![them dg (2).png](/api/v1/media/068a8a6e306e34562573f744600f2344ff59b78c94b50201e49d454d2ee35a2c.png)
##Thực hiện thao tác trên bài "hiển thị google map trên trang web "đã có sẵn
Đầu tiên, khi bạn muốn thiết lập bài hiển thị google map trên trang web cụ thể thì bạn cần truy cập vào trang quản trị, tại cột menu các tính năng vào phần tính năng `Posts` hoặc `Ezysupport`  > chọn mục Create để thêm mới bài viết/`Các đoạn trang` để mở giao diện thêm mới.
![gd gg (2).png](/api/v1/media/a92f191b6d834461d1cc9b522bd9a56d30909681ee558ce7b868249c75fb49fe.png)
hoặc
![gd gg2.png](/api/v1/media/527a373dd5d875f804b33982cb58a632104fbd601eab8b99484ae98945de938e.png)
Tiếp theo, bạn có thể click chọn 1 bài blog sẽ hiển thị edit/review để chỉnh sửa/ xem trước hoặc tại cột hành động hành động bạn có thể click vào biểu tượng chỉnh sửa để cập nhật lại các thông tin cụ thể trong trình soạn thảo về: "chủ đề, nội dung, hình ảnh,dẫn link..." và "cập nhật trạng thái, loại bài viết,... trong ô setting". Sau khi, hoàn tất thiết lập các nội dung bạn click chọn cập nhật để kích hoạt bài hiển thị google map trên trang web.
![cs gg.png](/api/v1/media/b19566bdb0ca09361d27c08030769f8884a3a164c1fdbbca757440fbba897fdf.png)
![xem trc gg.png](/api/v1/media/6841c46460de5f87d0534ef798381891bac86775869176df6ad2247ce6fd0fba.png)
![kq gg.png](/api/v1/media/d1099adf8b7adde75543552c436883e87497ec71046ecdac113ed16f2739da3c.png)
**Lưu ý**: thông thường sau khi cập nhật xong bài viết sẽ hiển thị ở trạng thái nháp và bạn cần kiểm tra kĩ mục trạng thái đã được chọn đã xuất bản hay chưa, nếu chưa cần click chọn để được hiển thị.Ngoài ra, bạn có thể xem trước bài dịch vụ được tạo bằng cách click vào biểu tượng con mắt tại góc phải của trang để xem chi tiết nội dung bài viết vừa cập nhật.
#Lưu ý

-Để đảm bảo tính tương thích và độ an toàn, bạn nên sao chép mã nhúng (iframe) từ chức năng “Chia sẻ bản đồ” > “Nhúng bản đồ” trong Google Maps.
-Đảm bảo dán đúng đoạn iframe vào khu vực nội dung hoặc khối HTML tương ứng trong trình soạn thảo để bản đồ hiển thị đúng.
-Khi tạo hoặc chỉnh sửa bài viết, cần chọn loại bài viết phù hợp (ví dụ: Fragment, Vị trí, Liên hệ...) để bản đồ được hiển thị đúng vị trí trên trang web như: chân trang, trang liên hệ, hoặc trang giới thiệu chi nhánh.
-Kiểm tra trạng thái bài viết trước khi xuất bản.
-Sử dụng nút “Xem trước” để kiểm tra giao diện thực tế.