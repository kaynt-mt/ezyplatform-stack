<!--
Mirrored from official marketplace documentation.
Source: https://ezyplatform.com/market/items/ezysupport/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-cai-dat-Mjk2
API: https://ezyplatform.com/api/v1/projects/ezysupport/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-cai-dat-Mjk2/markdown?lang=vi
Plugin: ezysupport | Fetched: 2026-11-30 | Lang: vi
Do not edit by hand — rerun target/mirror_official_docs.py to refresh.
-->

# Mô tả chi tiết tính năng quản lý cài đặt

Trang Cài đặt của EzySupport gom các thiết lập chung của plugin: các tác vụ chạy nền giúp tìm kiếm nhanh, múi giờ máy chủ, cách nhận và xử lý tin nhắn liên hệ, hồ sơ tuyển dụng, các mẫu, cài đặt tên miền và mã nguồn bổ sung cho trang quản trị. Mỗi mục trên trang đều có dòng gợi ý ngắn bên dưới để bạn biết mục đó dùng để làm gì.

#Mở trang cài đặt

Trong trang quản trị, chọn **EzySupport → Cài đặt**.

![Menu Cài đặt trong EzySupport](/api/v1/media/bd59197e46cc7ef356a1a29ff6094c11fd7418faf92494c9544d34ef43b74b86.png)

#Các tác vụ chạy nền

Phần đầu trang liệt kê các tác vụ mà EzySupport chạy nền.

![Các tác vụ chạy nền](/api/v1/media/ee6ac6e09eea19b4cbd4d1be82391f745be37bade50a3001a4982d1fa5557332.png)

1. Mỗi tác vụ có nút **Dừng** và **Khởi động lại**:
    - **Trình đánh chỉ mục mẫu**, **Trình đánh chỉ mục cài đặt tên miền**, **Trình đánh chỉ mục phương thức liên hệ**, **Trình đánh chỉ mục mạng xã hội**: tạo từ khoá tìm kiếm cho các mẫu, cài đặt tên miền, phương thức liên hệ và mạng xã hội mới hoặc vừa cập nhật, để bạn tìm thấy chúng qua ô tìm kiếm.
    - **Trình tạo người dùng từ liên hệ**: với mỗi email gửi tin nhắn liên hệ, hồ sơ ứng tuyển hoặc đăng ký tư vấn mà không đăng nhập, tạo một người dùng (không có vai trò) và gắn tin nhắn với người dùng đó.

Bình thường bạn không cần thao tác gì ở đây. Nếu ô tìm kiếm không tìm thấy dữ liệu mới, hãy nhấn **Khởi động lại** ở tác vụ tương ứng.

#Múi giờ máy chủ

**Múi giờ hệ điều hành** quyết định thời gian ghi trong log và thời điểm chạy các tác vụ định kỳ của mọi ứng dụng trên máy chủ.

![Múi giờ hệ điều hành](/api/v1/media/6dbbcc0bddc091c5bd4fc4a44e6b21062a64f1e834d78149f51b43b6568aef8c.png)

1. **Múi giờ hệ điều hành**: chọn múi giờ, ví dụ `Asia/Ho_Chi_Minh`.
2. **Lưu**: áp dụng múi giờ cho máy chủ.

#Liên hệ

Các mục sau quyết định cách website nhận tin nhắn liên hệ và ai được thông báo khi có tin nhắn mới. Tin nhắn nhận được sẽ hiển thị trong [Quản lý liên hệ](/market/items/ezysupport/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-lien-he).

![Cài đặt liên hệ](/api/v1/media/794ded86303cb610680ad89c966b53f3f667cfbc08500fe3655134c07052e73f.png)

1. **Cho phép liên hệ**: cho phép khách truy cập mở trang liên hệ và gửi tin nhắn. Khi tắt, trang liên hệ và API liên hệ sẽ không còn hoạt động.
2. **Cho phép email phản hồi liên hệ**: tự động gửi email xác nhận cho người gửi sau khi họ gửi tin nhắn.
3. **Các email hỗ trợ**: các địa chỉ email nhận thông báo khi có tin nhắn liên hệ mới, cách nhau bởi dấu phẩy hoặc xuống dòng.
4. **Các metadata key liên hệ được chấp thuận**: các trường bổ sung mà form liên hệ trên website được phép gửi kèm (ví dụ `company`, `position`), cách nhau bởi dấu phẩy. Các trường khác sẽ bị bỏ qua.
5. **Các loại email liên hệ bổ sung**: các loại tin nhắn tự định nghĩa muốn xem chung trong mục Liên hệ, ngoài các loại có sẵn (liên hệ, tuyển dụng và đăng ký tư vấn).

#Tuyển dụng, mẫu và cài đặt tên miền

Phần tiếp theo của cùng form gồm các thiết lập cho tuyển dụng, các mẫu và cài đặt tên miền.

![Cài đặt tuyển dụng, mẫu và tên miền](/api/v1/media/0b9cd3dd529f6622db6ea41febc3f20413d860a68fecccc0a8147d08729956a7.png)

1. **Trình soạn thảo nội dung tuyển dụng**: trình soạn thảo dùng để viết nội dung trong [Quản lý tuyển dụng](/market/items/ezysupport/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-tuyen-dung).
2. **Các email tuyển dụng**: các địa chỉ email nhận thông báo khi có hồ sơ ứng tuyển mới. Nếu để trống, các email hỗ trợ sẽ được dùng.
3. **Tìm kiếm mẫu bằng toán tử LIKE**: khi bật, ô tìm kiếm ở trang [Các mẫu](/market/items/ezysupport/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-cac-mau) tìm từ khoá ở bất kỳ vị trí nào trong nội dung (chậm hơn khi có nhiều mẫu). Khi tắt, chỉ khớp các từ khoá bắt đầu bằng nội dung bạn nhập.
4. **Các loại mẫu bổ sung**: các loại mẫu tự định nghĩa, được thêm vào danh sách loại mẫu, cách nhau bởi dấu phẩy.
5. **Siêu dữ liệu cài đặt tên miền bổ sung**: các trường bổ sung hiển thị trong form [cài đặt tên miền](/market/items/ezysupport/docs/huong-dan-su-dung-tinh-nang-cai-dat-ten-mien-voi-ezysupport), viết ở dạng JSON như ví dụ bên dưới ô nhập.
6. **Lưu**: lưu toàn bộ các mục trong phần **Liên hệ** và phần này.

#Mã nguồn bổ sung cho admin

Phần **Mã nguồn** cho phép chèn mã HTML, CSS hoặc JavaScript vào mọi trang quản trị. Bạn có thể xem hướng dẫn chi tiết trong [Mô tả chi tiết tính năng cài đặt đầu trang và cuối trang bổ sung cho admin](/market/items/ezysupport/docs/mo-ta-chi-tiet-tinh-nang-cai-dat-dau-trang-va-cuoi-trang-bo-sung-cho-admin).

#Cài đặt dữ liệu giả lập

Nút **Cài đặt** ở cuối trang yêu cầu các plugin đã cài tạo dữ liệu mẫu để demo và kiểm thử. Chỉ nên dùng nút này trên trang thử nghiệm, không dùng trên website đang hoạt động thật.
