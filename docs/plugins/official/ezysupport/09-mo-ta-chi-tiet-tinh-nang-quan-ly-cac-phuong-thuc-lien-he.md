<!--
Mirrored from official marketplace documentation.
Source: https://ezyplatform.com/market/items/ezysupport/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-cac-phuong-thuc-lien-he
API: https://ezyplatform.com/api/v1/projects/ezysupport/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-cac-phuong-thuc-lien-he/markdown?lang=vi
Plugin: ezysupport | Fetched: 2026-11-30 | Lang: vi
Do not edit by hand — rerun target/mirror_official_docs.py to refresh.
-->

# Mô tả chi tiết tính năng quản lý các phương thức liên hệ

Tính năng Quản lý các phương thức liên hệ của EzySupport giúp bạn khai báo các cách mà khách hàng có thể liên hệ với bạn: số hotline, Zalo OA, SMS, khung chat hoặc tài khoản mạng xã hội. Giao diện website có thể dùng danh sách này để hiển thị các nút liên hệ nhanh, giúp khách hàng chỉ cần một lần bấm là gọi điện hoặc nhắn tin được cho bạn.

#Mở trang quản lý phương thức liên hệ

Trong trang quản trị, chọn **EzySupport → Các phương thức liên hệ**.

![Menu Các phương thức liên hệ trong EzySupport](/api/v1/media/503db0345a7cfcf5847ac389c1274e9f755ffd17e8f51326cf23ebf7bda0763c.png)

#Danh sách phương thức liên hệ

Trang **Các phương thức liên hệ** liệt kê các phương thức đã thêm, kèm tên, tên hiển thị, biểu tượng, đường dẫn liên hệ, loại, quyền ưu tiên, trạng thái và thời điểm cập nhật.

![Danh sách phương thức liên hệ](/api/v1/media/5c523c22297d4d52f1c6279320197b0004814c2cb56e6bd2de976b911b22d178.png)

1. **Thêm mới**: thêm một phương thức liên hệ.
2. **Loại**: lọc theo loại: **Điện thoại**, **OA**, **Sms**, **Trò chuyện** hoặc **Mạng xã hội**.
3. **Trạng thái**: lọc các phương thức **Đã kích hoạt** hoặc **Chưa kích hoạt**.
4. **Giới hạn**: số phương thức hiển thị trên một trang.
5. **Tìm kiếm**: nhập từ khoá rồi nhấn **Enter** để tìm.
6. **Các hành động**: biểu tượng con mắt để xem chi tiết, biểu tượng bút để sửa, biểu tượng ngắt liên kết để tắt phương thức (với phương thức chưa kích hoạt là biểu tượng máy bay giấy để bật lại), và biểu tượng thùng rác để xoá sau khi xác nhận.

#Thêm phương thức liên hệ

Nhấn **Thêm mới** để mở trang **Thêm phương thức liên hệ**.

![Thêm phương thức liên hệ](/api/v1/media/92bf19d9dfc6eeafc0ba105016252e977e465f9cee39eacf0a398c6c0b293913.png)

1. **Tên** (bắt buộc): tên nhận diện, nên viết thường, không dấu, ví dụ `hotline`. **Tên hiển thị**: tên khách hàng nhìn thấy, ví dụ `Hotline`.
2. **Biểu tượng cho web**: lớp biểu tượng Font Awesome, ví dụ `fas fa-phone`. Nếu muốn dùng hình ảnh riêng, nhấn **Duyệt** ở mục **Biểu tượng** để chọn ảnh từ thư viện media.
3. **Đường dẫn liên hệ** (bắt buộc): địa chỉ mở ra khi khách bấm vào, ví dụ `tel:0901234567` để gọi điện, `sms:0901234567` để nhắn tin, `https://zalo.me/...` cho Zalo hoặc `https://m.me/...` cho Messenger.
4. **Loại**: chọn loại phù hợp với phương thức.
5. **Quyền ưu tiên** (dùng để sắp xếp thứ tự hiển thị) và **Trạng thái** (chỉ phương thức **Đã kích hoạt** mới được sử dụng).
6. **Lưu** để thêm phương thức. Sau khi lưu, bạn được chuyển tới trang chi tiết của phương thức vừa thêm.

#Xem, sửa và xoá phương thức liên hệ

Nhấn vào tên trong danh sách (hoặc biểu tượng con mắt) để mở trang chi tiết. Từ đây bạn nhấn **Sửa** để mở trang sửa (có các trường giống trang thêm mới), hoặc **Xoá** để xoá phương thức sau khi xác nhận.

Nếu chỉ muốn tạm ẩn một phương thức, ví dụ khi tạm ngừng hỗ trợ qua chat, bạn nên dùng biểu tượng ngắt liên kết để chuyển sang **Chưa kích hoạt** thay vì xoá.
