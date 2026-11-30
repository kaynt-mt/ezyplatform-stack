<!--
Mirrored from official marketplace documentation.
Source: https://ezyplatform.com/market/items/ezydelivery/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-cac-dich-vu-van-chuyen
API: https://ezyplatform.com/api/v1/projects/ezydelivery/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-cac-dich-vu-van-chuyen/markdown?lang=vi
Plugin: ezydelivery | Fetched: 2026-11-30 | Lang: vi
Do not edit by hand — rerun target/mirror_official_docs.py to refresh.
-->

# Mô tả chi tiết tính năng quản lý các dịch vụ vận chuyển

Tính năng `quản lý dịch vụ vận chuyển` cho phép quản trị viên cấu hình, theo dõi, và tối ưu hóa các nhà cung cấp dịch vụ vận chuyển trong hệ thống. Nhằm cung cấp danh sách và tùy chọn quản lý các dịch vụ như GHTK, VIETTEL_POST. Trong phần tính năng này, cũng có sự liên kết giữa tính năng `quản lý đơn hàng chưa xác định và các tính năng khác` để đảm bảo quá trình xử lý đơn hàng diễn ra mượt mà, an toàn và hiệu quả. Từ việc quản lý thông tin đơn hàng chưa xác định, quản lý quyền truy cập của người dùng, đến cấu hình và sử dụng dịch vụ vận chuyển, tất cả đều góp phần tối ưu hóa quy trình giao nhận và nâng cao chất lượng dịch vụ.
# Giao diện hiển thị danh mục các dịch vụ vận chuyển
![giao diện hiển thị dvvc.png](/api/v1/media/9243080e6d2afde12f0c96138c9027fe2af209da021859abb118400fc61afc16.png)
-`"#"`: Số thứ tự.
-Logo: Hiển thị biểu tượng của dịch vụ (hiện là placeholder).
-Mã: Mã định danh (ví dụ: GHTK, VIETTEL_POST).
-Tên: Tên đầy đủ của dịch vụ.
-Mặc định: Dropdown "Lựa chọn" để đặt dịch vụ mặc định.
-Trạng thái: "Chưa kích hoạt" hoặc "Đã kích hoạt" (màu xanh), cho biết tình trạng hoạt động.
-Cập nhật lần: Thời gian cập nhật gần nhất (ví dụ: 2025-03-21 09:35:06).
-Các hành động: Biểu tượng chỉnh sửa/xuất bản/xóa
# Hướng dẫn sử dụng

-Đối với phần tính năng này trên hệ thống không hỗ trợ sẵn nút thêm mới chỉ cung cấp sẵn các dịch vụ đã được cài đặt mà bắt buộc người dùng phải tự viết code thêm để thêm mới dịch vụ khi dịch vụ cung cấp sẵn không có hỗ trợ phần dịch vụ cần thêm.Ngoài ra, bạn có thể tham khảo theo bài viết 
-Tại tính năng này, người dùng có thể xem chi tiết và sửa thông tin về dịch vụ cụ thể: ` tên, phiên bản, logo,băng rôn, loại tiền phí vận chuyển, phí vận chuyển tối thiểu, đường dẫn dịch vụ, đường dẫn API dịch vụ, khóa bí mật, trạng thái,...`
![xem chi tiết dvvc.png](/api/v1/media/ce277a9826603433c0f33d0dd476ccd86094ee803a759ec106368f1c27975916.png)
![chỉnh sửa tt dvvc.png](/api/v1/media/e0de86dfdab065ae2800e6b2952b1ff421de798cdb338eebb5ac123163871a8e.png)
# Lưu ý

-Cập Nhật Thông Tin: Đảm bảo logo và thông tin dịch vụ chính xác để dễ nhận diện.
-Kiểm Tra Trạng Thái: Xác minh dịch vụ đang hoạt động trước khi gán cho đơn hàng.
-Quản Lý Dịch Vụ Mặc Định: Chỉ chọn một dịch vụ mặc định để tránh xung đột.
-Theo Dõi Cập Nhật: Kiểm tra cột "Cập nhật lần" để biết thời gian chỉnh sửa gần nhất, hỗ trợ quản lý thay đổi.