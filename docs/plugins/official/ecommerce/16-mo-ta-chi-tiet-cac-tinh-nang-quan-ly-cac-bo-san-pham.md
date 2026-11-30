<!--
Mirrored from official marketplace documentation.
Source: https://ezyplatform.com/market/items/ecommerce/docs/mo-ta-chi-tiet-cac-tinh-nang-quan-ly-cac-bo-san-pham
API: https://ezyplatform.com/api/v1/projects/ecommerce/docs/mo-ta-chi-tiet-cac-tinh-nang-quan-ly-cac-bo-san-pham/markdown?lang=vi
Plugin: ecommerce | Fetched: 2026-11-30 | Lang: vi
Do not edit by hand — rerun target/mirror_official_docs.py to refresh.
-->

# Mô tả chi tiết các tính năng quản lý các bộ sản phẩm

Bộ sản phẩm giúp bạn bán nhiều sản phẩm như một món hàng duy nhất, ví dụ một **Hộp quà bánh ngọt** gồm bánh ngọt và bánh nâu, một combo áo và quần, hay một bộ quà tặng dịp lễ. Trên E-Commerce, bộ sản phẩm là một sản phẩm bình thường có **Loại sản phẩm** là **Kết hợp**, và danh sách các sản phẩm thành phần được quản lý ở khối **Bộ sản phẩm** trên trang chi tiết của sản phẩm đó.

Bài viết này hướng dẫn tạo một bộ sản phẩm, thêm, sắp xếp và gỡ các sản phẩm thành phần.

# Tạo sản phẩm bộ

Bộ sản phẩm được tạo như mọi sản phẩm khác ở **E-Commerce** > **Các sản phẩm** > **Thêm mới**, chỉ khác ở trường **Loại sản phẩm**: chọn **Kết hợp** thay vì **Đơn lẻ**. Giá, tồn kho, hình ảnh và mô tả là của cả bộ. Cách điền từng trường có trong bài [Hướng dẫn tạo mới sản phẩm trong Admin](/market/items/ecommerce/docs/huong-dan-tao-moi-san-pham-trong-admin).

Sau khi lưu, hệ thống mở trang chi tiết của sản phẩm vừa tạo. Cuộn xuống khối **Bộ sản phẩm** để khai báo các sản phẩm thành phần.

# Các sản phẩm trong bộ

Khối **Bộ sản phẩm** liệt kê các sản phẩm thành phần của bộ.

![Danh sách sản phẩm trong bộ](/api/v1/media/489b5df6f1953a5a44aa6c330e64c8e3f8d8c923a573466051f0e444af050892.png)

1. **Thêm mới**: chuyển bảng sang chế độ chọn sản phẩm để đưa vào bộ (xem phần **Thêm sản phẩm vào bộ** bên dưới).
2. **Hành động hàng loạt**: đánh dấu các sản phẩm bằng ô ở đầu dòng, chọn một hành động rồi nhấn **Thực thi**. **Loại bỏ các sản phẩm ra khỏi bộ sản phẩm** chỉ gỡ liên kết với bộ; các hành động còn lại (lưu trữ, xoá, giảm giá, chuyển nháp, xuất bản, sắp ra mắt, ngừng bán) tác động lên chính các sản phẩm thành phần, giống như ở màn hình danh sách sản phẩm.
3. Tìm sản phẩm trong bộ theo từ khoá và lọc theo trạng thái sản phẩm.
4. **Thứ tự hiển thị**: thứ tự của sản phẩm trong bộ, số lớn hơn hiển thị trước. Sửa trực tiếp trong ô, giá trị được lưu ngay khi bạn rời khỏi ô.
5. **Các hành động**: mở trang sản phẩm trên website (tab mới) hoặc gỡ sản phẩm khỏi bộ (thùng rác, có hỏi xác nhận). Gỡ khỏi bộ không xoá sản phẩm.

## Thêm sản phẩm vào bộ

Nhấn **Thêm mới** để chuyển bảng sang chế độ chọn sản phẩm. Bảng lúc này hiển thị các sản phẩm chưa có trong bộ.

![Chọn sản phẩm để thêm vào bộ](/api/v1/media/79b58851cfae01e9dc003dec6049c6d596304691d102701ab8355490acb70ba6.png)

1. **Xong**: quay về danh sách sản phẩm trong bộ khi đã thêm xong.
2. **Hành động hàng loạt** lúc này có thêm **Thêm các sản phẩm vào bộ**: đánh dấu nhiều sản phẩm rồi nhấn **Thực thi** để thêm tất cả cùng lúc.
3. Ô đánh dấu để chọn sản phẩm cho hành động hàng loạt. Dùng ô **Tìm kiếm** phía trên để lọc nhanh theo tên hoặc mã sản phẩm.
4. Nút dấu cộng: thêm riêng một sản phẩm vào bộ.

Khi nhấn dấu cộng, hộp thoại **Thêm các sản phẩm vào bộ** hiện ra:

![Hộp thoại thêm sản phẩm vào bộ](/api/v1/media/38d28dee2bd41603b845fdf55f710567f390df06f91b1cd2183d664ba92bd443.png)

1. **Thứ tự hiển thị** của sản phẩm trong bộ, số lớn hơn hiển thị trước.
2. **Thêm**: đưa sản phẩm vào bộ. Sản phẩm vừa thêm biến mất khỏi danh sách chọn; nhấn **Xong** để xem lại danh sách sản phẩm trong bộ.

# Lưu ý

Một vài gợi ý khi làm việc với bộ sản phẩm:

- Đặt **Loại sản phẩm** của bộ là **Kết hợp** để phân biệt với sản phẩm đơn lẻ, và dùng bộ lọc **Kiểu** ở màn hình danh sách sản phẩm để xem nhanh các bộ.
- Dùng số thứ tự cách quãng (10, 20, 30...) để dễ chèn thêm sản phẩm vào giữa sau này.
- Cẩn thận với hành động hàng loạt trong khối bộ sản phẩm: **Xoá các sản phẩm** hay **Lưu trữ các sản phẩm** áp dụng lên chính các sản phẩm thành phần, không chỉ gỡ chúng khỏi bộ. Muốn gỡ khỏi bộ, dùng **Loại bỏ các sản phẩm ra khỏi bộ sản phẩm** hoặc biểu tượng thùng rác.
- Cách website hiển thị các sản phẩm thành phần của một bộ phụ thuộc vào giao diện (theme) bạn đang dùng.
