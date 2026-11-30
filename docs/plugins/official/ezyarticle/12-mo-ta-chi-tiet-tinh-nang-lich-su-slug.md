<!--
Mirrored from official marketplace documentation.
Source: https://ezyplatform.com/market/items/ezyarticle/docs/mo-ta-chi-tiet-tinh-nang-lich-su-slug
API: https://ezyplatform.com/api/v1/projects/ezyarticle/docs/mo-ta-chi-tiet-tinh-nang-lich-su-slug/markdown?lang=vi
Plugin: ezyarticle | Fetched: 2026-11-30 | Lang: vi
Do not edit by hand — rerun target/mirror_official_docs.py to refresh.
-->

# Mô tả chi tiết tính năng lịch sử slug

Trong quá trình quản trị nội dung, việc kiểm soát đường dẫn (slug) của bài viết là yếu tố quan trọng giúp đảm bảo tính thống nhất SEO, tránh lỗi liên kết và theo dõi được những thay đổi đã xảy ra. Tính năng “Slug History” trên EzyPlatform cho phép bạn xem lại toàn bộ lịch sử slug đã từng được gán cho mỗi bài viết, hỗ trợ kiểm tra, so sánh và xử lý lỗi URL khi cần thiết.

#Bước 1: Truy cập danh sách lịch sử slug
![Screenshot 2025-12-13 160436.png](/api/v1/media/fb21158cc78f5c385b61669dfcf6a29b97a5c52772e1775d0aafa3ebdc25c36e.png)
Từ menu bên trái, chọn: Các bài viết → Slug History

Tại đây, hệ thống hiển thị bảng danh sách tất cả slug đã được ghi nhận trong hệ thống theo từng phiên bản.

Bảng bao gồm các cột thông tin:

- Id: Mã định danh của phiên bản slug.

- Slug: Đường dẫn được sử dụng tại thời điểm đó.

- Post Id: ID của bài viết tương ứng.

- Post Title: Tiêu đề bài viết tại thời điểm slug được lưu.

- Actions: Cho phép xóa slug khỏi lịch sử nếu không còn cần thiết.

Giao diện cũng hỗ trợ tìm kiếm theo từ khóa để nhanh chóng lọc ra slug bạn muốn kiểm tra.

#Bước 2: Kiểm tra slug và thao tác trên từng mục

Danh sách Slug History giúp bạn theo dõi mọi thay đổi liên quan đến đường dẫn của bài viết. Đối với mỗi dòng slug, hệ thống cho phép:

- Xem lại bài viết liên quan bằng cách nhấn vào Post Title.

- Xác định mốc thời gian thay đổi thông qua Id và vị trí slug trong bảng.

- Xóa phiên bản slug cũ qua biểu tượng thùng rác tại cột Actions (áp dụng khi bạn muốn dọn dẹp dữ liệu hoặc tránh trùng lặp slug không cần thiết).

Việc ghi nhận slug là hoàn toàn tự động — mỗi lần bạn chỉnh sửa tiêu đề hoặc slug của bài viết, hệ thống đều lưu lại một phiên bản mới.

#Cách sử dụng hiệu quả Slug History

Tính năng này đặc biệt hữu ích trong các trường hợp:

- Theo dõi thay đổi SEO: Khi đội ngũ nội dung tối ưu từ khóa và chỉnh sửa tiêu đề bài viết, Slug History giúp kiểm tra đường dẫn đã từng dùng.

- Khắc phục lỗi URL: Nếu liên kết ngoài (social, email, website khác) trỏ về slug cũ bị lỗi, bạn có thể dễ dàng tìm slug trước đó để tạo redirect hoặc khôi phục.

- Quản lý hệ thống lớn: Với số lượng bài viết nhiều, việc theo dõi ai thay đổi slug và thay đổi khi nào giúp đảm bảo tính minh bạch và kiểm soát nội dung.

#Lưu ý

- Slug History chỉ ghi nhận những slug đã được tạo hoặc chỉnh sửa ít nhất một lần.

- Khi bài viết bị xóa hoàn toàn khỏi hệ thống, lịch sử slug của bài đó vẫn được giữ lại, giúp bạn tránh trùng lặp slug trong tương lai.

- Người dùng chỉ xem được các slug thuộc bài viết họ có quyền truy cập.

- Slug chỉ lưu lại bản text — hệ thống không lưu metadata về người chỉnh sửa như trong lịch sử bài viết.

#Tổng kết

Tính năng “Lịch sử Slug” là công cụ quan trọng trong quá trình vận hành nội dung, đặc biệt với các hệ thống blog hoặc trang tin lớn. Nó giúp bạn theo dõi toàn bộ biến động của đường dẫn, duy trì tính nhất quán SEO và xử lý lỗi URL nhanh chóng.

Kết hợp cùng các tính năng như Lịch sử bài viết, Đặt lịch đăng và Phân quyền người dùng, Slug History đóng vai trò then chốt trong việc đảm bảo quản trị nội dung chuyên nghiệp và hiệu quả trên EzyPlatform.