<!--
Mirrored from official marketplace documentation.
Source: https://ezyplatform.com/market/items/ezyaccount/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-ho-so-nguoi-dung
API: https://ezyplatform.com/api/v1/projects/ezyaccount/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-ho-so-nguoi-dung/markdown?lang=vi
Plugin: ezyaccount | Fetched: 2026-11-30 | Lang: vi
Do not edit by hand — rerun target/mirror_official_docs.py to refresh.
-->

#Mô tả chi tiết tính năng quản lý hồ sơ người dùng
Tính năng Quản lý hồ sơ người dùng trong EzyAccount cho phép mỗi người dùng có một trang cá nhân riêng, nơi họ có thể xem, chỉnh sửa và theo dõi toàn bộ thông tin liên quan đến tài khoản của mình. Giao diện được thiết kế hiện đại, dễ tuỳ chỉnh, tương thích với nhiều loại website như diễn đàn, blog nhiều tác giả, nền tảng cộng đồng, v.v. Đây là một phần quan trọng trong việc xây dựng hệ thống người dùng cá nhân hóa, hỗ trợ xác thực đa phương thức và tăng cường trải nghiệm cá nhân trên nền tảng EzyPlatform.

##Các trường thông tin chính
![Screenshot 2025-05-07 102932.png](/api/v1/media/00a7f1a5fe84eb36bdb9b1fdacc374b433d1f4216c01a7fbc2064fb959994808.png)
Giao diện hồ sơ người dùng hiển thị các thông tin sau:

- Avatar: Hình đại diện người dùng (hỗ trợ đồng bộ từ Google hoặc tùy chỉnh)
- Username: Tên đăng nhập hệ thống, thường là ID từ nền tảng liên kết như Google
- Full Name: Họ tên đầy đủ của người dùng
- Email: Địa chỉ email đăng ký hoặc liên kết
- Phone Number: Số điện thoại người dùng (nếu cung cấp)
- Website: Liên kết đến trang web cá nhân/doanh nghiệp (không bắt buộc)
- Joined At: Ngày giờ người dùng đăng ký tài khoản trên hệ thống

##Hướng dẫn sử dụng

Chức năng chính của trang Profile bao gồm:

1. Chỉnh sửa thông tin cá nhân

- Nhấn nút Edit để mở form cập nhật thông tin.
![Screenshot 2025-05-07 112519.png](/api/v1/media/8829ca2ed71a218e844c703cf0cbc3551bc27cf66a7b50b4c29818aa1f3d6085.png)
- Người dùng có thể chỉnh sửa họ tên, email, số điện thoại, website và avatar.
- Kiểm tra giới hạn ký tự hiển thị phía bên phải mỗi trường.
- Nhấn nút Submit để lưu thông tin.

2.  Thay đổi mật khẩu

- Nhấn nút Change Password để truy cập giao diện đổi mật khẩu.
![Screenshot 2025-05-07 113001.png](/api/v1/media/86968101ddaaa35166a220bd74bbfe928ab31949bdbb1383e9c4e6694becf28f.png)
- Cần nhập mật khẩu mới hai lần để xác nhận.

3. Thanh điều hướng bên trái hỗ trợ truy cập nhanh
![Screenshot 2025-05-07 113754.png](/api/v1/media/952c3b018279b68890c3c9252924f559e10258be0db4f8c83a07a03ebe368338.png)
- `My Profile`: Xem hồ sơ hiện tại.

- `Questions`: Danh sách câu hỏi đã tạo.

- `Inbox`: Hộp thư trao đổi.

 - `Logout`: Đăng xuất khỏi hệ thống.

#Lợi ích của chức năng chỉnh sửa

- Cập nhật thông tin cá nhân dễ dàng và nhanh chóng

- Đồng bộ thông tin với các plugin khác trong hệ thống

- Giúp đảm bảo bảo mật thông tin nhờ xác thực email và thay đổi mật khẩu

- Tăng tính chuyên nghiệp qua việc bổ sung liên kết website và avatar