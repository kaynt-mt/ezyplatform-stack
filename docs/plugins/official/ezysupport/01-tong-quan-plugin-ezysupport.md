<!--
Mirrored from official marketplace documentation.
Source: https://ezyplatform.com/market/items/ezysupport/docs/tong-quan-plugin-ezysupport
API: https://ezyplatform.com/api/v1/projects/ezysupport/docs/tong-quan-plugin-ezysupport/markdown?lang=vi
Plugin: ezysupport | Fetched: 2026-11-30 | Lang: vi
Do not edit by hand — rerun target/mirror_official_docs.py to refresh.
-->

# Tổng quan plugin EzySupport

EzySupport là plugin chăm sóc khách hàng và vận hành website dành cho EzyPlatform. Plugin gom vào một chỗ những việc mà hầu hết website đều cần: nhận liên hệ từ khách hàng, đăng tin tuyển dụng, câu hỏi thường gặp, các kênh liên hệ và mạng xã hội. Ngoài ra còn có các công cụ quản trị máy chủ như cài đặt tên miền, cân bằng tải, đa ngôn ngữ và tự động khởi động lại. Bài viết này giới thiệu các nhóm tính năng của EzySupport và chỉ bạn tới bài hướng dẫn chi tiết của từng tính năng.

#Các mục trong trang quản trị

Sau khi cài đặt, EzySupport thêm mục **EzySupport** vào thanh menu bên trái của trang quản trị. Mỗi mục con là một tính năng được mô tả ở các phần bên dưới.

![Menu EzySupport trong trang quản trị](/api/v1/media/0806f17a41d721c4c6850bf7344a58eb14468f6640444bd02c6b83396f9bfb87.png)

#Chăm sóc khách hàng

Nhóm tính năng này giúp khách truy cập liên lạc với bạn và tự tìm câu trả lời, còn bạn thì tiếp nhận và trả lời họ ngay trong trang quản trị.

- **Liên hệ**: lưu mọi tin nhắn khách hàng gửi qua form liên hệ của website. Bạn có thể tìm kiếm, lọc theo loại, xem chi tiết, đánh dấu spam (từng tin hoặc hàng loạt) và xoá tin nhắn. Xem [Mô tả chi tiết tính năng quản lý liên hệ](/market/items/ezysupport/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-lien-he).
- **Tuyển dụng**: đăng tin tuyển dụng lên website và nhận hồ sơ ứng tuyển của ứng viên. Xem [Mô tả chi tiết tính năng quản lý tuyển dụng](/market/items/ezysupport/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-tuyen-dung).
- **Các câu hỏi thường gặp**: tạo danh sách câu hỏi và câu trả lời, sắp xếp thứ tự hiển thị, giúp khách hàng tự tìm thông tin mà không cần liên hệ. Xem [Mô tả chi tiết tính năng quản lý các câu hỏi thường gặp](/market/items/ezysupport/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-cac-cau-hoi-thuong-gap).
- **Các mẫu**: xem và chỉnh sửa các nội dung soạn sẵn mà website dùng để tạo email, thông báo, trang bảo trì Nginx và các nội dung tự động khác. Xem [Mô tả chi tiết tính năng quản lý các mẫu](/market/items/ezysupport/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-cac-mau).
- **Các mạng xã hội**: lưu các kênh mạng xã hội của doanh nghiệp (Facebook, YouTube, TikTok...) để giao diện website hiển thị biểu tượng và liên kết. Xem [Mô tả chi tiết tính năng quản lý các mạng xã hội](/market/items/ezysupport/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-cac-mang-xa-hoi).
- **Các phương thức liên hệ**: khai báo hotline, Zalo OA, SMS, khung chat... để giao diện website hiển thị các nút liên hệ nhanh. Xem [Mô tả chi tiết tính năng quản lý các phương thức liên hệ](/market/items/ezysupport/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-cac-phuong-thuc-lien-he).

![Danh sách liên hệ trong EzySupport](/api/v1/media/d8917e44d12b6463babc22ffd7b0ed3f745d8731e178604b1b28a287f7cd2573.png)

Trên website, EzySupport cung cấp sẵn các trang **Liên hệ** (`/contact-us`), **Câu hỏi thường gặp** (`/faqs`) và **Tuyển dụng** (`/recruitments`). Nếu muốn tự làm form liên hệ trên giao diện của mình, bạn có thể gọi thẳng API gửi liên hệ, dùng captcha để chặn spam và tạo người dùng từ các liên hệ để phục vụ CRM. Xem [Hướng dẫn tích hợp contact us API](/market/items/ezysupport/docs/huong-dan-tich-hop-contact-us-api).

#Cài đặt website

Nhóm này giúp bạn tuỳ chỉnh giao diện, mã nhúng và các thông báo trên website mà không cần sửa mã nguồn của giao diện.

- **Các cài đặt web**: logo, ảnh, màu sắc, các dòng chữ chung của website, mã nhúng vào đầu và cuối trang, và thông báo xin phép dùng cookie. Xem [Mô tả chi tiết tính năng quản lý các cài đặt web](/market/items/ezysupport/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-cac-cai-dat-web).
- **Google Analytics, Facebook Pixel**: gắn mã theo dõi vào mọi trang của website. Xem [Hướng dẫn tích hợp Google Analytics và Facebook Pixel](/market/items/ezysupport/docs/huong-dan-tich-hop-google-analytics-va-facebook-pixel).
- **Cookie consent**: hỏi ý kiến khách truy cập trước khi chạy các mã theo dõi của bên thứ ba. Xem [Hướng dẫn tích hợp cookie consent khi sử dụng dịch vụ bên thứ ba](/market/items/ezysupport/docs/huong-dan-tich-hop-cookie-consent-khi-su-dung-dich-vu-ben-thu-ba).
- **Cài đặt captcha**: bảo vệ form liên hệ và các API khác khỏi bot gửi spam, bằng **Bằng chứng công việc** hoặc reCAPTCHA. Xem [Mô tả tính năng cài đặt captcha với EzySupport](/market/items/ezysupport/docs/mo-ta-tinh-nang-cai-dat-captcha-voi-ezysupport).
- **Tạo mã QR**: tạo mã QR có logo và màu thương hiệu cho bất kỳ đường dẫn nào, rồi tải về để in hoặc chia sẻ. Xem [Hướng dẫn sử dụng công cụ tạo QR code với EzySupport](/market/items/ezysupport/docs/huong-dan-su-dung-cong-cu-tao-qr-code-voi-ezysupport).

#Quản trị hệ thống

Nhóm này dành cho người vận hành máy chủ, giúp bạn làm các việc thường phải gõ lệnh trên máy chủ ngay trong trang quản trị.

- **Đa ngôn ngữ**: sửa và thêm bản dịch cho các dòng chữ của trang quản trị và website, hoặc thêm ngôn ngữ mới. Xem [Hướng dẫn sử dụng tính năng cập nhật đa ngôn ngữ cho giao diện admin và web](/market/items/ezysupport/docs/huong-dan-su-dung-tinh-nang-cap-nhat-da-ngon-ngu-cho-giao-dien-admin-va-web).
- **Cài đặt tên miền**: gắn tên miền cho trang quản trị và website, tạo cấu hình Nginx và chứng chỉ SSL. Xem [Hướng dẫn sử dụng tính năng cài đặt tên miền với EzySupport](/market/items/ezysupport/docs/huong-dan-su-dung-tinh-nang-cai-dat-ten-mien-voi-ezysupport).
- **Trang bảo trì**: hiển thị trang thông báo bảo trì khi website đang khởi động lại hoặc không kết nối được. Xem [Hướng dẫn cấu hình màn hình thông báo bảo trì EzyPlatform với EzySupport](/market/items/ezysupport/docs/huong-dan-cau-hinh-man-hinh-thong-bao-bao-tri-ezyplatform-voi-ezysupport).
- **Cân bằng tải**: chia tải cho nhiều máy chủ chạy EzyPlatform qua Nginx. Xem [Hướng dẫn sử dụng tính năng cân bằng tải với EzySupport](/market/items/ezysupport/docs/huong-dan-su-dung-tinh-nang-can-bang-tai-voi-ezysupport).
- **Cài đặt socket**: dùng chứng chỉ SSL của tên miền cho kết nối Websocket bảo mật của Socket server và tự cập nhật khi chứng chỉ được gia hạn. Xem [Mô tả tính năng cài đặt socket với EzySupport](/market/items/ezysupport/docs/mo-ta-tinh-nang-cai-dat-socket-voi-ezysupport).
- **Crontab**: cài tác vụ tự động khởi động lại EzyPlatform khi máy chủ khởi động lại hoặc ứng dụng bị dừng. Xem [Hướng Dẫn Sử Dụng Tính Năng Tự Động Khởi Động Lại EzyPlatform Trong EzySupport](/market/items/ezysupport/docs/huong-dan-su-dung-tinh-nang-tu-dong-khoi-dong-lai-ezyplatform-trong-ezysupport).
- **Dữ liệu đã đánh chỉ mục**: xem và xoá các từ khoá tìm kiếm mà EzySupport tạo ra cho dữ liệu của bạn, ví dụ khi muốn dọn các từ khoá cũ. Xem [Mô tả tính năng quản lý dữ liệu đã đánh chỉ mục](/market/items/ezysupport/docs/mo-ta-tinh-nang-quan-ly-du-lieu-da-danh-chi-muc).
- **Cài đặt**: các cài đặt chung của plugin như cho phép nhận liên hệ, email nhận thông báo, múi giờ, các trình đánh chỉ mục, và mã nhúng bổ sung cho trang quản trị. Xem [Mô tả chi tiết tính năng quản lý cài đặt](/market/items/ezysupport/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-cai-dat-Mjk2) và [Mô tả chi tiết tính năng cài đặt đầu trang và cuối trang bổ sung cho admin](/market/items/ezysupport/docs/mo-ta-chi-tiet-tinh-nang-cai-dat-dau-trang-va-cuoi-trang-bo-sung-cho-admin).
- **Trợ giúp**: tra cứu các hướng dẫn có sẵn và viết các bài trợ giúp nội bộ cho đội ngũ quản trị. Xem [Mô tả chi tiết tính năng quản lý trợ giúp](/market/items/ezysupport/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-tro-giup).

#Bắt đầu sử dụng

Nếu mới cài EzySupport, bạn có thể làm theo thứ tự sau để website sẵn sàng nhận liên hệ:

1. Vào **EzySupport → Cài đặt**, bật nhận liên hệ và nhập email sẽ nhận thông báo khi có liên hệ mới.
2. Vào **Các phương thức liên hệ** và **Các mạng xã hội** để khai báo các kênh liên lạc của bạn.
3. Vào **Các cài đặt web** để đặt logo, màu sắc và mã theo dõi (nếu có).
4. Mở trang `/contact-us` trên website, gửi thử một liên hệ rồi kiểm tra tin nhắn trong mục **Liên hệ**.

Nếu gặp khó khăn, bạn có thể nhắn tin cho [Fanpage](https://www.facebook.com/youngmonkeys.org/) chính thức của Young Monkeys để được hỗ trợ.
