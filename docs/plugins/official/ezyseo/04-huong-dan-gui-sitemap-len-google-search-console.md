<!--
Mirrored from official marketplace documentation.
Source: https://ezyplatform.com/market/items/ezyseo/docs/huong-dan-gui-sitemap-len-google-search-console
API: https://ezyplatform.com/api/v1/projects/ezyseo/docs/huong-dan-gui-sitemap-len-google-search-console/markdown?lang=vi
Plugin: ezyseo | Fetched: 2026-11-30 | Lang: vi
Do not edit by hand — rerun target/mirror_official_docs.py to refresh.
-->

# Chuẩn bị trước khi gửi

- Bạn cần có tài khoản Google.
- Website phải được xác minh trong Google Search Console.
- Sitemap đã được tạo trong EzySEO.

# Các bước gửi Sitemap lên GSC
Bước 1: Truy cập Google Search Console

- Link: https://search.google.com/search-console
Bước 2: Chọn website của bạn

- Nếu chưa thêm, click “Thêm thuộc tính (Add Property)”.
- Nhập URL website và xác minh quyền sở hữu (qua HTML, thẻ meta, DNS...)
![Screenshot 2025-05-05 144234.png](/api/v1/media/4a1c2f230de8133e722608e096b8c52a93b86f4a75259a1890d2ce7578593f3c.png)
Bước 3: Copy sitemaps của bạn

- Api sitemaps có dạng `https://[tên miền]/api/v1/sitemaps`.
- Ví dụ: https://tvd12.com/api/v1/sitemaps

Bước 4: Gửi Sitemap

- Nhập phần sau của URL sitemap, ví dụ: sitemap.xml
- Bấm nút 'Gửi (Submit)'.
Bước 5: Kiểm tra trạng thái

- Success: Đã đọc được sitemap.
- Couldn't fetch: Lỗi không truy cập được sitemap.
- Indexed URLs: Số lượng URL đã được index.
# Lưu ý

- Google sẽ tự động thu thập nội dung mới dựa trên sitemap bạn gửi.
- Có thể gửi lại sitemap nếu có nhiều thay đổi.
- Đảm bảo sitemap luôn truy cập được và cập nhật khi có nội dung mới.