<!--
Mirrored from official marketplace documentation.
Source: https://ezyplatform.com/market/items/ezysupport/docs/huong-dan-su-dung-tinh-nang-cap-nhat-da-ngon-ngu-cho-giao-dien-admin-va-web
API: https://ezyplatform.com/api/v1/projects/ezysupport/docs/huong-dan-su-dung-tinh-nang-cap-nhat-da-ngon-ngu-cho-giao-dien-admin-va-web/markdown?lang=vi
Plugin: ezysupport | Fetched: 2026-11-30 | Lang: vi
Do not edit by hand — rerun target/mirror_official_docs.py to refresh.
-->

# Hướng dẫn sử dụng tính năng cập nhật đa ngôn ngữ cho giao diện admin và web

Tính năng Đa ngôn ngữ của EzySupport cho phép bạn sửa trực tiếp các câu chữ hiển thị trên trang quản trị và trên website: tên menu, tiêu đề, nhãn nút bấm, thông báo... Bạn có thể đổi một bản dịch chưa phù hợp, dịch những chữ còn hiển thị bằng tiếng Anh, hoặc thêm hẳn một ngôn ngữ mới cho website mà không cần sửa mã nguồn.

#Mở tính năng đa ngôn ngữ

Trong trang quản trị, chọn **EzySupport → Đa ngôn ngữ**.

![Menu Đa ngôn ngữ trong EzySupport](/api/v1/media/978db5d89eb6a0f7d28999e5421da1acaeaa630397c42fc1fc2823de90e5b1db.png)

Trang **Đa ngôn ngữ** có hai lựa chọn:

![Chọn khu vực cần dịch](/api/v1/media/1057665ceea4510813e1fb30bb27de621232f9c0bafc51d8b8ce2a4f40f8a7c4.png)

1. **Quản trị viên**: sửa các câu chữ của trang quản trị. **Web**: sửa các câu chữ của website mà khách truy cập nhìn thấy.

#Sửa bản dịch

Sau khi chọn khu vực, bạn sẽ thấy toàn bộ câu chữ của khu vực đó ở dạng danh sách, mỗi dòng có dạng `khoá=nội dung hiển thị`.

![Trang sửa bản dịch](/api/v1/media/8fa0773c65e6257a7aaed33ea57be10339e07b252223070449bcd7ee6b623091.png)

1. **Tìm trong tất cả ngôn ngữ**: nhập từ khoá để tìm trong mọi ngôn ngữ.
2. **Tìm trong ngôn ngữ hiện tại**: nhập từ khoá để tìm trong nội dung của ngôn ngữ đang chọn, ví dụ `liên hệ`. Đây là cách nhanh nhất để tìm một chữ bạn đang thấy trên màn hình.
3. **Ngôn ngữ**: chọn ngôn ngữ cần sửa. **Mặc định** là bản dùng khi một ngôn ngữ không có bản dịch riêng (thường là tiếng Anh).
4. Danh sách câu chữ. Bạn sửa trực tiếp phần nội dung ở bên phải dấu `=`, ví dụ đổi `contact_us=Liên hệ` thành `contact_us=Liên hệ với chúng tôi`. Số dòng đang hiển thị trên tổng số dòng được ghi ở cuối danh sách.
5. **Lưu**: lưu các thay đổi. Bạn cũng có thể nhấn **Ctrl + S** (hoặc **Command + S** trên máy Mac) để lưu nhanh.

Sau khi lưu, hãy mở lại trang có chữ vừa sửa để kiểm tra kết quả.

Khi sửa, bạn chỉ thay đổi phần nội dung ở bên phải dấu `=` và giữ nguyên phần khoá ở bên trái. Nếu sửa khoá, hệ thống sẽ không tìm thấy câu chữ tương ứng và hiển thị chữ mặc định.

#Thêm ngôn ngữ mới

Để thêm một ngôn ngữ chưa có trong danh sách, chọn **Thêm ngôn ngữ** ở cuối danh sách **Ngôn ngữ**.

![Thêm ngôn ngữ mới](/api/v1/media/bd0c4dfd37245b1dddae0f992bcb35bc8fcc2df5deda7f8083ecf03221cca93e.png)

1. Ô chọn ngôn ngữ chuyển thành ô nhập. Nhập mã ngôn ngữ (ví dụ `ja` cho tiếng Nhật, `ko` cho tiếng Hàn) rồi nhấn **Enter** để thêm, hoặc nhấn **Esc** để huỷ.

Sau khi thêm, bạn chọn ngôn ngữ mới trong danh sách và nhập bản dịch cho từng dòng như ở phần trên.

#Sửa bản dịch cho website

Với các câu chữ trên website, bạn chọn **Web** ở trang **Đa ngôn ngữ** rồi tìm, sửa và lưu theo đúng các bước như với trang quản trị.

Nếu gặp khó khăn, bạn có thể nhắn tin cho [Fanpage](https://www.facebook.com/youngmonkeys.org/) chính thức của Young Monkeys để được hỗ trợ.
