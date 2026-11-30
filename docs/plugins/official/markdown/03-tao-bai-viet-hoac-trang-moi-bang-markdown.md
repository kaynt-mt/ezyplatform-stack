<!--
Mirrored from official marketplace documentation.
Source: https://ezyplatform.com/market/items/markdown/docs/tao-bai-viet-hoac-trang-moi-bang-markdown
API: https://ezyplatform.com/api/v1/projects/markdown/docs/tao-bai-viet-hoac-trang-moi-bang-markdown/markdown?lang=vi
Plugin: markdown | Fetched: 2026-11-30 | Lang: vi
Do not edit by hand — rerun target/mirror_official_docs.py to refresh.
-->

# Tạo bài viết hoặc trang mới bằng Markdown

Bài này hướng dẫn bạn từng bước tạo một bài viết hoặc một trang mới bằng Markdown trong trang quản trị EzyPlatform: mở trang tạo mới, chọn Markdown, viết nội dung, lưu nháp, xem trước rồi xuất bản. Bài viết và trang dùng cùng một giao diện soạn thảo, nên các bước dưới đây áp dụng cho cả hai.

# Mở trang tạo mới

Trên menu bên trái của trang quản trị:

![Menu tạo bài viết và tạo trang](/api/v1/media/b25210802f39f4ad819a49e5af0e9ec14795cdb96615e7137bf1dbaa68514452.png)

1. Chọn **Các bài viết** → **Tạo** để tạo bài viết mới.
2. Chọn **Các trang** → **Tạo** để tạo trang mới.

# Chọn Markdown

Mở bảng cài đặt bên phải trình soạn thảo (nút bánh răng ở cuối thanh tiêu đề) và chọn Markdown ở hai mục sau:

![Chọn kiểu nội dung và trình soạn thảo Markdown](/api/v1/media/e3f076a0006de1ead4e734c9ce7d43460090af9633930c8f400fc0408d296de7.png)

1. **Kiểu nội dung**: chọn **Markdown**. Đây là mục quyết định nội dung được chuyển từ Markdown sang HTML khi hiển thị trên website.
2. **Trình soạn thảo**: chọn **Markdown** (các lựa chọn khác là EditorJS, Text, TinyMCE và Visual). Trang sẽ tải lại với trình soạn thảo Markdown.

Nên chọn Markdown trước khi bắt đầu viết, vì khi đổi trình soạn thảo trang sẽ tải lại.

# Viết nội dung

Gõ nội dung vào trình soạn thảo theo cú pháp Markdown:

![Viết nội dung trong trình soạn thảo Markdown](/api/v1/media/150ba6469ab071866cbd9918b24b6ecaa5e5fe205dff9fe69c3dbfaab58449f7.png)

Một số cú pháp hay dùng:

| Bạn gõ | Kết quả |
| ------ | ------- |
| `# Tiêu đề cấp 1` | Tiêu đề lớn |
| `## Tiêu đề cấp 2` | Tiêu đề nhỏ hơn |
| `**chữ đậm**` | **chữ đậm** |
| `*chữ nghiêng*` | *chữ nghiêng* |
| `- Mục danh sách` | Danh sách không thứ tự |
| `1. Mục danh sách` | Danh sách có thứ tự |
| `- [ ] Việc cần làm` | Ô checkbox |
| `> Trích dẫn` | Đoạn trích dẫn |
| `[Google](https://www.google.com)` | [Google](https://www.google.com) |

Toàn bộ cú pháp được hỗ trợ có trong bài [Syntax](/market/items/markdown/docs/syntax), bạn cũng có thể mở bài này bằng nút **Cú pháp** trên thanh công cụ. Để chèn ảnh, video hay tệp, nhấn **Thêm media** và chọn tệp trong thư viện media. Các công cụ khác của trình soạn thảo (phím tắt, tìm và thay thế, xem HTML, toàn màn hình) được giới thiệu trong bài [Tổng quan plugin Markdown](/market/items/markdown/docs/tong-quan-plugin-markdown).

# Lưu, xem trước và xuất bản

Các nút trên thanh tiêu đề giúp bạn lưu nháp, xem trước và xuất bản:

![Thanh tiêu đề của bài viết](/api/v1/media/8a405b400f73de2a1ee565bcd840ba368bec326e40507e0dd8c58bca34ede3a0.png)

1. **Xuất bản**: xuất bản bài viết lên website. Nút chỉ bật khi bài đã có tiêu đề, và hỏi lại trước khi xuất bản. Với bài đã xuất bản, nút này được thay bằng **Cập nhật**.
2. **Tiêu đề** của bài viết hoặc trang.
3. **Lưu**: lưu bài mà không xuất bản (bài vẫn ở trạng thái nháp). Bạn cũng có thể nhấn `Ctrl + S` (`Cmd + S` trên macOS) ngay trong trình soạn thảo.
4. **Xem trước**: bật sau khi bài được lưu lần đầu, mở bài trên website trong tab mới để bạn kiểm tra nội dung Markdown hiển thị ra sao trước khi xuất bản.
5. **Cài đặt**: mở bảng cài đặt bên phải, nơi bạn đã chọn kiểu nội dung và trình soạn thảo.

Sau khi xuất bản, nội dung Markdown được chuyển sang HTML và hiển thị theo giao diện của theme. Muốn sửa bài, bạn chỉ cần mở lại bài, sửa nội dung Markdown rồi nhấn **Cập nhật**.
