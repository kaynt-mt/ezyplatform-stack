<!--
Mirrored from official marketplace documentation.
Source: https://ezyplatform.com/market/items/markdown/docs/tong-quan-plugin-markdown
API: https://ezyplatform.com/api/v1/projects/markdown/docs/tong-quan-plugin-markdown/markdown?lang=vi
Plugin: markdown | Fetched: 2026-11-30 | Lang: vi
Do not edit by hand — rerun target/mirror_official_docs.py to refresh.
-->

# Tổng quan plugin Markdown

Plugin Markdown giúp bạn viết bài viết, trang và bình luận trên website EzyPlatform bằng cú pháp Markdown: bạn chỉ cần gõ văn bản với vài ký hiệu đơn giản như `#`, `**`, `-`, `|`, plugin sẽ tự chuyển nội dung thành HTML đẹp mắt khi hiển thị trên website. Bạn tập trung vào nội dung thay vì loay hoay với định dạng, và nội dung vẫn dễ đọc, dễ sửa ngay cả khi ở dạng văn bản thô.

# Plugin mang lại gì cho bạn

Sau khi cài đặt, plugin bổ sung các tính năng sau vào website của bạn:

- **Trình soạn thảo Markdown** cho bài viết, trang và bình luận trong trang quản trị, có đánh số dòng, chèn media, tìm và thay thế, xem HTML, phóng to toàn màn hình và các phím tắt quen thuộc.
- **Kiểu nội dung Markdown**: nội dung được lưu dưới dạng Markdown và được chuyển sang HTML khi hiển thị trên website, nên bạn có thể sửa lại bất cứ lúc nào mà không mất định dạng.
- **Hiển thị đầy đủ các cú pháp phổ biến**: tiêu đề, chữ đậm, nghiêng, gạch ngang, danh sách, danh sách việc cần làm (checkbox), bảng (có căn lề), trích dẫn, liên kết, hình ảnh, mã nguồn trên một dòng và khối mã nguồn có tô màu cú pháp, cùng HTML viết trực tiếp.
- **Trang Markdown trong menu quản trị** để tra nhanh các cú pháp cơ bản.

# Bật trình soạn thảo Markdown cho bài viết

Khi tạo hoặc sửa bài viết (hoặc trang), mở bảng cài đặt bên phải của trình soạn thảo:

![Chọn kiểu nội dung và trình soạn thảo Markdown](/api/v1/media/e3f076a0006de1ead4e734c9ce7d43460090af9633930c8f400fc0408d296de7.png)

1. **Kiểu nội dung**: chọn **Markdown** để website hiểu nội dung là Markdown và chuyển sang HTML khi hiển thị.
2. **Trình soạn thảo**: chọn **Markdown** để chuyển sang trình soạn thảo Markdown. Trang sẽ tải lại với trình soạn thảo mới.

Hướng dẫn từng bước tạo bài viết hoặc trang có trong bài [Tạo bài viết hoặc trang mới bằng Markdown](/market/items/markdown/docs/tao-bai-viet-hoac-trang-moi-bang-markdown).

# Trình soạn thảo Markdown

Trình soạn thảo là một vùng văn bản có đánh số dòng, phía trên là thanh công cụ. Phần này giới thiệu thanh công cụ, các phím tắt, cách tìm và thay thế, và cách xem HTML mà plugin tạo ra.

## Thanh công cụ

![Trình soạn thảo Markdown](/api/v1/media/150ba6469ab071866cbd9918b24b6ecaa5e5fe205dff9fe69c3dbfaab58449f7.png)

1. **Thêm media**: mở thư viện media để chọn tệp, plugin chèn đoạn Markdown tương ứng vào vị trí con trỏ. Ảnh được chèn dưới dạng `![tên ảnh](đường dẫn)`, video và âm thanh được chèn thành trình phát, các tệp khác được chèn thành liên kết.
2. **HTML**: xem nội dung HTML được tạo ra từ Markdown (xem mục bên dưới).
3. **Cú pháp**: mở bài hướng dẫn [cú pháp Markdown](/market/items/markdown/docs/syntax) trong tab mới.
4. **Phóng to**: mở trình soạn thảo toàn màn hình để viết bài dài thoải mái hơn. Nhấn lại nút này hoặc phím `Esc` để thu nhỏ.
5. **Số dòng**: giúp bạn định vị nhanh từng dòng khi bài viết dài.

## Phím tắt

Trình soạn thảo hỗ trợ các phím tắt sau (trên macOS dùng `Cmd` thay cho `Ctrl`):

| Phím tắt | Tác dụng |
| -------- | -------- |
| `Ctrl + S` | Lưu bài viết |
| `Ctrl + Z` | Hoàn tác |
| `Ctrl + Shift + Z` | Làm lại |
| `Tab` | Thụt lề các dòng đang chọn thêm 2 dấu cách |
| `Shift + Tab` | Giảm thụt lề các dòng đang chọn |
| `Ctrl + Shift + F` | Mở hộp tìm và thay thế |
| `Esc` | Đóng hộp tìm và thay thế, thoát chế độ toàn màn hình |

## Tìm và thay thế

Nhấn `Ctrl + Shift + F` (hoặc `Cmd + Shift + F`) trong trình soạn thảo để mở hộp tìm và thay thế. Các chỗ khớp với từ cần tìm được tô sáng ngay trong nội dung.

![Hộp tìm và thay thế](/api/v1/media/275283d31f9e5ebe936316bd8b9ce0ac77a5711739dc2231e572cbd8de1659ff.png)

1. Ô nhập nội dung cần tìm.
2. Ô nhập nội dung thay thế. Nhấn `Enter` tại ô này để thay thế chỗ tìm thấy tiếp theo.
3. **Thay thế** thay một chỗ tìm thấy tiếp theo, **Thay tất cả** thay mọi chỗ trong bài.
4. **Đóng** hộp tìm và thay thế (hoặc nhấn `Esc`).

## Xem HTML

Nhấn nút **HTML** trên thanh công cụ để xem HTML mà plugin tạo ra từ nội dung Markdown của bạn. Chế độ này chỉ để xem, giúp bạn kiểm tra kết quả chuyển đổi.

![Xem HTML được tạo từ Markdown](/api/v1/media/6df7221aa591b062e5a97b5028b380e217086acd00f0d5949e7fc097437dbefd.png)

1. Nhấn **Markdown** để quay lại trình soạn thảo.
2. Nội dung HTML được định dạng thụt lề cho dễ đọc.

# Nội dung hiển thị trên website

Khi bài viết có kiểu nội dung Markdown được xuất bản, plugin chuyển nội dung sang HTML và website hiển thị nó theo giao diện của theme. Ví dụ, đoạn Markdown trong ảnh trình soạn thảo ở trên được hiển thị như sau:

![Nội dung Markdown hiển thị trên website](/api/v1/media/d57747bab45f78ffeb0f24f4c0ea544cf2e5598d44465f2e6dfa05481cdfb306.png)

Một số điểm đáng chú ý:

- Bảng hỗ trợ căn lề trái, giữa, phải cho từng cột. Muốn có dấu `|` bên trong một ô thì viết `\\|`, như ô "Email | Chat" ở trên.
- Danh sách việc cần làm viết bằng `- [ ]` và `- [x]` được hiển thị thành ô checkbox.
- Khối mã nguồn có ghi tên ngôn ngữ ngay sau ba dấu backtick mở khối (ví dụ java) được tô màu các từ khoá.

Màu sắc, phông chữ và khoảng cách cụ thể phụ thuộc vào theme bạn đang dùng. Toàn bộ cú pháp được hỗ trợ có trong bài [Syntax](/market/items/markdown/docs/syntax).

# Trang Markdown trong trang quản trị

Plugin thêm mục **Markdown** vào menu trang quản trị. Đây là trang tra cứu cú pháp kèm ví dụ trực quan, tiện để bạn mở song song khi đang viết bài.

![Trang tra cứu cú pháp Markdown](/api/v1/media/61a7aba06d130353283bade4e262c0332cc418ed6e8941f08e0d9f5375f388f9.png)

1. Ô **Tìm cú pháp** lọc nhanh các thẻ theo từ khoá. Bấm một nhãn bên dưới (Tiêu đề, Bảng, Mã nguồn...) để nhảy tới thẻ tương ứng.
2. Mỗi thẻ đặt cạnh nhau phần **Bạn gõ** và **Kết quả**, kết quả được hiển thị đúng như khi đăng bài.
3. Nút sao chép đưa cú pháp vào bộ nhớ tạm, nút **Thử** đưa ví dụ xuống khung **Thử ngay**.

Ở cuối trang, khung **Thử ngay** cho bạn gõ Markdown và xem kết quả ngay lập tức, nội dung ở đây không được lưu:

![Khung Thử ngay](/api/v1/media/20687b14484e33d51ca21d432eeaf6a72fbe72a1bf79904060b935785b741d70.png)

1. Gõ hoặc dán nội dung Markdown vào khung bên trái.
2. Kết quả hiển thị ở khung bên phải sau khi bạn ngừng gõ. Nút **Sao chép** lấy lại nội dung đã gõ, nút **Cài lại** đưa khung về nội dung mẫu ban đầu.

Bên dưới khung Thử ngay là bảng phím tắt của trình soạn thảo.
