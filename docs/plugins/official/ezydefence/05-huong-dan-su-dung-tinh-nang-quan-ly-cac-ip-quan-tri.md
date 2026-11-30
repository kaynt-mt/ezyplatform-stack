<!--
Mirrored from official marketplace documentation.
Source: https://ezyplatform.com/market/items/ezydefence/docs/huong-dan-su-dung-tinh-nang-quan-ly-cac-ip-quan-tri
API: https://ezyplatform.com/api/v1/projects/ezydefence/docs/huong-dan-su-dung-tinh-nang-quan-ly-cac-ip-quan-tri/markdown?lang=vi
Plugin: ezydefence | Fetched: 2026-11-30 | Lang: vi
Do not edit by hand — rerun target/mirror_official_docs.py to refresh.
-->

# Hướng dẫn sử dụng tính năng quản lý Các IP quản trị

Tính năng "Các IP quản trị" trong EzyDefence cho phép giới hạn truy cập vào trang quản trị của hệ thống chỉ đối với những địa chỉ IP cụ thể do bạn chỉ định. Khi bật tính năng này và có ít nhất một IP được thêm vào, thì chỉ những IP trong danh sách mới truy cập được trang admin.

#Truy cập tính năng Các IP quản trị

- Đăng nhập vào hệ thống quản trị EzyPlatform.
- Mở module EzyDefence từ thanh menu bên trái.
- Chọn Các IP quản trị trong danh mục hiển thị.

![Screenshot 2025-05-05 231908.png](/api/v1/media/7778e50b91bcf49351b6315f6d5c68c7102ac0d786000969b6870f51728be5bd.png)

##Các trường thông tin chính
![Screenshot 2025-05-05 235426.png](/api/v1/media/827389a8648d123335d88ee4168900d1862dc4d32b7ff2e462edcbb7ac7d0437.png)
- `"#"`: Số thứ tự (tự động tăng dần theo từng dòng IP).
- IP: Địa chỉ IP được phép truy cập vào trang quản trị. Có thể là một địa chỉ đơn lẻ hoặc nhiều địa chỉ cùng lúc.
- Ghi chú: Thông tin mô tả thêm về IP, ví dụ: “IP văn phòng”, “Admin kỹ thuật”, v.v. – giúp dễ phân loại và quản lý.
- Các hành động: Gồm các nút thao tác như Sửa, Xoá để cập nhật hoặc gỡ bỏ IP khỏi danh sách.

#Hướng dẫn sử dụng tính năng

##Thêm IP quản trị mới

Bước 1: Nhấn nút "Thêm mới"

- Giao diện thêm IP sẽ hiện lên:
![Screenshot 2025-05-06 181927.png](/api/v1/media/edb8f43879eef91ade1dc8feb940a38df2b7f355a1ea843ee0d357971132fc5d.png)

Bước 2: Nhập thông tin

- Ghi chú: (không bắt buộc) – ghi chú giúp bạn nhận biết IP thuộc ai hoặc dùng để làm gì.

- Danh sách IP: nhập một hoặc nhiều địa chỉ IP cách nhau bằng dấu phẩy ,.

Bước 3: Nhấn "Thêm"

- IP sẽ được thêm vào danh sách và có hiệu lực ngay lập tức. Các IP không có trong danh sách sẽ không còn quyền truy cập vào trang quản trị.

##Xoá hoặc chỉnh sửa IP

- Nhấn vào biểu tượng Xoá hoặc Chỉnh sửa tương ứng tại dòng IP cần thao tác.

- Việc xoá IP đồng nghĩa với việc gỡ bỏ quyền truy cập admin của IP đó.

##Tìm kiếm IP
![Thiết kế chưa có tên (23).png](/api/v1/media/7415887324e5688c4f1d0a27e6650645341652d896b9eb25422e85540e013172.png)
- Sử dụng ô Tìm kiếm: Từ khoá ở phía trên bên phải bảng.
- Nhập một phần hoặc toàn bộ địa chỉ IP, ghi chú để lọc nhanh.