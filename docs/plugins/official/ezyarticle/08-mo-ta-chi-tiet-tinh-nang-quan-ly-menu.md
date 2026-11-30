<!--
Mirrored from official marketplace documentation.
Source: https://ezyplatform.com/market/items/ezyarticle/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-menu
API: https://ezyplatform.com/api/v1/projects/ezyarticle/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-menu/markdown?lang=vi
Plugin: ezyarticle | Fetched: 2026-11-30 | Lang: vi
Do not edit by hand — rerun target/mirror_official_docs.py to refresh.
-->

# Mô tả chi tiết tính năng quản lý menu

Tính năng `quản lý menu` cho phép bạn tạo và sắp xếp các liên kết (link) vào một hoặc nhiều nhóm menu (ví dụ: menu main, menu post list,...). Mỗi menu có thể chứa nhiều mục con (menu item), liên kết đến các trang tĩnh, bài viết, danh mục, hoặc đường dẫn tùy chỉnh. Mục tiêu là giúp khách hàng truy cập dễ dàng điều hướng và tìm thấy nội dung trên website.Ví dụ, giao diện hiển thị của blog [tvd12](https://tvd12.com/) như sau:
![giao diện hiển thị website.png](/api/v1/media/3fc17de559d044095d8e8b91a1320e1ca395289d871e46ff7583795fd8b09908.png)
Để có thể hiển thị được kết quả như hình trên người dùng cần thao tác theo hướng dẫn dưới đây:
# Giao diện hiển thị tính năng quản lý menu
![danh mục main.png](/api/v1/media/d7bccd10077fff07866ffab395d3b7a2f2a16bbca40fb0cb9f7c817345212684.png)
![danh mục post.png](/api/v1/media/a843a27b2c330b14c6b6fec3409ca44289232621437f7deeaca52198b48870e7.png)
-Danh sách menu (nếu có): Mỗi menu được liệt kê kèm theo tên và nút Chỉnh sửa hoặc Xoá.
-Thêm mới: Nút bấm cho phép tạo một menu hoàn toàn mới.
-Bộ lọc (nếu có): Tìm kiếm menu theo từ khóa, tên menu, v.v.
# Hướng dẫn sử dụng
## Thêm mới tính năng quản lý menu
![tạo mới menu.png](/api/v1/media/611a1f383ccf9841fd6a6cacacdfd092e8d1d92b5e2f71baa2e071f6360158a0.png)
Người dùng có thể thêm mới menu bằng cách click vào nút “Thêm mới” ở màn hình Các menu. Nhập Tên menu (ví dụ: “main”, “post list”).
Bạn sẽ thấy màn hình cấu hình menu: [tên menu]. Tại đây, có các danh sách để bạn thêm mục con vào menu:

-Các bài viết: Liệt kê bài viết có sẵn, bạn có thể chọn bài viết rồi nhấn “Thêm vào menu”.
-Các trang: Liệt kê sẵn các trang (page) tĩnh, bạn có thể chọn các trang rồi nhấn “Thêm vào menu”. (ví dụ: Trang chủ, Liên hệ, Giới thiệu).
-Cấu trúc đường dẫn tĩnh (hoặc “Đường dẫn tuỳ chỉnh”): Cho phép nhập URL tuỳ ý (có thể là link ngoài hoặc link nội bộ) và đặt tên hiển thị cho nó.
Sau khi chọn các mục muốn thêm, bạn sẽ thấy danh sách Menu item xuất hiện ở phần cấu trúc menu.Click vào nút "Lưu menu" để khởi tạo menu.

## Chỉnh sửa/Xóa quản lý menu
![chỉnh sửa.png](/api/v1/media/1a4647044819e2cb29b2accc3a029622f2a3a305b3fbe93b5b630d59d09665e1.png)
Trong danh sách menu, người dùng có thể chọn biểu tượng chỉnh sửa các đường dẫn vào menu để mở giao diện cấu hình chỉnh sửa chi tiết đường dẫn menu.Click vào nút Lưu để lưu lại cấu trúc menu.Xóa chi tiết đường dẫn cụ thể của menu hoặc xóa toàn bộ danh sách menu (nếu có).
## Tùy chỉnh cài đặt hiển thị của menu
![danh mục post.png](/api/v1/media/a843a27b2c330b14c6b6fec3409ca44289232621437f7deeaca52198b48870e7.png)
-Menu được cài đặt ở vị trí dọc cụ thể dành cho danh mục bài post: Trong phần danh mục bài post , người dùng cần click chọn vào tính năng quản lý bài viết click chọn vào 1 danh mục có sẵn bài viết để tùy chỉnh cài đặt này, vị trí menu sẽ được cài đặt nằm bên trái tại giao diện website.Tùy theo từng theme người dùng có thể cài đặt menu nằm ở vị trí trên, dưới,trái hoặc phải. Ví dụ, bài viết có tiêu đề `Design pattern` được hiển thị tại giao diện trang web như sau:
![tùy chỉnh cài đặt post.png](/api/v1/media/aa7da0c0be7cd1c0f8f15e1f16b13ed221fb855504652ae160932d3674a2c49e.png)
![tùy chỉnh bài post 2.png](/api/v1/media/59136a8c4b67f4ef96825fe4e46186f914e9f0edce6591e322c7063487e619f6.png)
![ví dụ hiển thị post.png](/api/v1/media/aaa8f770d5c7b726768ea9bf077a54a54c364f4e2aa509aefe828bdc4713e45a.png)
-Menu được cài đặt ở vị trí ngang cụ thể cho danh mục main: Tại phần cài đặt này người dùng cần click vào tính năng freestyle > cài đặt > tùy chọn tên danh mục là main. Vào giao diện website bạn sẽ thấy các danh mục chủ đề chính sẽ được hiển thị tại vị trái nằm ngang tại giao diện web. Ví dụ, hiển thị như sau:
![danh mục main.png](/api/v1/media/d7bccd10077fff07866ffab395d3b7a2f2a16bbca40fb0cb9f7c817345212684.png)
![tùy chỉnh cài đặt main.png](/api/v1/media/13a7c778c6b0777262212d75156b498e3c69539ff543d0449acdc26c798bdffc.png)
![ví dụ hiển thị main.png](/api/v1/media/b79a7634a42ce9093075bec59246eac1302d592eca8c3e78b5a40e6417f91ba3.png)
# Lưu ý

-Đặt tên menu rõ ràng: Ví dụ “main”, “post list” để dễ quản lý, tránh nhầm lẫn.
-Tránh quá nhiều mục con: Quá nhiều mục trong menu có thể gây rối cho người dùng, nên giữ menu gọn gàng.
-Kiểm tra liên kết: Sau khi thêm đường dẫn tùy chỉnh, hãy đảm bảo URL chính xác để tránh liên kết hỏng.
-Phân cấp hợp lý: Sử dụng phân cấp (menu đa cấp) khi bạn có nhiều nội dung, giúp người dùng điều hướng tốt hơn.
-Cập nhật menu: Khi có trang/bài viết mới, hãy cân nhắc thêm vào menu để người dùng tiếp cận nhanh.