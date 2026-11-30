<!--
Mirrored from official marketplace documentation.
Source: https://ezyplatform.com/market/items/ezysupport/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-tuyen-dung
API: https://ezyplatform.com/api/v1/projects/ezysupport/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-tuyen-dung/markdown?lang=vi
Plugin: ezysupport | Fetched: 2026-11-30 | Lang: vi
Do not edit by hand — rerun target/mirror_official_docs.py to refresh.
-->

# Mô tả chi tiết tính năng quản lý tuyển dụng

Tính năng Quản lý tuyển dụng của EzySupport giúp bạn đăng và quản lý các vị trí đang tuyển của công ty ngay trong trang quản trị: tạo tin tuyển dụng với số lượng, địa điểm, mức lương, hạn nộp hồ sơ và mô tả công việc, rồi xuất bản khi đã sẵn sàng. Những vị trí đã xuất bản sẽ hiển thị trên trang tuyển dụng của website (nếu giao diện website của bạn có trang này), và hồ sơ ứng viên gửi về được lưu trong mục **Liên hệ** với loại **Tuyển dụng**.

#Mở trang quản lý tuyển dụng

Trong trang quản trị, chọn **EzySupport → Tuyển dụng**.

![Menu Tuyển dụng trong EzySupport](/api/v1/media/3053d185e9014d832b7225372be29af7b286c394d23221c582ecf668386d762c.png)

#Danh sách vị trí tuyển dụng

Trang **Tuyển dụng** liệt kê các vị trí kèm số lượng cần tuyển, địa điểm, trạng thái, thời điểm hết hạn và lần cập nhật gần nhất.

![Danh sách vị trí tuyển dụng](/api/v1/media/63169e23c389913892a650b38c0696129b0c8c4f3e95587cd5c60c07abff995d.png)

1. **Thêm mới**: tạo một vị trí tuyển dụng mới.
2. **Trạng thái**: lọc các vị trí theo trạng thái, ví dụ **Nháp** hoặc **Đã xuất bản**. Chọn **Tất cả** để xem mọi vị trí.
3. **Giới hạn**: số vị trí hiển thị trên một trang (30, 50, 100, 200 hoặc 500).
4. Tên vị trí: nhấn vào để xem chi tiết.
5. **Các hành động** của một vị trí đang xuất bản: biểu tượng bút để sửa, biểu tượng ngắt liên kết để ngừng xuất bản (vị trí quay về trạng thái nháp và không còn hiển thị trên website), và biểu tượng thùng rác để xoá.
6. Với một vị trí đang ở trạng thái **Nháp**, biểu tượng máy bay giấy màu xanh lá thay cho biểu tượng ngắt liên kết: nhấn vào để xuất bản ngay vị trí đó.

Khi bạn nhấn biểu tượng thùng rác và xác nhận, vị trí được chuyển vào thùng rác và không còn hiển thị trong danh sách.

#Thêm vị trí tuyển dụng

Nhấn **Thêm mới** để mở trang **Thêm tuyển dụng**.

![Thêm vị trí tuyển dụng](/api/v1/media/d7929512a3e64778ce5b23bcd06b81fa9c5242bf972932e1e1484f69040f6d72.png)

1. **Vị trí**, **Số lượng** và **Địa điểm**: tên vị trí, số người cần tuyển và nơi làm việc. Đây là các trường bắt buộc.
2. **Lương tối thiểu**, **Lương tối đa** và **Loại tiền lương** (ví dụ `VND`, `USD`): khoảng lương của vị trí. Bạn có thể để trống nếu không muốn công bố mức lương.
3. **Hết hạn lúc**: hạn nộp hồ sơ. Nhấn vào ô để chọn ngày và giờ.
4. **Nội dung**: mô tả công việc, yêu cầu và quyền lợi. Bạn có thể dùng **Thêm media** để chèn hình ảnh từ thư viện media.
5. **Lưu** để tạo vị trí, hoặc **Huỷ** để quay lại danh sách.

Vị trí mới được tạo ở trạng thái **Nháp**, nên chưa hiển thị trên website. Sau khi lưu, bạn được chuyển tới trang chi tiết của vị trí đó.

#Xem chi tiết vị trí tuyển dụng

Trang **Chi tiết tuyển dụng** hiển thị toàn bộ thông tin của vị trí, kèm thời điểm tạo, cập nhật và xuất bản.

![Chi tiết vị trí tuyển dụng](/api/v1/media/833c3ea4b9e225e91f233b2f5d85aae2419a104393490f03711ebde85527a4ac.png)

1. **Sửa**: mở trang sửa thông tin vị trí.
2. **Trạng thái** hiện tại của vị trí.
3. **Sửa** cạnh **Nội dung**: mở nội dung trong trình soạn thảo bài viết đầy đủ, phù hợp khi bạn cần định dạng nội dung phức tạp hơn.
4. **Xoá**: chuyển vị trí vào thùng rác sau khi xác nhận.

#Sửa và xuất bản vị trí tuyển dụng

Trang **Sửa tuyển dụng** có các trường giống trang thêm mới, cộng thêm trường **Trạng thái**.

![Sửa vị trí tuyển dụng](/api/v1/media/64ef6ef3fcb6abeadfbe70ca7624cb99640e440355b8e931301961b63996abe5.png)

1. **Trạng thái**: chọn **Đã xuất bản** để hiển thị vị trí trên website, **Nháp** để ẩn tạm thời, hoặc **Đã lưu trữ** cho các vị trí đã tuyển xong mà bạn muốn giữ lại.
2. **Lưu** để cập nhật, hoặc **Huỷ** để bỏ thay đổi.

Nếu chỉ cần xuất bản hoặc ngừng xuất bản, bạn có thể dùng biểu tượng máy bay giấy hoặc ngắt liên kết ngay trong danh sách mà không cần mở trang sửa.
