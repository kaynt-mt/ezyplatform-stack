<!--
Mirrored from official marketplace documentation.
Source: https://ezyplatform.com/market/items/ezyarticle/docs/dat-lich-len-bai-cho-bai-dang
API: https://ezyplatform.com/api/v1/projects/ezyarticle/docs/dat-lich-len-bai-cho-bai-dang/markdown?lang=vi
Plugin: ezyarticle | Fetched: 2026-11-30 | Lang: vi
Do not edit by hand — rerun target/mirror_official_docs.py to refresh.
-->

# Đặt lịch lên bài cho bài đăng

Trong quá trình quản lý nội dung, việc đăng bài đúng thời điểm là yếu tố quan trọng giúp bạn tiếp cận đúng đối tượng người đọc và tối ưu hiệu quả truyền thông. Hiểu được nhu cầu đó, EzyPlatform cung cấp tính năng đặt lịch đăng bài – cho phép bạn chủ động lên kế hoạch và tự động xuất bản nội dung vào thời điểm mong muốn, mà không cần phải thao tác thủ công.

Bài viết này sẽ hướng dẫn bạn chi tiết cách sử dụng tính năng này một cách hiệu quả.
#Bước 0: Kích hoạt tính năng đặt lịch bài viết (chỉ thực hiện 1 lần)
Truy cập Cài đặt → Danh sách, tìm dòng:

`ezyarticle_schedule_post_status_appender = true`
Nếu chưa có, nhấn “Thêm mới”, đặt:

- Tên: ezyarticle_schedule_post_status_appender

- Giá trị: true

- Kiểu: Boolean
✅ Sau khi bật, hệ thống sẽ cho phép bạn đặt lịch đăng bài trong trình soạn thảo.
![Thiết kế chưa có tên (3).png](/api/v1/media/efcefe92c66cb77997d525566a5deb5e760318996ef3af01156bcaaae214cf47.png)
#Bước 1: Truy cập khu vực tạo hoặc chỉnh sửa bài viết
![Screenshot 2025-06-23 171327.png](/api/v1/media/35461f6801aeebda661c26bb471b60288afade7f3f1b2a7f1dd6ab11a64ec462.png)
- Vào menu bên trái → Các bài viết → chọn Tạo (hoặc chọn biểu tượng ✏️ để chỉnh sửa bài viết đã có).

- Bạn sẽ được đưa đến trang soạn bài viết.

#Bước 2: Mở tùy chọn “Lịch đăng bài”
![Thiết kế chưa có tên (2).png](/api/v1/media/b5eb873ff085dbf8a79bd64e7292b757ec8fc3cfc5a7b5d5bbad39ba9ca9e682.png)
- Ở khung bên phải (hoặc bên dưới với màn hình nhỏ), tìm mục Lịch đăng bài (biểu tượng lịch 📅).

- Nhấn vào để mở bảng chọn ngày & giờ.

#Bước 3: Chọn ngày giờ đăng bài
![Thiết kế chưa có tên (1).png](/api/v1/media/aec3b36c637e179bd2f694d05a34dedc464a319f0fb1b42b6fc79341a0b6037e.png)
Giao diện lịch sẽ hiện ra:

- Chọn ngày trong tháng từ lịch thả xuống.

- Chọn giờ và phút bằng cách chọn số trong hai ô bên dưới.

Ví dụ: để bài viết được đăng vào 23/06/2025 lúc 17:13, bạn chọn ngày 23 và thời gian tương ứng như hình minh họa bạn gửi.

#Bước 4: Đặt trạng thái bài viết là “Đặt lịch”

- Trong mục Trạng thái, chọn Scheduled hoặc Đặt lịch.

Nếu để là “Draft” hoặc “Published”, bài sẽ không theo lịch hẹn.

#Bước 5: Lưu lại bài viết

- Nhấn Lưu hoặc Cập nhật ở góc trên/bên dưới để hoàn tất cài đặt.

#Lưu ý:

- Hệ thống sẽ tự động đăng bài đúng ngày giờ đã cài.

- Bạn có thể chỉnh sửa thời gian bất kỳ trước thời điểm bài được xuất bản.

- Chức năng này rất phù hợp để lên kế hoạch nội dung định kỳ (VD: đăng vào cuối tuần, dịp lễ, giờ cao điểm…).