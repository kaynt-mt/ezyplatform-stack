<!--
Mirrored from official marketplace documentation.
Source: https://ezyplatform.com/market/items/data-backup/docs/bat-dau-nhanh-tao-ban-sao-luu-dau-tien-voi-data-backup
API: https://ezyplatform.com/api/v1/projects/data-backup/docs/bat-dau-nhanh-tao-ban-sao-luu-dau-tien-voi-data-backup/markdown?lang=vi
Plugin: data-backup | Fetched: 2026-11-30 | Lang: vi
Do not edit by hand — rerun target/mirror_official_docs.py to refresh.
-->

# Bắt đầu nhanh: tạo bản sao lưu đầu tiên với Data Backup

Bài này giúp bạn có bản sao lưu cơ sở dữ liệu đầu tiên cho website EzyPlatform bằng plugin Data Backup chỉ trong khoảng 10 phút, sau đó plugin sẽ tự sao lưu theo lịch. Bạn chỉ cần trang quản trị EzyPlatform và một tài khoản quản trị có quyền Data Backup, không cần cài thêm công cụ nào khác.

Plugin hỗ trợ MySQL, MariaDB và PostgreSQL. Khi làm xong các bước dưới đây, bạn sẽ có các bản đầy đủ cơ sở dữ liệu được tạo tự động theo lịch, lưu trên máy chủ và (nếu muốn) trên AWS S3.

#Trước khi bắt đầu
Hãy kiểm tra nhanh hai điều sau để các bước bên dưới chạy suôn sẻ:

- Plugin Data Backup đã được cài và kích hoạt, trong trang quản trị có menu **Data Backup**.
- Máy chủ chạy EzyPlatform có các công cụ cơ sở dữ liệu: `mysqldump` (MySQL), `mariadb-dump` hoặc `mysqldump` (MariaDB), `pg_dump` (PostgreSQL). Nếu chúng không nằm trong biến PATH, bạn cần biết thư mục chứa chúng để nhập ở phần **Đặt lịch sao lưu**.

#Mở trang cài đặt
Trong trang quản trị, chọn **Data Backup > Cài đặt** (Data Backup > Settings).

![Menu Data Backup trong trang quản trị](/api/v1/media/5e5a14cc0039b4146ce104f8c51ffc5a6be101e30da9af0f85a78082fcd7a33f.png)

Nếu website chạy trên nhiều máy chủ, hãy mở trang này qua địa chỉ riêng của máy chủ cần sao lưu (ví dụ subdomain riêng của máy đó), vì cài đặt được lưu riêng trên từng máy chủ.

#Đặt lịch sao lưu
Trong phần **Lịch trình sao lưu dữ liệu** (Data Backup Scheduler), điền các ô sau:

![Phần Lịch trình sao lưu dữ liệu](/api/v1/media/bc4aca7c03f6a21f70234101174b2c33d2570cecf5f8822c36fccf3ab871d370.png)

- **Đường dẫn MySQL** (MySQL Home): bỏ trống nếu công cụ cơ sở dữ liệu đã có trong PATH, ngược lại nhập thư mục chứa chúng, ví dụ `/usr/local/mysql/bin`.
- **Thư mục lưu trữ** (Storage Folder): bỏ trống để dùng thư mục mặc định hiển thị trong ô, hoặc chọn một thư mục trên ổ đĩa còn nhiều dung lượng.
- **Thời gian chạy** (Run Time): giờ sao lưu hằng ngày, nên chọn giờ ít người truy cập, ví dụ `02:00`.
- **Chu kỳ tạo bản đầy đủ cơ sở dữ liệu (ngày)**: `1` để sao lưu mỗi ngày.
- **Giữ số lượng bản đầy đủ cơ sở dữ liệu**: ví dụ `7` để luôn có bản sao lưu của 7 lần gần nhất; các bản cũ hơn được tự động xoá.

Bạn chưa cần đánh dấu **Cho phép sao lưu dữ liệu thời gian thực** ở bước này.

#Lưu và tạo bản sao lưu đầu tiên
Cuộn xuống cuối phần **Lịch trình sao lưu dữ liệu**, bấm **Lưu** (Save), sau đó bấm **Tạo bản đầy đủ cơ sở dữ liệu ngay** (Create database snapshot now) để có bản sao lưu đầu tiên mà không phải chờ tới giờ đã hẹn.

![Các nút Lưu và Tạo bản đầy đủ cơ sở dữ liệu ngay](/api/v1/media/9307590a7e097191e2587ec7bef1e31cd6dfe8ea7590125e6be65d1daaec1dc2.png)

Trong lúc đang tạo, nếu bấm lại nút này bạn sẽ thấy thông báo `Đang tạo bản đầy đủ cơ sở dữ liệu, vui lòng chờ.`. Thời gian tạo phụ thuộc vào dung lượng cơ sở dữ liệu, thường từ vài giây tới vài phút.

#Kiểm tra kết quả
Ngay dưới các nút là phần trạng thái. Bản sao lưu đã thành công khi:

![Phần trạng thái và log công cụ cơ sở dữ liệu](/api/v1/media/b64f9a40753ca675de898e6f5f730f1a18c0ab2deb82a76bc2f7ede1704075f8.png)

- **Bản đầy đủ cơ sở dữ liệu gần nhất** hiển thị mã và thời điểm vừa tạo, ví dụ `20261114101003 - 10:10:03 14/11/2026`.
- **Lỗi gần nhất** là `-`.

Bản sao lưu là tập tin `dump.sql.gz` nằm trong thư mục `<Thư mục lưu trữ>/realtime/database/snapshots/<mã bản đầy đủ>/` trên máy chủ. Từ giờ plugin sẽ tự tạo bản mới theo lịch bạn đã đặt.

Nếu **Lỗi gần nhất** có nội dung, hãy đọc thêm **Log công cụ cơ sở dữ liệu** (bấm **Làm mới** để tải log mới nhất):

- `command not found` hoặc `can not run`: plugin không tìm thấy công cụ cơ sở dữ liệu, hãy nhập **Đường dẫn MySQL** ở phần **Đặt lịch sao lưu**.
- `Access denied`: tài khoản cơ sở dữ liệu của EzyPlatform thiếu quyền đọc dữ liệu, hãy kiểm tra quyền của tài khoản này.

Sau khi sửa, bấm **Lưu** rồi **Tạo bản đầy đủ cơ sở dữ liệu ngay** để thử lại.

#Lưu thêm một bản trên AWS S3 (nên làm)
Bản sao lưu chỉ nằm trên máy chủ sẽ mất theo máy chủ nếu ổ đĩa hỏng hoặc máy chủ bị tấn công. Để an toàn hơn, hãy điền phần **Aws S3** ở cuối trang cài đặt rồi bấm **Lưu**:

![Phần Aws S3](/api/v1/media/8971889a9f37151d4120e9d6ddc613a3c08dc94965b8185f41899b73c4fd79e3.png)

- **Region**: vùng của bucket, ví dụ `ap-southeast-1`.
- **Access Key** và **Khoá bí mật** (Secret Key): của một IAM user có quyền tải lên và xoá đối tượng trong bucket.
- **Tên SQL bucket** (SQL Bucket Name): tên một bucket đã tồn tại.

Từ đó mỗi bản đầy đủ mới được tải lên bucket, và các bản bị xoá trên máy chủ cũng bị xoá khỏi bucket để luôn khớp với số bản bạn giữ lại.

#Tiếp theo
Bạn đã có sao lưu cơ sở dữ liệu tự động hằng ngày. Một vài việc nên làm tiếp:

- Đặt **Giữ số lượng phiên bản** trong phần **Xoá lưu trữ EzyPlatform** để plugin dọn các bản lưu trữ cũ mà EzyPlatform tạo ra mỗi lần cập nhật phiên bản.
- Thỉnh thoảng mở lại trang **Cài đặt** để xem **Bản đầy đủ cơ sở dữ liệu gần nhất** có được tạo đúng lịch không.
- Nếu muốn khôi phục website tới thời điểm chỉ vài giây trước sự cố (cả cơ sở dữ liệu lẫn plugin, theme, media...), hãy bật **Cho phép sao lưu dữ liệu thời gian thực** và dùng công cụ sao lưu ezyplatform-backup để kéo dữ liệu về một máy khác. Hướng dẫn công cụ này sẽ được bổ sung trong một bài riêng.

Ý nghĩa chi tiết của từng ô cài đặt có trong bài [Hướng dẫn quản lý cài đặt trên Admin](/market/items/data-backup/docs/huong-dan-quan-ly-cai-dat-tren-admin).
