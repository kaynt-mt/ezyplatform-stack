<!--
Mirrored from official marketplace documentation.
Source: https://ezyplatform.com/market/items/data-backup/docs/huong-dan-quan-ly-cai-dat-tren-admin
API: https://ezyplatform.com/api/v1/projects/data-backup/docs/huong-dan-quan-ly-cai-dat-tren-admin/markdown?lang=vi
Plugin: data-backup | Fetched: 2026-11-30 | Lang: vi
Do not edit by hand — rerun target/mirror_official_docs.py to refresh.
-->

# Hướng dẫn quản lý cài đặt trên Admin

Data Backup trong EzyPlatform cho phép bạn cấu hình toàn bộ quá trình sao lưu và lưu trữ dữ liệu, bao gồm cả sao lưu nội bộ và lưu trữ đám mây AWS S3. Dưới đây là hướng dẫn chi tiết cho từng phần:
![databup.png](/api/v1/media/951e921031177ad03cb111a6d08960418c1967ae5e95fbb0e25a3a0cd37ee594.png)
#Ezyplatform Backup Deletion
Mục đích: Giới hạn số lượng bản backup được giữ lại để tiết kiệm dung lượng.

Keep Number Of Versions (Số phiên bản giữ lại)
➤ Nhập số lượng bản sao lưu muốn giữ (ví dụ: 3).
➤ Nhấn nút Save màu xanh để lưu cấu hình.

#Data Backup Scheduler
Mục đích: Lên lịch backup tự động cho cơ sở dữ liệu MySQL.

Mysql Home:
➤ Đường dẫn chứa file mysqldump. Có thể để trống nếu mysqldump đã được cấu hình trong biến PATH.

Run Time:
➤ Thời gian chạy backup hàng ngày (định dạng HH:mm), ví dụ: 00:00.

Period (day):
➤ Khoảng thời gian lặp lại backup, tính bằng ngày (ví dụ: 1 ngày một lần).

Keep Number Of Versions:
➤ Số lượng bản backup muốn giữ lại (ví dụ: 3).

Các nút chức năng:

Save: Lưu cấu hình.

Stop: Dừng lịch backup hiện tại.

Restart: Khởi động lại lịch backup với cấu hình mới.

# AWS S3 Backup
Mục đích: Đồng bộ bản sao lưu lên kho lưu trữ đám mây AWS S3.

Region:
➤ Chọn khu vực máy chủ AWS, ví dụ: ap-southeast-1.

Access Key:
➤ Mã truy cập AWS IAM để cho phép hệ thống ghi dữ liệu.

Secret Key:
➤ Mã bí mật tương ứng với Access Key.

SQL Bucket Name:
➤ Tên của bucket S3 nơi lưu trữ bản backup, ví dụ: youngmonkeys-@@.Sau khi nhập đủ thông tin, click vào **Save** để xác nhận.

#Lưu ý

Không chia sẻ Access Key và Secret Key công khai.
Giới hạn quyền IAM để chỉ cho phép ghi dữ liệu vào bucket mong muốn.