<!--
Mirrored from official marketplace documentation.
Source: https://ezyplatform.com/market/items/ezydefence/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-danh-sach-den
API: https://ezyplatform.com/api/v1/projects/ezydefence/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-danh-sach-den/markdown?lang=vi
Plugin: ezydefence | Fetched: 2026-11-30 | Lang: vi
Do not edit by hand — rerun target/mirror_official_docs.py to refresh.
-->

# Mô tả chi tiết tính năng quản lý Danh sách đen

Tính năng Danh sách đen (Blacklist) giúp bạn chặn các địa chỉ IP gây hại hoặc nghi ngờ tấn công website, bảo vệ hệ thống khỏi những truy cập không mong muốn. Tính năng này đặc biệt hữu ích trong việc chống spam, bot độc hại hoặc hành vi đáng ngờ. 

#Truy cập tính năng Danh sách đen

- Đăng nhập vào hệ thống quản trị EzyPlatform.

- Mở module EzyDefence từ thanh menu bên trái.

- Chọn Danh sách đen trong danh mục hiển thị.

![Screenshot 2025-05-05 231908.png](/api/v1/media/7778e50b91bcf49351b6315f6d5c68c7102ac0d786000969b6870f51728be5bd.png)

##Các trường thông tin chính
Giao diện chính hiển thị một bảng liệt kê các IP đang bị chặn, gồm các cột sau:
![Screenshot 2025-05-06 171055.png](/api/v1/media/5ab3798fd5ee6d827689c61bd5d8ffe93788cb068c3e727d0837264922d93eb2.png)
- Id: Mã định danh duy nhất cho mỗi IP trong hệ thống
- Địa chỉ IP: IP đang bị chặn 
- Bị khoá bởi: Tên người dùng hoặc hệ thống đã thực hiện hành động chặn
- Bị khoá lúc: Thời điểm IP bắt đầu bị chặn
- Bị khoá đến khi: Thời điểm IP hết thời gian bị chặn (có thể để mãi mãi nếu cần)
- Các hành động: ✏️ để chỉnh sửa, 🗑️ để xoá IP khỏi danh sách

#Hướng dẫn sử dụng tính năng
##Thêm một IP vào danh sách đen
Để chặn một IP thủ công:
![Screenshot 2025-05-06 173255.png](/api/v1/media/87a10f977bbaa023e85a3d53062d9a28ef3ea539d855dff0defed6212f0967c4.png)
Nhấn nút “Thêm mới” (nút màu xanh có biểu tượng dấu cộng).

Hộp thoại thêm IP hiện ra, bạn cần nhập:

- Địa chỉ IP: Nhập chính xác địa chỉ IP cần chặn. Có thể nhập unknown nếu không xác định được IP cụ thể.

- Khoảng thời gian: Khoảng thời gian IP bị chặn (viết tắt theo định dạng)

Nhấn Lưu để hoàn tất thêm mới.

🔐 Lưu ý: Việc thêm IP vào danh sách đen sẽ ngăn truy cập hoàn toàn từ địa chỉ đó vào hệ thống, kể cả các API nếu hệ thống được cấu hình như vậy.

##Chỉnh sửa thông tin IP đã chặn
![Thiết kế chưa có tên (20).png](/api/v1/media/3bb99372db63102fff66cbe2aa99057ab06962b771e40eb41b981836dd6d71ee.png)
- Tìm IP cần chỉnh sửa trong bảng.

- Nhấn biểu tượng bút chì (✏️) tại dòng tương ứng.
![Screenshot 2025-05-06 174220.png](/api/v1/media/27cefb3eb394fa63315d366b8adf1b3492503e8c72383431fc7ee7a221c21df6.png)
- Cập nhật các thông tin cần thay đổi (thời gian, IP, ghi chú…).

- Nhấn Lưu để lưu lại thay đổi

## Xoá IP khỏi danh sách đen
![Thiết kế chưa có tên (21).png](/api/v1/media/0243d21f0da957c1dd0931ca98482c773a63d216718dc877fb4d487b8da92b45.png)
- Xác định IP cần xoá trong bảng.

- Nhấn biểu tượng thùng rác (🗑️) để xoá IP khỏi danh sách đen.

- Xác nhận khi hệ thống hỏi để hoàn tất việc xoá.

⚠️ Cảnh báo: Sau khi xoá, IP sẽ có thể truy cập lại hệ thống nếu không có chặn bổ sung.

##Tìm kiếm nhanh địa chỉ IP
![Thiết kế chưa có tên (22).png](/api/v1/media/f794347cd8bd50acae5a378c7f0970f407765a96987a720227583855d92b0789.png)
- Sử dụng ô Tìm kiếm: Từ khoá ở phía trên bên phải bảng.

- Nhập một phần hoặc toàn bộ địa chỉ IP, người chặn hoặc ghi chú để lọc nhanh.

📌 Một số lưu ý quan trọng

- Không nên chặn nhầm các IP quản trị – điều này có thể khiến bạn mất quyền truy cập.

- Bạn có thể quản lý các IP tin cậy tại phần Danh sách trắng.

- Việc chặn IP nên thực hiện dựa trên log truy cập, hệ thống phát hiện tự động hoặc các hành vi cụ thể như brute-force, spam, DDoS...