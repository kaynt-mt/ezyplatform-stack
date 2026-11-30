<!--
Mirrored from official marketplace documentation.
Source: https://ezyplatform.com/market/items/logs-monitor/docs/log-folder-quan-ly-va-tra-cuu-file-log-luu-tru
API: https://ezyplatform.com/api/v1/projects/logs-monitor/docs/log-folder-quan-ly-va-tra-cuu-file-log-luu-tru/markdown?lang=vi
Plugin: logs-monitor | Fetched: 2026-11-30 | Lang: vi
Do not edit by hand — rerun target/mirror_official_docs.py to refresh.
-->

# Log Folder – Quản lý và tra cứu file log lưu trữ

Tính năng Log Folder trong Logs Monitor là nơi lưu trữ toàn bộ các file log đã được hệ thống ghi lại theo từng ngày. Thay vì xem log theo thời gian thực như ở Console, đây là nơi bạn tra cứu lịch sử hoạt động của hệ thống, tìm kiếm nguyên nhân sự cố đã xảy ra trong quá khứ, hoặc tải về file log để phân tích chuyên sâu.
![Screenshot 2026-05-13 153858.png](/api/v1/media/05832d97f810a5798a0745c39294c4345ea7b7b27b235da482b96bb99cb15a0f.png)

#Giao diện danh sách file log
Danh sách hiển thị tất cả các file log hiện có trên máy chủ, sắp xếp theo thời gian chỉnh sửa gần nhất, bao gồm ba cột thông tin chính:
![Thiết kế chưa có tên (10).png](/api/v1/media/7ea9f8cbf63585242f09e9e3a8c21207eb0fcd68037f87437dfc9491f9473e43.png)
- File Name: Tên file log, phản ánh loại server và ngày tạo. Ví dụ: `web-server.log.2026-05-12`,`admin-server.log.2026-05-11.`
- File Size: Dung lượng file, giúp ước lượng mức độ hoạt động của hệ thống trong ngày đó.
- Last Modified: Thời điểm file được ghi lần cuối – thường trùng với thời điểm kết thúc ngày hoạt động (gần 11:59 PM) đối với các file log cũ.
**Quy tắc đặt tên file log**
Hệ thống tự động tạo và đặt tên file log theo chuẩn sau:
<table cellpadding="10" class="mb-3">
    <thead>
        <tr>
            <th>Tên file</th>
            <th>Ý nghĩa</th>
        </tr>
    </thead>
    <tbody>
        <tr>
            <td>admin-server.log</td>
            <td>Log hiện tại của Admin server (đang chạy)</td>
        </tr>
        <tr>
            <td>web-server.log</td>
            <td>Log hiện tại của Web server (đang chạy)</td>
        </tr>
        <tr>
            <td>admin-server.log.2026-05-12</td>
            <td>Log Admin server của ngày 12/05/2026</td>
        </tr>
        <tr>
            <td>web-server.log.2026-05-11</td>
            <td>Log Web server của ngày 11/05/2026</td>
        </tr>
    </tbody>
</table>

Các file không có ngày ở cuối là file đang được ghi, tức log của ngày hôm nay. Khi sang ngày mới, hệ thống tự động đổi tên file cũ và tạo file mới.

#Tìm kiếm file log
Phía trên danh sách có hai ô tìm kiếm:
- File Name (Tên file): Nhập từ khóa để lọc theo tên file. Ví dụ: gõ admin để chỉ hiển thị các file log của Admin server, hoặc 2026-05-10 để tìm log của một ngày cụ thể.
- File Content (Nội dung file): Nhập từ khóa để tìm kiếm trong nội dung bên trong các file log. Hữu ích khi bạn biết thông điệp lỗi hoặc tên endpoint cần tìm nhưng không nhớ log đó nằm ở ngày nào.
![Thiết kế chưa có tên (9).png](/api/v1/media/b4beee1f2173986c395e2f4ab6840da96cb1d875e3f4a18013fbe01e06013fd6.png)
#Lưu ý
- Số lượng file log được giữ lại phụ thuộc vào cấu hình tại mục Settings → Log Files. Khi vượt giới hạn, các file cũ nhất sẽ tự động bị xóa.
- Khi cần điều tra sự cố xảy ra vào một ngày cụ thể, hãy tìm đúng file log của ngày đó thay vì dò trong Console – sẽ nhanh và chính xác hơn nhiều.
- File log hiện tại (admin-server.log, web-server.log) có thể vẫn đang được ghi – nội dung có thể chưa đầy đủ so với cuối ngày.
- Nếu dung lượng một file log bất thường lớn (ví dụ vài chục MB), đó có thể là dấu hiệu hệ thống gặp sự cố liên tục trong ngày đó và cần được kiểm tra thêm.