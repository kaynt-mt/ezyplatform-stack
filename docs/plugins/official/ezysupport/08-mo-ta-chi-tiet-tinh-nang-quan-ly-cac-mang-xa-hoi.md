<!--
Mirrored from official marketplace documentation.
Source: https://ezyplatform.com/market/items/ezysupport/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-cac-mang-xa-hoi
API: https://ezyplatform.com/api/v1/projects/ezysupport/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-cac-mang-xa-hoi/markdown?lang=vi
Plugin: ezysupport | Fetched: 2026-11-30 | Lang: vi
Do not edit by hand — rerun target/mirror_official_docs.py to refresh.
-->

# Mô tả chi tiết tính năng quản lý các mạng xã hội

Tính năng Quản lý các mạng xã hội của EzySupport giúp bạn lưu các kênh mạng xã hội của doanh nghiệp (Facebook, YouTube, TikTok...) ở một nơi. Giao diện website có thể dùng danh sách này để hiển thị các biểu tượng mạng xã hội và nút chia sẻ, còn các plugin khác có thể dùng thông tin trang, nhóm hoặc ứng dụng mà bạn lưu ở đây để kết nối với mạng xã hội đó.

#Mở trang quản lý mạng xã hội

Trong trang quản trị, chọn **EzySupport → Các mạng xã hội**.

![Menu Các mạng xã hội trong EzySupport](/api/v1/media/e0d1ab6593a624500c7221d70172f74601c5215c228ebf6ff61d14bf94ebc04b.png)

#Danh sách mạng xã hội

Trang **Các mạng xã hội** liệt kê các kênh đã thêm, kèm tên nền tảng, tên hiển thị, kênh cha, biểu tượng, đường dẫn, loại, quyền ưu tiên và trạng thái.

![Danh sách mạng xã hội](/api/v1/media/a7bfd56a2c8e38240a3da00612fcfb62f3d288ec58c560dcccc9644a9f9fa221.png)

1. **Thêm mới**: thêm một kênh mạng xã hội.
2. **Loại**: lọc theo loại kênh: **Mạng xã hội**, **Trang cá nhân**, **Trang doanh nghiệp** hoặc **Ứng dụng nhà phát triển**.
3. **Trạng thái**: lọc các kênh **Đã kích hoạt** hoặc **Chưa kích hoạt**.
4. **Giới hạn**: số kênh hiển thị trên một trang.
5. **Tìm kiếm**: nhập từ khoá rồi nhấn **Enter** để tìm kênh.
6. **Các hành động**: biểu tượng con mắt để xem chi tiết, biểu tượng bút để sửa, biểu tượng ngắt liên kết để tắt kênh (với kênh chưa kích hoạt là biểu tượng máy bay giấy để bật lại), và biểu tượng thùng rác để xoá kênh sau khi xác nhận.

#Thêm mạng xã hội

Nhấn **Thêm mới** để mở trang **Thêm mạng xã hội**. Chỉ **Tên hiển thị** là bắt buộc, các trường còn lại bạn điền theo nhu cầu.

![Thêm mạng xã hội](/api/v1/media/a8459ae2aa18e12bf42e91de0f7e598c7f8eda55cb9c3d9ac2661120cb79c70f.png)

1. **Tên nền tảng** (ví dụ `facebook`), **Tên** (tên nhận diện, nên viết thường, không dấu, ví dụ `my_shop_page`) và **Tên hiển thị** (tên người truy cập nhìn thấy).
2. **Biểu tượng cho admin** và **Biểu tượng cho web**: lớp biểu tượng Font Awesome, ví dụ `fab fa-facebook`.
3. **Đường dẫn hồ sơ**: địa chỉ trang của bạn trên mạng xã hội. **Đường dẫn chia sẻ**: địa chỉ dùng để chia sẻ nội dung lên mạng xã hội đó, ví dụ `https://www.facebook.com/sharer/sharer.php?u=`.
4. **Cha**: mã (Id) của kênh mạng xã hội chứa kênh này. Ví dụ một trang doanh nghiệp Facebook có cha là kênh Facebook.
5. **Tên trang**, **ID trang**, **Tên nhóm**, **ID nhóm**: thông tin của trang hoặc nhóm, dùng cho loại **Trang cá nhân** hoặc **Trang doanh nghiệp**.
6. **Mã ứng dụng**, **Khoá máy khách**, **Bí mật ứng dụng**: thông tin ứng dụng nhà phát triển mà mạng xã hội cấp cho bạn, dùng cho loại **Ứng dụng nhà phát triển**.
7. **Loại**, **Quyền ưu tiên** (dùng để sắp xếp thứ tự hiển thị) và **Trạng thái** (chỉ kênh **Đã kích hoạt** mới được sử dụng).
8. **Lưu** để thêm kênh. Sau khi lưu, bạn được chuyển tới trang chi tiết của kênh vừa thêm.

#Xem, sửa và xoá mạng xã hội

Nhấn vào tên hiển thị trong danh sách (hoặc biểu tượng con mắt) để mở trang chi tiết. Trang này hiển thị toàn bộ thông tin của kênh. **Bí mật ứng dụng** được ẩn đi, bạn nhấn **Hiển thị** để xem hoặc **Sao chép** để sao chép giá trị này.

Để sửa, nhấn **Sửa** ở trang chi tiết hoặc biểu tượng bút trong danh sách: trang sửa có các trường giống trang thêm mới. Để xoá, nhấn **Xoá** ở trang chi tiết hoặc biểu tượng thùng rác trong danh sách, rồi xác nhận.

Nếu chỉ muốn tạm ẩn một kênh, bạn nên dùng biểu tượng ngắt liên kết để chuyển kênh sang **Chưa kích hoạt** thay vì xoá, để có thể bật lại khi cần.
