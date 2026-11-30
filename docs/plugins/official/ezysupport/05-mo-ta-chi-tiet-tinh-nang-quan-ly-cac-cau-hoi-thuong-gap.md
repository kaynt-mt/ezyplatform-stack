<!--
Mirrored from official marketplace documentation.
Source: https://ezyplatform.com/market/items/ezysupport/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-cac-cau-hoi-thuong-gap
API: https://ezyplatform.com/api/v1/projects/ezysupport/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-cac-cau-hoi-thuong-gap/markdown?lang=vi
Plugin: ezysupport | Fetched: 2026-11-30 | Lang: vi
Do not edit by hand — rerun target/mirror_official_docs.py to refresh.
-->

# Mô tả chi tiết tính năng quản lý các câu hỏi thường gặp

Tính năng Quản lý các câu hỏi thường gặp (FAQ) của EzySupport giúp bạn soạn sẵn câu trả lời cho những thắc mắc mà khách hàng hay hỏi về sản phẩm, dịch vụ hoặc website. Các câu hỏi đã xuất bản được hiển thị trên trang câu hỏi thường gặp của website (nếu giao diện website của bạn có trang này), giúp khách tự tìm được câu trả lời và giảm số lượng tin nhắn hỗ trợ bạn phải xử lý.

#Mở trang quản lý câu hỏi thường gặp

Trong trang quản trị, chọn **EzySupport → Các câu hỏi thường gặp**.

![Menu Các câu hỏi thường gặp trong EzySupport](/api/v1/media/204cc4989f898aca11fc9065f81c966cae473e0e0635954a157d90bebe6540e5.png)

#Danh sách câu hỏi thường gặp

Trang **Các câu hỏi thường gặp** liệt kê các câu hỏi theo thứ tự hiển thị, kèm một phần câu trả lời, kiểu nội dung, trạng thái và thời điểm cập nhật.

![Danh sách câu hỏi thường gặp](/api/v1/media/c587bb468296ebbe18cece9e3e3d6395d37477b36e21905f7c92da22e86c77c2.png)

1. **Thêm mới**: tạo một câu hỏi mới.
2. **Kiểu nội dung**: lọc theo kiểu của câu trả lời, ví dụ **HTML** hoặc **Văn bản**.
3. **Trạng thái**: lọc theo trạng thái, ví dụ **Nháp** hoặc **Đã xuất bản**.
4. **Giới hạn**: số câu hỏi hiển thị trên một trang (30, 50, 100, 200 hoặc 500).
5. **Thứ tự**: thứ tự hiển thị của câu hỏi, số nhỏ hơn được hiển thị trước. Nhấn biểu tượng bút ở tiêu đề cột để sửa thứ tự của tất cả câu hỏi trên trang cùng lúc (xem phần **Sắp xếp thứ tự hiển thị** bên dưới).
6. **Các hành động** của một câu hỏi đã xuất bản: biểu tượng ngắt liên kết để huỷ xuất bản, đưa câu hỏi về trạng thái nháp và ẩn khỏi website.
7. **Các hành động** của một câu hỏi nháp: biểu tượng máy bay giấy để xuất bản, và biểu tượng thùng rác để xoá câu hỏi sau khi xác nhận.

Nhấn vào nội dung câu hỏi để mở trang chi tiết và chỉnh sửa.

#Thêm câu hỏi thường gặp

Nhấn **Thêm mới** để mở trang **Thêm FAQ**.

![Thêm câu hỏi thường gặp](/api/v1/media/9407cada404dcad1cf9d937239bd7a63f1a7308636163e77133a4ec54f12e047.png)

1. **Câu hỏi**: nội dung câu hỏi (bắt buộc).
2. **Thứ tự**: vị trí hiển thị của câu hỏi, số nhỏ hơn được hiển thị trước.
3. **Ngôn ngữ**: ngôn ngữ của câu hỏi. Để **Mặc định** nếu website chỉ có một ngôn ngữ. Mục này chỉ xuất hiện khi website của bạn có từ hai ngôn ngữ trở lên.
4. **Kiểu nội dung**: chọn **HTML** nếu câu trả lời có định dạng (đậm, liên kết, danh sách...), hoặc **Văn bản** cho câu trả lời dạng chữ thường.
5. **Câu trả lời**: nội dung trả lời (bắt buộc).
6. **Lưu**: lưu câu hỏi ở trạng thái nháp, chưa hiển thị trên website.
7. **Xuất bản**: lưu và hiển thị ngay câu hỏi trên website.

Nhấn **Huỷ** nếu muốn quay lại danh sách mà không lưu.

#Sửa câu hỏi và thêm bản dịch

Trang **Chi tiết FAQ** cho phép bạn sửa trực tiếp nội dung câu hỏi.

![Chi tiết câu hỏi thường gặp](/api/v1/media/2ee5440a7ae7c134cbb9110efa374813dfff049c709ecf1bee6bee0bfa9f4110.png)

1. **Xoá**: xoá câu hỏi sau khi xác nhận.
2. **Ngôn ngữ**: chọn một ngôn ngữ khác để soạn bản dịch của câu hỏi. Nội dung đang soạn được lưu lại trước khi chuyển, rồi trang tải câu hỏi và câu trả lời của ngôn ngữ vừa chọn để bạn nhập bản dịch.
3. **Lưu**: lưu thay đổi mà không đổi trạng thái của câu hỏi.
4. **Huỷ xuất bản**: ẩn câu hỏi khỏi website. Với câu hỏi nháp, nút này là **Xuất bản**.
5. **Trình soạn thảo**: mở câu hỏi trong trình soạn thảo bài viết đầy đủ ở tab mới, phù hợp khi câu trả lời dài hoặc cần chèn hình ảnh.

#Sắp xếp thứ tự hiển thị

Bạn có thể đổi thứ tự hiển thị ngay trong danh sách mà không cần mở từng câu hỏi.

![Sửa thứ tự hiển thị trong danh sách](/api/v1/media/c2baa48363d61509cc0e0824df5573bc76ae8cc373f640dc1df58acb165f889d.png)

1. Nhấn biểu tượng bút bên cạnh số thứ tự của một câu hỏi (hoặc biểu tượng bút ở tiêu đề cột **Thứ tự** để sửa tất cả cùng lúc), nhập số mới rồi nhấn **Enter** để lưu.
