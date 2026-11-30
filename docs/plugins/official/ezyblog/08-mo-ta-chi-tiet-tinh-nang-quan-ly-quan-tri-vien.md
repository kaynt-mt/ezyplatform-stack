<!--
Mirrored from official marketplace documentation.
Source: https://ezyplatform.com/market/items/ezyblog/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-quan-tri-vien
API: https://ezyplatform.com/api/v1/projects/ezyblog/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-quan-tri-vien/markdown?lang=vi
Plugin: ezyblog | Fetched: 2026-11-30 | Lang: vi
Do not edit by hand — rerun target/mirror_official_docs.py to refresh.
-->

#Mô tả chi tiết tính năng quản lý quản trị viên
Tính năng Quản lý Quản trị viên trong theme EzyBlog cho phép hệ thống kiểm soát và tổ chức hoạt động của các tài khoản quản trị một cách rõ ràng, minh bạch và hiệu quả. Đây là một thành phần quan trọng giúp đảm bảo tính bảo mật, phân quyền hợp lý và quản lý người dùng nội bộ dễ dàng.

#Các tính năng chính
##Quản lý danh sách quản trị viên
![Screenshot 2025-04-12 112137.png](/api/v1/media/41583c6a24e26d2312fe2d0b2937c93cc7dac74c01a4fade1fff30e18dc7faa4.png)
###Giao diện tổng quan danh sách quản trị viên

- Thêm mới quản trị viên (nút Thêm mới ở trên cùng).
- Tìm kiếm nhanh theo từ khóa, tên đăng nhập, tên hiển thị…
- Lọc trạng thái: Hiển thị theo Tất cả, Đã kích hoạt, hoặc Được lưu trữ.
###Các trường thông tin chính

- `"#"`: Số thứ tự.
- Tên đăng nhập: Liên kết đến hồ sơ của quản trị viên. Có thể click vào để xem chi tiết.
- Email: Địa chỉ email được đăng ký với tài khoản (được làm mờ trong ảnh vì lý do bảo mật).
- Tên hiển thị: Tên đầy đủ của người dùng, hiển thị khi tương tác trong hệ thống.
- Điện thoại: Số điện thoại của người dùng.
- Trạng thái: Hiển thị tình trạng tài khoản: Đã kích hoạt hoặc Được lưu trữ.
- Tạo lúc: Thời gian tài khoản được tạo ra.
- Các hành động: Xem, chỉnh sửa, xóa hoặc kích hoạt.
###Hướng dẫn sử dụng

1. Tìm kiếm và lọc: 
![1 (14).png](/api/v1/media/9a5fdbeb502cd69d0b5e9e3747f2f132578b429dfe19b61120f24d393f023423.png)
- Sử dụng thanh Tìm kiếm để tìm nhanh theo từ khoá (tên đăng nhập, email…).
- Lọc theo Trạng thái để phân biệt tài khoản đã kích hoạt và lưu trữ.
2. Sửa danh sách:
![1 (15).png](/api/v1/media/1da1c40fada0ec9f38b167f28040cc09f81718ce55e531e3b679541574b34b3a.png)
Click vào biểu tượng cây bút (biểu tượng chỉnh sửa).
Giao diện chỉnh sửa hiện ra, bạn có thể cập nhật:

- Tên hiển thị
- Email
- Mật khẩu mới (nếu cần)
- Trạng thái tài khoản (kích hoạt / lưu trữ)
- Quyền truy cập

Nhấn Gửi đi để hoàn tất.
![Screenshot 2025-04-12 113847.png](/api/v1/media/5a8efebf5c3da290d3efd08bdc73606eac9a88b7a219c0a847437e46c5bd73a1.png)
3. Xóa danh sách:
![1 (16).png](/api/v1/media/2a51459d6c11477370052d340678b289935c0ca8fdb1f4897b98f734d15bfb14.png)
- Trong danh sách quản trị viên, tìm người muốn xóa.
- Click vào biểu tượng thùng rác 🗑
- Xác nhận hành động xóa khi hệ thống hỏi.

##Quản lý các quyền
![Screenshot 2025-04-13 135840.png](/api/v1/media/320b6d1ba6a0e2988602e674da2e7d8845ed2f58dce350170353beb74a447779.png)
### Giao diện tổng quan danh sách quản trị viên

- Thêm mới các quyền (nút Thêm mới ở trên cùng).
- Tìm kiếm nhanh theo từ khóa, tên đăng nhập, tên hiển thị…

###Các trường thông tin chính

- `"#"` : Số thứ tự.
- Tên: định danh hệ thống (VD: super_admin, editor)
- Tên hiển thị: tên dễ đọc hiển thị cho người dùng (VD: Super Administrator, Editor)
- Quyền ưu tiên: số nhỏ hơn nghĩa là mức độ quyền cao hơn
- Số quản trị viên đang sử dụng quyền đó
- Thời gian tạo
- Các hành động (xem, xóa)

###Hướng dẫn sử dụng

1. Thêm quyền mới:
![1 (18).png](/api/v1/media/c22054080f79799b4458d2225a621f0b4e92597e0cc03d8f597a9485f1084cd5.png)

Click nút Thêm mới (màu xanh dương) ở đầu trang.

Giao diện thêm quyền hiện ra:

- Tên (slug): Nhập tên không dấu, viết liền (VD: content_admin)

- Tên hiển thị: Tên mô tả rõ ràng (VD: Quản lý nội dung)

- Quyền ưu tiên: Nhập số, thấp là ưu tiên cao (0 là quyền cao nhất)

Nhấn Lưu để tạo quyền.

![Screenshot 2025-04-13 140919.png](/api/v1/media/744e30ef3dfdf1803d8eff3f94739efd0921af82a1edcf1eaaf4c29c2a9568e1.png)

2. Xem & Sửa quyền
![1 (19).png](/api/v1/media/bd1d222afabeac10d01d3d1dc4b7460ed859273c017d37e47fb94f62888a9d7d.png)
- Tại danh sách quyền, tìm dòng bạn muốn sửa.
- Click biểu tượng 👁 ở cột “Các hành động” để mở chi tiết quyền.
- Ở giao diện chi tiết: Bạn có thể cập nhật tên hiển thị hoặc quyền ưu tiên.
![1 (20).png](/api/v1/media/1421f06286ad7ff68e31af43e41de1d07d69be5958facfa4bcfb626664611e7d.png)
![Screenshot 2025-04-13 163140.png](/api/v1/media/dc696b0e5cc77715f6ecf06ae68084b62b622654245e1039ff8956a991fe43e0.png)
- Nhấn Sửa để cập nhật.

3. Xóa quyền
![1 (21).png](/api/v1/media/640e40f72c73d44d7bda02324bbbf64b39dd6adfaf25e25cca1b2c9a350a45dc.png)
- Click biểu tượng thùng rác 🗑 ở cột “Các hành động”.
- Hệ thống sẽ hiện cảnh báo xác nhận.
- Nhấn Xác nhận để xoá nếu quyền đó chưa được gán cho ai.

##Quản lý thêm mới
![Screenshot 2025-04-13 164001.png](/api/v1/media/ceff8faddae24de18c54a8a2a8d6c2813abf0ac4e5b9ed0f4f5449d707158190.png)
###Các trường thông tin chính

- Tên đăng nhập: Tên tài khoản để đăng nhập hệ thống (viết liền, không dấu)
- Email: Email liên hệ và xác minh (đảm bảo hợp lệ)
- Tên hiển thị: Tên sẽ hiện trên giao diện quản trị (VD: Nguyễn Văn A)
- Điện thoại: Số điện thoại quản trị viên
- Website: Trang web cá nhân (nếu có)
- Mật khẩu: Mật khẩu truy cập hệ thống
- Nhập lại mật khẩu	: Nhập lại đúng mật khẩu trên
- Các quyền: Chọn 1 hoặc nhiều quyền để gán cho người dùng mới

###Hướng dẫn sử dụng

**1. Mật khẩu**

Bạn có thể tự nhập mật khẩu hoặc nhấn nút “Ngẫu nhiên” để hệ thống tạo một mật khẩu mạnh tự động.

Khi tạo mật khẩu thủ công, hãy dùng:

- Ít nhất 8 ký tự

- Gồm chữ hoa, chữ thường, số và ký tự đặc biệt

**2. Gán quyền quản trị**

- Ở phần “Các quyền” bên dưới, giữ Ctrl (hoặc Cmd trên Mac) để chọn nhiều quyền.

- Có thể bấm nút “Thêm mới quyền” để mở nhanh trang tạo quyền nếu chưa có quyền phù hợp.

**3. Gửi và tạo tài khoản**

Sau khi điền đầy đủ thông tin:

Bấm nút Gửi đi (màu xanh dương).

Hệ thống sẽ:

- Kiểm tra các trường bắt buộc

- Hiển thị thông báo thành công hoặc lỗi

Sau khi tạo, người quản trị viên mới sẽ có thể đăng nhập hệ thống ngay.

##Quản lý hồ sơ quản trị viên
###Quản lý thông tin chung của quản trị viên
![Screenshot 2025-04-13 164910.png](/api/v1/media/b42c0ae158b3b22f5d55c462bf7f11aeed5fa95fc4a071cb3fbc6c30548887e8.png)

- Ảnh đại diện: Hiển thị hình ảnh nhận diện tài khoản. Có thể cập nhật bằng nút “Thêm”.
- ID & UUID: Mã định danh nội bộ của hệ thống (UUID là duy nhất toàn hệ thống).
- Tên đăng nhập: Tên tài khoản dùng để đăng nhập vào hệ thống.
- Tên hiển thị: Tên sẽ được hiển thị công khai (ví dụ: Nguyễn Thị Quỳnh Mai).
- Email / Điện thoại / Website: Thông tin liên hệ của quản trị viên.
- Cho phép truy cập tất cả media	: Nếu bật, quản trị viên có thể truy cập toàn bộ thư viện media.
- Cho phép truy cập tất cả bài viết: Nếu bật, quản trị viên có thể truy cập tất cả nội dung, kể cả không thuộc quyền sở hữu.
- Trạng thái: Đã kích hoạt cho biết tài khoản đang hoạt động bình thường.
- Tạo lúc / Cập nhật lúc: Hiển thị thời gian tạo và cập nhật hồ sơ gần nhất.

###Quản lý danh sách các quyền
Phần này liệt kê các quyền đã được gán cho quản trị viên này.

- Tên quyền: Tên nhóm quyền, ví dụ: DevOps, Editor, Super Administrator…
- Thêm lúc: Thời điểm quyền được gán cho quản trị viên
- Hành động 👁: Biểu tượng con mắt để xem chi tiết nội dung quyền đó

###Quản lý lịch sử hoạt động
![Screenshot 2025-04-13 165513.png](/api/v1/media/00d78bb7726e384d4a35ebf0347f5fd7ac6c1fef18e05d7880901117a367651f.png)
Cho phép tra cứu lịch sử hành động của quản trị viên.

- Từ khóa: Tìm kiếm theo nội dung thao tác
- Phương thức: Lọc theo loại hành động (GET, POST, PUT, DELETE…)
- Khoảng thời gian: Lọc theo mốc thời gian cụ thể (ngày bắt đầu – ngày kết thúc)

###Chỉnh sửa hồ sơ

- Nút "Sửa ✏️" nằm phía trên cùng bên phải.

- Khi nhấn, bạn sẽ được chuyển đến giao diện cập nhật thông tin cá nhân, mật khẩu hoặc ảnh đại diện cho quản trị viên.

##Quản lý hòm thư
![Screenshot 2025-04-13 165751.png](/api/v1/media/1c7f495c3e2c4314972fa5eb1614fc092f1a1b2092502590228fb00027ef4864.png)

###Trường thông tin chính

1. Giao diện chính
- ✅ Checkbox chọn thư: Cho phép chọn 1 hoặc nhiều thư để xử lý hàng loạt
- Cột "Từ": Hiển thị người gửi (ví dụ: hệ thống, người dùng, admin khác…)
- Cột "Tiêu đề": Chủ đề/tóm tắt nội dung thư
- Cột "Thời gian": Thời điểm gửi thư đến hòm thư
- Hành động: Có thể có biểu tượng để xem chi tiết, trả lời hoặc xóa
2. Các thao tác trên hòm thư

- 📩 Đánh dấu đã đọc: Cho phép đánh dấu các thư đã chọn là đã đọc để dễ phân loại.

- 🗑️ Xóa: Xóa các thư đã chọn khỏi hòm thư (có thể xóa hàng loạt).

- 🔁 Phân trang: Nút Trước và Sau dùng để di chuyển qua các trang thư nếu danh sách dài.

###Lưu ý

Tất cả các thông báo nội bộ từ hệ thống, plugin hoặc người dùng sẽ được chuyển vào đây.

Đảm bảo kiểm tra thường xuyên để không bỏ lỡ các cảnh báo quan trọng như:

- Thay đổi phân quyền

- Báo lỗi từ người dùng

- Cập nhật hệ thống hoặc plugin