<!--
Mirrored from official marketplace documentation.
Source: https://ezyplatform.com/market/items/ezyarticle/docs/mo-ta-chi-tiet-tinh-nang-lich-su-bai-viet
API: https://ezyplatform.com/api/v1/projects/ezyarticle/docs/mo-ta-chi-tiet-tinh-nang-lich-su-bai-viet/markdown?lang=vi
Plugin: ezyarticle | Fetched: 2026-11-30 | Lang: vi
Do not edit by hand — rerun target/mirror_official_docs.py to refresh.
-->

# Mô tả chi tiết tính năng lịch sử bài viết

Trong quá trình vận hành nội dung, việc theo dõi lịch sử chỉnh sửa là yếu tố quan trọng giúp người quản trị biết được ai đã cập nhật bài viết, vào thời điểm nào và có thay đổi gì.
Tính năng “Lịch sử bài viết” trên EzyPlatform cho phép bạn xem lại các phiên bản trước của bài viết, thuận tiện trong việc kiểm tra, so sánh và khôi phục nội dung khi cần thiết.

#Bước 1: Truy cập danh sách bài viết

Từ menu bên trái, chọn: `Các bài viết → Danh sách`

![Screenshot 2025-10-10 232636.png](/api/v1/media/bea471a2559730299251b09d9234e805b8dd02a5d88cd2f8de726b2c0f65e78e.png)

- Danh sách tất cả bài viết đã được tạo hoặc xuất bản sẽ hiện ra.
- Tại đây, bạn có thể tìm kiếm bài viết muốn xem lịch sử bằng từ khóa, tiêu đề hoặc ID.
- Sau khi xác định bài viết cần kiểm tra, nhấn vào biểu tượng ✏️ (chỉnh sửa) để mở trang chi tiết của bài viết.

#Bước 2: Mở giao diện chỉnh sửa bài viết và xem lịch sử

Khi đã truy cập vào bài viết, bạn sẽ được đưa đến trình chỉnh sửa bài viết (Editor).

![Screenshot 2025-10-10 231928.png](/api/v1/media/da0b80a35c74fb39992c18ee742eb4f6460f9da25350286ec08852049970f23e.png)

Cuộn xuống cuối trang, bạn sẽ thấy phần “Lịch sử” – nơi hiển thị toàn bộ thông tin các lần cập nhật trước đó, bao gồm:

- 🆔 ID: Mã định danh của từng phiên bản.

- 👤 Được cập nhật bởi: Tên tài khoản đã thực hiện chỉnh sửa.

- 📝 Tiêu đề: Tiêu đề bài viết tại thời điểm chỉnh sửa.

- 📄 Kiểu & loại nội dung: Cho biết bài viết ở dạng HTML, Markdown hoặc bài blog.

- 📅 Thời gian tạo / cập nhật: Hiển thị chính xác thời điểm thay đổi được ghi nhận.

- ✅ Trạng thái: Cho biết phiên bản đó đã xuất bản (Published), nháp (Draft) hay đã lên lịch (Scheduled).

- 👁️ Các hành động: Biểu tượng con mắt 👁️ cho phép bạn xem lại nội dung của phiên bản cũ ngay trên trình duyệt.

![Untitled design (2).png](/api/v1/media/590d6d5a851052c51b2c7ec2f76f41a9ec371e1a4e14c15a3ad44b0f25633b7f.png)

Sau khi chọn bài cần kiểm tra, bạn sẽ được đưa đến trang “Lịch sử bài viết” – nơi hệ thống hiển thị toàn bộ thông tin chi tiết về phiên bản được lưu gần nhất.

Phần này bao gồm các trường thông tin chính:

- 🆔 Mã bài viết: ID định danh duy nhất của bài.

- ⚙️ Quyền ưu tiên: Thứ tự ưu tiên hiển thị trong hệ thống.

- 🌐 Ngôn ngữ: Ngôn ngữ hiện tại của bài viết.

- 🧩 Được cập nhật bởi: Tên người dùng (ví dụ: youngmonkeys) đã chỉnh sửa nội dung.

- 🕓 Thời gian cập nhật: Thời điểm lưu lại bản chỉnh sửa.

- 🧱 Loại bài viết & loại nội dung: Cho biết bài ở dạng Bài viết (HTML), Blog, hay Markdown.

- 🏷️ Tiêu đề: Hiển thị tiêu đề tại thời điểm phiên bản được lưu.

Ngay bên dưới là vùng “Nội dung”, hiển thị toàn bộ mã HTML hoặc văn bản gốc của bài viết tại phiên bản đó.
Bạn có thể cuộn xuống để xem chi tiết từng đoạn, bao gồm cả tiêu đề, đoạn văn và các thẻ HTML được hệ thống lưu tự động.

![Screenshot 2025-10-13 165509.png](/api/v1/media/d44efbdb491961ada397ca48000bf43abc54fca77fdf5d3e03e6db1a88985a13.png)

![Screenshot 2025-10-13 165521.png](/api/v1/media/4d9539ae378e8ba67c5b0653254d3dce8e4f0da6482d79f03e26106b28b11006.png)
#Cách sử dụng hiệu quả phần “Lịch sử”

- Bạn có thể so sánh nội dung giữa các lần cập nhật để kiểm tra thay đổi.

- Trường hợp nội dung bị chỉnh sửa sai, bạn có thể sao chép lại nội dung từ phiên bản cũ và khôi phục thủ công.

- Hệ thống ghi nhận toàn bộ lịch sử tự động, không cần thao tác kích hoạt.

- Mỗi bài viết có thể lưu nhiều phiên bản — giúp đảm bảo tính minh bạch và an toàn nội dung.

#Lưu ý

- Lịch sử chỉ hiển thị đối với bài viết đã từng được lưu hoặc cập nhật ít nhất một lần.

- Khi một bài viết bị xóa hoàn toàn khỏi hệ thống, lịch sử của bài đó cũng sẽ bị xóa theo.

- Người dùng chỉ có quyền xem lịch sử của những bài mà họ có quyền chỉnh sửa hoặc quản lý.

#Tổng kết

Tính năng “Quản lý lịch sử bài viết” giúp đội ngũ biên tập dễ dàng kiểm soát thay đổi nội dung, đảm bảo tính toàn vẹn và trách nhiệm trong quy trình làm việc.
Kết hợp cùng các tính năng khác như Đặt lịch đăng bài và Phân quyền người dùng, đây là một phần quan trọng trong hệ thống quản trị nội dung hiện đại của EzyPlatform.