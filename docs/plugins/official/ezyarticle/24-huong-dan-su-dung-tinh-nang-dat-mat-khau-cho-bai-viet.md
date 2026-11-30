<!--
Mirrored from official marketplace documentation.
Source: https://ezyplatform.com/market/items/ezyarticle/docs/huong-dan-su-dung-tinh-nang-dat-mat-khau-cho-bai-viet
API: https://ezyplatform.com/api/v1/projects/ezyarticle/docs/huong-dan-su-dung-tinh-nang-dat-mat-khau-cho-bai-viet/markdown?lang=vi
Plugin: ezyarticle | Fetched: 2026-11-30 | Lang: vi
Do not edit by hand — rerun target/mirror_official_docs.py to refresh.
-->

# Hướng dẫn sử dụng tính năng đặt mật khẩu cho bài viết

Tính năng đặt mật khẩu giúp bạn giới hạn người xem một bài viết hoặc trang. Người có link vẫn cần biết mật khẩu mới đọc được nội dung, trừ khi bạn gửi link đã kèm sẵn mật khẩu trong đường dẫn.

# Khi nào nên dùng mật khẩu

Bạn nên đặt mật khẩu khi muốn chia sẻ nội dung cho một nhóm người nhất định, ví dụ tài liệu nội bộ, bài viết xem trước, bài hướng dẫn riêng cho khách hàng hoặc nội dung chưa muốn công khai rộng rãi.

Lưu ý: nên ưu tiên chia sẻ link không kèm mật khẩu. Cách này an toàn hơn vì mật khẩu không xuất hiện trong URL, tránh trường hợp link có mật khẩu bị chuyển tiếp, lưu lại trong lịch sử trình duyệt hoặc bị Google đánh chỉ mục.

# Cách đặt mật khẩu cho bài viết

Vào trang quản trị và mở bài viết cần bảo vệ.

Trong màn hình chỉnh sửa bài viết, mở phần cài đặt bên phải, chọn mục Mật khẩu. Bạn có thể tự nhập mật khẩu hoặc bấm nút tạo ngẫu nhiên để hệ thống sinh mật khẩu mạnh.

![nhap-mat-khau-cho-bai-viet.png](/api/v1/media/700d0a9b777b996719ac909a9202015b857979f1c45366b0be6ec3e72b376876.png)

Sau khi nhập mật khẩu, bấm Lưu. Từ thời điểm này, người không có quyền quản trị hoặc không phải tác giả sẽ cần nhập đúng mật khẩu để xem bài viết.

Nếu muốn bỏ bảo vệ bằng mật khẩu, xóa nội dung trong ô Mật khẩu rồi bấm Lưu.

# Cách lấy link web

Trong màn hình chỉnh sửa bài viết, hệ thống hiển thị mục Đường dẫn web. Đây là link để người đọc xem bài viết trên website.

![lay-link-web-kem-mat-khau.png](/api/v1/media/b9ce60d6ba96732ccb3b4e7b87098a67a2af6512165c48fc203cbf57fcd73fff.png)

Có hai cách chia sẻ:

Chia sẻ link không kèm mật khẩu: sao chép phần link đang hiển thị ở dòng Đường dẫn web, không lấy thêm phần phía sau dấu `?`. Người nhận mở link này sẽ thấy màn hình yêu cầu nhập mật khẩu. Bạn gửi mật khẩu cho họ qua một kênh riêng, ví dụ tin nhắn hoặc email riêng.

Chia sẻ link kèm mật khẩu: sau khi ô Mật khẩu đang có mật khẩu, dùng nút Copy ở dòng Đường dẫn web. Link được sao chép sẽ tự kèm mật khẩu. Người nhận mở link này có thể vào bài viết thuận tiện hơn, không cần nhập lại mật khẩu thủ công.

# Cách lấy link quản trị

Trong màn hình chỉnh sửa bài viết, hệ thống cũng hiển thị mục Đường dẫn quản trị. Link này dùng để mở bài viết trong khu vực admin.

![lay-link-admin-kem-mat-khau.png](/api/v1/media/0c299a3211bded5b99f59557ffc38cb53cd110efe70f0f835b5cb4ede3e6d2f9.png)

Có hai cách chia sẻ tương tự:

Chia sẻ link admin không kèm mật khẩu: sao chép phần link đang hiển thị ở dòng Đường dẫn quản trị. Người nhận mở link sẽ cần có quyền vào admin và nhập mật khẩu bài viết nếu được yêu cầu.

Chia sẻ link admin kèm mật khẩu: khi ô Mật khẩu đang có mật khẩu, dùng nút Copy ở dòng Đường dẫn quản trị. Link sao chép sẽ kèm mật khẩu trong URL.

# Khi người nhận mở link

Nếu link không kèm mật khẩu, người nhận sẽ thấy màn hình nhập mật khẩu. Sau khi nhập đúng, hệ thống ghi nhớ trên trình duyệt đó trong một khoảng thời gian, nên họ không cần nhập lại ngay ở các lần mở sau.

![form-nhap-mat-khau.png](/api/v1/media/f6bd16907529e8963a5341663993d23c6b618e86cbf890113ac268fd9fc48633.png)

Nếu link có kèm mật khẩu, hệ thống có thể xác thực trực tiếp từ link. Cách này tiện, nhưng kém riêng tư hơn vì mật khẩu nằm trong URL.

# Khuyến nghị chia sẻ an toàn

Ưu tiên gửi link không kèm mật khẩu, rồi gửi mật khẩu qua kênh riêng.

Chỉ dùng link kèm mật khẩu khi bạn cần sự tiện lợi, ví dụ gửi cho một người đáng tin cậy trong thời gian ngắn.

Không đăng link kèm mật khẩu lên mạng xã hội, website công khai, nhóm chat đông người hoặc nơi Google có thể đọc được.

Khi không còn cần bảo vệ bài viết, bạn có thể xóa mật khẩu và lưu lại.