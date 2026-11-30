<!--
Mirrored from official marketplace documentation.
Source: https://ezyplatform.com/market/items/ezyseo/docs/huong-dan-cai-dat--tu-dong-tao-sitemap-voi-plugin-ezyseo
API: https://ezyplatform.com/api/v1/projects/ezyseo/docs/huong-dan-cai-dat--tu-dong-tao-sitemap-voi-plugin-ezyseo/markdown?lang=vi
Plugin: ezyseo | Fetched: 2026-11-30 | Lang: vi
Do not edit by hand — rerun target/mirror_official_docs.py to refresh.
-->

# Hướng dẫn cài đặt & tự động tạo Sitemap với Plugin EzySEO

EzySEO là một plugin trên nền tảng EzyPlatform, hỗ trợ tạo và quản lý sitemap một cách tự động, giúp tối ưu hóa website cho các công cụ tìm kiếm như Google, Bing,... và tăng khả năng hiển thị nội dung trên internet.

#Cài Đặt Plugin EzySEO

1. Đăng nhập vào trang quản trị của website sử dụng nền tảng EzyPlatform.

2. Truy cập mục `Plugins` rồi chọn `Web` .
![Screenshot 2025-05-05 140847.png](/api/v1/media/45cd0e7faa7b3f84968d93f84c480b8942992091f2ab63eed24fdd749c384fd4.png)
3. Tìm kiếm và nhấn nút “Cài đặt” (Install) cho plugin EzySEO.
![Thiết kế chưa có tên (17).png](/api/v1/media/3bf4c603afff10b8b97b680cf5725eb7eb1376b0619fe5a688cb0d31bc3bfd0c.png)
4. Sau khi cài đặt, mục EzySEO sẽ hiển thị trong menu trái.
![Screenshot 2025-05-05 133041.png](/api/v1/media/1a3e63b0fd824544a4c40ee85e81355efb946aea3b85a34bd07c80df1ddfeed8.png)

#Truy Cập & Kiểm Tra Sitemaps

1. Truy cập: EzySEO → Sitemaps.

2. Giao diện sitemap sẽ được chia thành 2 phần:

- Groups: Danh sách các nhóm nội dung mà sitemap sẽ tạo.

- XML Sitemap: Chi tiết URL thuộc từng nhóm sau khi nhấn vào.
![Screenshot 2025-05-05 135200.png](/api/v1/media/385c50c94a86ccc7318eb135f4b212cda3406b55816a8bbddfc4ee75a2fa2952.png)

3. Các Nhóm Sitemap Được Tự Động Tạo Bao Gồm:

- CUSTOMIZE: Sitemap cho các trang nội dung tùy biến (Custom Pages).
- ECLASS: Dữ liệu liên quan đến các lớp học, khóa học hoặc hệ thống phân loại tùy biến.
- NEWS: Danh sách bài viết thuộc chuyên mục tin tức.
- PAGE: Các trang tĩnh như Giới thiệu, Liên hệ,...
- POST: Bài viết người dùng đăng tải, có thể là hỏi đáp hoặc blog.

Tất cả các nhóm đều được tự động cập nhật mỗi khi có thay đổi nội dung liên quan.

#Lưu & Kiểm Tra File XML Sitemap

- Nhấn nút "Save" để hệ thống tạo file sitemap.xml tương ứng.

- Ví dụ đối với blog [YNotes](https://trunganhnguyen.id.vn/) , sau khi lưu bạn có thể xem đường dẫn sitemap tại: `https://yourdomain.com/api/v1/sitemaps`. Giao diện hiển thị sitemaps:
![Screenshot 2025-05-05 141909.png](/api/v1/media/f2d5b41d9cd901fe1cf8297cf68c39ed84990e05ae85572ab57434106b8a441a.png)
Ngoài ra, bạn có thể click vào từng nhóm để xem danh sách chi tiết các URL, ảnh kèm theo, và ngày cập nhật lần cuối.

#Tự Động Cập Nhật
Bất kỳ khi nào bạn thêm, sửa hoặc xóa:

- Bài viết

- Trang tĩnh

- Tin tức

- Custom content
=> Sitemap tương ứng sẽ được cập nhật lại để phản ánh nội dung mới.