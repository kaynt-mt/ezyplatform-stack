<!--
Mirrored from official marketplace documentation.
Source: https://ezyplatform.com/market/items/ezysupport/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-cac-mau
API: https://ezyplatform.com/api/v1/projects/ezysupport/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-cac-mau/markdown?lang=vi
Plugin: ezysupport | Fetched: 2026-11-30 | Lang: vi
Do not edit by hand — rerun target/mirror_official_docs.py to refresh.
-->

# Mô tả chi tiết tính năng quản lý các mẫu

Tính năng Quản lý các mẫu của EzySupport là nơi bạn xem và chỉnh sửa các nội dung soạn sẵn mà website dùng để tạo ra email, thông báo, trang bảo trì Nginx và nhiều nội dung tự động khác. Mỗi mẫu có một tiêu đề và một nội dung, trong đó bạn có thể đặt các biến như `${customerName}` để hệ thống tự thay bằng dữ liệu thật mỗi khi sử dụng mẫu.

#Mở trang quản lý mẫu

Trong trang quản trị, chọn **EzySupport → Các mẫu**.

![Menu Các mẫu trong EzySupport](/api/v1/media/38502580b2916e5854e3dce876815765bea51c7fbf8fc64b57f1b89d22a15583.png)

#Danh sách mẫu

Trang **Các mẫu** liệt kê tất cả các mẫu trên website, kèm tên, tiêu đề, loại, kiểu nội dung, người tạo, chủ sở hữu, trạng thái và thời điểm cập nhật cuối.

![Danh sách mẫu](/api/v1/media/8007e878748023a0d03f58df3bfd97a2c55ae35a025503be17457e28bdd240a0.png)

1. **Thêm mới**: tạo một mẫu mới.
2. **Tìm kiếm**: nhập từ khoá để tìm mẫu.
3. **Loại**: lọc theo loại mẫu, ví dụ `MAIL` cho các mẫu email hoặc `nginx` cho các mẫu cấu hình Nginx của EzySupport. Danh sách loại phụ thuộc vào các plugin bạn đã cài.
4. **Kiểu nội dung**: lọc theo kiểu nội dung của mẫu, ví dụ **HTML**.
5. **Trạng thái**: lọc theo trạng thái của mẫu.
6. **Giới hạn**: số mẫu hiển thị trên một trang (30, 50, 100, 200 hoặc 500).
7. **Các hành động**: biểu tượng con mắt hoặc biểu tượng bút để mở trang chi tiết của mẫu, và biểu tượng thùng rác để xoá mẫu sau khi xác nhận.

Các mẫu do plugin tạo sẵn (ví dụ các email của hệ thống) được hệ thống sử dụng theo **Tên** và **Loại**, vì vậy khi chỉnh sửa, bạn chỉ nên thay đổi tiêu đề và nội dung, không nên đổi tên, đổi loại hoặc xoá các mẫu này.

#Thêm mẫu mới

Nhấn **Thêm mới** để mở trang **Thêm mẫu**.

![Thêm mẫu mới](/api/v1/media/7ba1e255e3abec20f774ba13a1f6dce8d51a1410006bf664c717e8bc37301f17.png)

1. **Tên**: tên dùng để nhận diện mẫu. Nên dùng chữ thường tiếng Anh, dấu gạch dưới hoặc gạch ngang, ví dụ `order_confirmation`.
2. **Loại** (bắt buộc): nơi mẫu được sử dụng, ví dụ `MAIL` cho email.
3. **Kiểu tiêu đề và nội dung**: định dạng của tiêu đề và nội dung, ví dụ **HTML**.
4. **Tiêu đề** (bắt buộc): tiêu đề của mẫu, ví dụ tiêu đề email. Bạn có thể dùng biến như `${orderCode}`.
5. **Các tham số**: giá trị mẫu cho các biến, ở dạng JSON, dùng để thử khi bạn nhấn **Xem trước**. Khi ô này để trống, EzySupport tự liệt kê các biến có trong tiêu đề và nội dung (viết dạng `${tenBien}` hoặc `{{tenBien}}`) để bạn chỉ cần điền giá trị.
6. **Xem trước**: xem tiêu đề và nội dung sau khi đã thay các biến bằng giá trị ở mục 5. Nhấn **Trình soạn thảo** để quay lại soạn nội dung.
7. **Lưu**: tạo mẫu và chuyển tới trang chi tiết của mẫu.

Ô soạn nội dung bên dưới nút **Xem trước** là nơi bạn nhập **Nội dung** (bắt buộc) của mẫu. Nút **Thêm media** giúp chèn hình ảnh từ thư viện media.

#Xem chi tiết mẫu

Trang **Chi tiết mẫu** hiển thị toàn bộ thông tin của mẫu.

![Chi tiết mẫu](/api/v1/media/91745370e62f7860b0141abc98e2c94c84f6a4f22b1b74ba818939a035fded32.png)

1. **Sửa**: mở trang sửa mẫu.
2. **Xem trước**: mở trang xem trước để thử mẫu với dữ liệu tuỳ ý.
3. **Xoá**: xoá mẫu sau khi xác nhận.

#Sửa mẫu

Trang **Sửa mẫu** có các trường giống trang thêm mới.

![Sửa mẫu](/api/v1/media/720deb8849fbfdcd341bb627076f6edfb9f820c5bca5ef540345b63580ca30d6.png)

1. **Các tham số**: các biến có trong tiêu đề và nội dung được liệt kê sẵn. Điền giá trị thử nếu bạn muốn xem trước với dữ liệu cụ thể.
2. **Xem trước**: xem kết quả ngay trong trang sửa trước khi lưu.
3. **Cập nhật**: lưu thay đổi, hoặc nhấn **Huỷ** để quay lại danh sách.

Với một số loại mẫu, trang sửa có thêm nút **Available Variables** để xem danh sách các biến mà hệ thống cung cấp cho loại mẫu đó.

#Xem trước mẫu với dữ liệu thử

Trang **Xem trước mẫu** cho bạn thấy chính xác nội dung mà người nhận sẽ thấy.

![Xem trước mẫu](/api/v1/media/194d2ae8664784413e8f34d37107dd1427779418c607229959f14cebcb53e4cd.png)

1. **Các tham số**: mỗi biến trong mẫu có một ô nhập. Nhập giá trị thử rồi nhấn **Enter** để cập nhật bản xem trước.
2. **Tiêu đề** và **Nội dung** sau khi đã thay các biến bằng giá trị bạn nhập.
