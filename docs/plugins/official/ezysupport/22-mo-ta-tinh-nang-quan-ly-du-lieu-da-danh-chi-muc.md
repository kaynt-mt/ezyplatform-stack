<!--
Mirrored from official marketplace documentation.
Source: https://ezyplatform.com/market/items/ezysupport/docs/mo-ta-tinh-nang-quan-ly-du-lieu-da-danh-chi-muc
API: https://ezyplatform.com/api/v1/projects/ezysupport/docs/mo-ta-tinh-nang-quan-ly-du-lieu-da-danh-chi-muc/markdown?lang=vi
Plugin: ezysupport | Fetched: 2026-11-30 | Lang: vi
Do not edit by hand — rerun target/mirror_official_docs.py to refresh.
-->

# Mô tả tính năng quản lý dữ liệu đã đánh chỉ mục

Để ô tìm kiếm trong trang quản trị trả kết quả nhanh, EzyPlatform và các plugin không tìm trực tiếp trong nội dung mà tạo sẵn các từ khoá tìm kiếm cho từng dữ liệu, gọi là dữ liệu đã đánh chỉ mục. Ví dụ, khi bạn thêm một mạng xã hội tên "Facebook", trình đánh chỉ mục sẽ lưu các từ khoá như `facebook`, `acebook`, `cebook`... để bạn gõ bất kỳ phần nào của tên cũng tìm thấy. Trang **Dữ liệu đã đánh chỉ mục** của EzySupport cho bạn xem, tìm và xoá các từ khoá này, ví dụ khi muốn dọn các từ khoá cũ không còn dùng.

#Mở trang dữ liệu đã đánh chỉ mục

Trong trang quản trị, chọn **EzySupport → Dữ liệu đã đánh chỉ mục**.

![Menu Dữ liệu đã đánh chỉ mục trong EzySupport](/api/v1/media/ff8772ec173950fc2f15822624b3e1530f8a8a3dbc49e5d04ede2e19c5736538.png)

Trang liệt kê từ khoá của mọi dữ liệu trên website, không chỉ của EzySupport mà cả của EzyPlatform và các plugin khác đang cài (bài viết, sản phẩm, người dùng, tệp media...).

![Trang Dữ liệu đã đánh chỉ mục](/api/v1/media/a9da9bd6e3bcb5638a09dcaa6a35fae03c6fea60a551ba686542cbd16e326431.png)

1. Số dòng đang được chọn. Dòng này chỉ hiện khi bạn đã tích chọn ít nhất một dòng trong bảng.
2. **Hành động hàng loạt** và **Thực thi**: chọn **Xoá dữ liệu đã đánh chỉ mục** rồi nhấn **Thực thi** để xoá tất cả các dòng đã chọn.
3. **Loại dữ liệu**: chỉ hiển thị từ khoá của một loại dữ liệu. Gõ đúng và đủ tên loại dữ liệu rồi nhấn Enter.
4. **Từ khoá**: chỉ hiển thị các từ khoá bắt đầu bằng nội dung bạn gõ, rồi nhấn Enter. Không phân biệt chữ hoa, chữ thường và dấu tiếng Việt, ví dụ gõ `face` sẽ tìm thấy `facebook`.
5. **Giới hạn**: số dòng mỗi trang, từ 30 đến 500.
6. Các cột của bảng (giải thích ở phần 2).
7. Biểu tượng thùng rác: xoá riêng từ khoá ở dòng đó.

Bộ lọc của bạn được lưu trên địa chỉ trang, nên bạn có thể đánh dấu hoặc gửi đường dẫn để mở lại đúng danh sách đang xem. Dùng các nút ở cuối bảng để chuyển sang trang trước, trang sau, trang đầu hoặc trang cuối.

#Đọc thông tin trong bảng

Mỗi dòng trong bảng là một từ khoá của một dữ liệu:

- **Id**: mã của từ khoá.
- **Loại dữ liệu**: tên bảng chứa dữ liệu được đánh chỉ mục. Các loại dữ liệu của EzySupport là `ezysupport_social_networks` (mạng xã hội), `ezysupport_contact_methods` (phương thức liên hệ), `ezysupport_domain_settings` (cài đặt tên miền) và `ezy_content_templates` (các mẫu). Các plugin khác có loại dữ liệu riêng, ví dụ `ezyarticle_posts` là bài viết của EzyArticle.
- **ID dữ liệu**: mã của dữ liệu mà từ khoá thuộc về, ví dụ mã mạng xã hội trong trang **Các mạng xã hội**.
- **Từ khoá**: từ khoá đã được chuyển thành chữ thường và bỏ dấu tiếng Việt.
- **Quyền ưu tiên**: thường là độ dài của từ khoá, từ khoá dài hơn khớp chính xác hơn.
- **Tạo lúc** và **Cập nhật lúc**: thời điểm từ khoá được tạo và cập nhật.

Một dữ liệu thường có nhiều từ khoá, vì trình đánh chỉ mục tạo một từ khoá bắt đầu từ mỗi ký tự trong tên hoặc nội dung của dữ liệu (dài tối đa 30 ký tự). Vì vậy số dòng trong bảng có thể rất lớn, hãy dùng **Loại dữ liệu** và **Từ khoá** để thu hẹp danh sách.

#Xoá từ khoá

Từ khoá được các trình đánh chỉ mục tạo tự động mỗi khi dữ liệu được thêm hoặc cập nhật, nhưng từ khoá cũ không tự mất đi. Ví dụ, khi bạn đổi tên một mạng xã hội từ "Facebook" thành "Fanpage", các từ khoá của tên cũ vẫn còn, và tìm `facebook` vẫn ra mạng xã hội này. Khi đó bạn có thể xoá các từ khoá cũ:

- Xoá một từ khoá: nhấn biểu tượng thùng rác ở dòng đó.
- Xoá nhiều từ khoá: lọc theo **Loại dữ liệu** và **Từ khoá**, tích chọn các dòng (hoặc tích ô ở tiêu đề bảng để chọn cả trang), chọn **Xoá dữ liệu đã đánh chỉ mục** trong **Hành động hàng loạt** rồi nhấn **Thực thi**. Các dòng đã chọn vẫn được giữ khi bạn chuyển trang, nên bạn có thể chọn trên nhiều trang rồi xoá một lần.

Trước khi xoá, trang hỏi lại để bạn xác nhận.

![Xác nhận xoá dữ liệu đã đánh chỉ mục](/api/v1/media/2d4105570cf40721dd348c7f0dcb27569b3cbe118ffdd30c6126c7525584038e.png)

1. **Xoá**: xoá các từ khoá. Nhấn **Đóng** nếu bạn muốn huỷ.

Xoá từ khoá không xoá dữ liệu gốc: mạng xã hội, bài viết hay sản phẩm vẫn còn nguyên, chỉ là ô tìm kiếm sẽ không tìm thấy chúng bằng các từ khoá đã xoá.

#Lưu ý

- Việc xoá không thể hoàn tác. Hãy kiểm tra kỹ **Loại dữ liệu** và **ID dữ liệu** trước khi xoá, đặc biệt với các loại dữ liệu của plugin khác.
- Nếu lỡ xoá từ khoá của một dữ liệu vẫn đang dùng, hãy mở dữ liệu đó và nhấn **Lưu** lại: trình đánh chỉ mục sẽ tạo lại từ khoá ở lần chạy tiếp theo. Nhấn **Khởi động lại** trình đánh chỉ mục trong trang **Cài đặt** không tạo lại các từ khoá đã xoá.
- Các trình đánh chỉ mục của EzySupport được bật và dừng trong trang **Cài đặt**, xem [Mô tả chi tiết tính năng quản lý cài đặt](/market/items/ezysupport/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-cai-dat-Mjk2).

Nếu gặp khó khăn, bạn có thể nhắn tin cho [Fanpage](https://www.facebook.com/youngmonkeys.org/) chính thức của Young Monkeys để được hỗ trợ.
