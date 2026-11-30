<!--
Mirrored from official marketplace documentation.
Source: https://ezyplatform.com/market/items/ezydelivery/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-cac-don-hang-chua-xac-dinh
API: https://ezyplatform.com/api/v1/projects/ezydelivery/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-cac-don-hang-chua-xac-dinh/markdown?lang=vi
Plugin: ezydelivery | Fetched: 2026-11-30 | Lang: vi
Do not edit by hand — rerun target/mirror_official_docs.py to refresh.
-->

# Mô tả chi tiết tính năng quản lý các đơn hàng chưa xác định

Tính năng `quản lý các đơn chưa xác định` cho phép quản trị viên theo dõi, xử lý, và phân loại các đơn hàng chưa được xác nhận hoặc không rõ thông tin khách hàng/người nhận. Nhằm cung cấp công cụ để quản lý các đơn hàng này một cách hiệu quả.
# Giao diện hiển thị danh mục các đơn hàng chưa xác định
![giao diện các dh ko xd.png](/api/v1/media/8ee7a0ec821476bb60ce9c44c4d722c25e0a4eaf2f8b0630b56d507913642b96.png)
-`"#"`: Số thứ tự của từng đơn hàng, hỗ trợ việc đánh số và theo dõi.
-Mã vận đơn: Mã định danh duy nhất của mỗi đơn hàng, giúp nhận diện và tra cứu nhanh chóng.
-Mã khách hàng: Hiển thị mã khách hàng (trống nếu chưa xác định), cho phép liên kết đơn hàng với thông tin khách hàng khi có dữ liệu bổ sung.
-Trọng lượng (KG): Ghi nhận trọng lượng của đơn hàng, một yếu tố quan trọng trong việc tính toán chi phí vận chuyển hoặc phân bổ phương tiện.
-Nhận lúc: Thời gian đơn hàng được nhận vào hệ thống, hỗ trợ theo dõi tiến trình và ưu tiên xử lý.
-Các hành động: Cung cấp các tùy chọn như xem chi tiết, chỉnh sửa hoặc gán đơn hàng cho khách hàng/người nhận.
# Hướng dẫn sử dụng
![hướng dẫn sd .png](/api/v1/media/1e4c1963d6ced45bb2590c56c515d131bdd928d68e718e97754e979028bd0f1d.png)
Sau khi thông qua quá trình phân chia các mã đơn thì sẽ có một số trường hợp xuất hiện các đơn hàng không xác định cụ thể khách hàng tự kiểm tra mã đơn trên web thì hệ thống sẽ tự cập nhật thông tin mã khách hàng vào phần tính năng khách hàng không xác định. Sau khi, nhận được thông tin sẽ được chuyển sang giai đoạn quét lại thông tin và tiếp tực phân chia lại đơn hàng.Ngoài ra, bạn cũng có thể xem chi tiết/ chỉnh sửa thông tin bằng cách click trực tiếp vào danh mục các đơn hàng không xác định sẽ hiển thị như giao diện dưới đây:
![xem chi tiết.png](/api/v1/media/32fa8f1d44d89757e63f9ffee26adf6bedd52d201e758f32d58fb1db2bfb723b.png)
# Lưu ý

-Xác Minh Thông Tin: Trước khi gán đơn hàng cho khách hàng, kiểm tra kỹ thông tin để tránh nhầm lẫn.
-Quản Lý Trọng Lượng: Trọng lượng ảnh hưởng đến chi phí vận chuyển, vì vậy cần chú ý nếu có bất thường.
-Hạn Chế Truy Cập: Chỉ quản trị viên hoặc nhân viên được phân quyền mới có thể xử lý các đơn này để đảm bảo an ninh.
-Lưu Trữ Dữ Liệu: Sau khi xử lý, chuyển đơn hàng sang danh sách "đã xác nhận" hoặc lưu trữ để theo dõi lịch sử.