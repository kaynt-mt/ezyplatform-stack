<!--
Mirrored from official marketplace documentation.
Source: https://ezyplatform.com/market/items/graphql/docs/huong-dan-cach-lien-ket-va-goi-thu-mcp-server-tren-codex
API: https://ezyplatform.com/api/v1/projects/graphql/docs/huong-dan-cach-lien-ket-va-goi-thu-mcp-server-tren-codex/markdown?lang=vi
Plugin: graphql | Fetched: 2026-11-30 | Lang: vi
Do not edit by hand — rerun target/mirror_official_docs.py to refresh.
-->

#Giới thiệu
**MCP Server** là công cụ giúp *Codex kết nối với hệ thống bên ngoài để đọc dữ liệu, truy xuất API, lấy schema hoặc thực hiện một số tác vụ hỗ trợ lập trình*. Với EzyPlatform, việc liên kết MCP Server giúp Codex có thể giao tiếp với hệ thống Publishing, từ đó hỗ trợ kiểm tra API, schema và các tài nguyên liên quan nhanh hơn ngay trong môi trường làm việc. Bài viết này sẽ hướng dẫn chi tiết cách liên kết MCP Server với Codex và gọi thử để kiểm tra kết nối.

Nếu bạn chưa biết cách xem danh sách API trên EzyPlatform, hãy tham khảo bài hướng dẫn chi tiết tại: <a href="https://ezyplatform.com/market/items/graphql/docs/huong-dan-truy-cap-xem-danh-sach-loai-api?lang=vi" target="_blank">
    Hướng dẫn truy cập và xem danh sách loại API trên EzyPlatform</a>

# Mở khu vực Codex trong trình soạn thảo

Trước tiên, tại giao diện làm việc của VS Code hoặc môi trường đang tích hợp Codex, bạn mở tab Codex ở thanh bên phải.Tại khu vực này, bạn chọn biểu tượng tài khoản hoặc **menu cài đặt**, sau đó bấm **Codex settings** để vào phần cấu hình.

![1.png](/api/v1/media/625848ccac275f2384b5c4608abc0e37a008bb289595de49d9ec84dc68e689c1.png)

Sau khi mở trang Codex Settings, bạn tìm đến menu MCP Servers ở thanh điều hướng bên trái.

![2.png](/api/v1/media/3c545b1f5bc579b6cbb288914821e252ddd4826414923742bf28dd7a36a337ea.png)

# Truy cập mục MCP servers

Trong trang Codex Settings, hệ thống sẽ hiển thị form cấu hình server.Bạn chọn kiểu kết nối Streamable HTTP. Sau đó, bấm Add server để thêm MCP Server mới.

![5.png](/api/v1/media/9f37f038aeac755d82366d61525538de4dc5fc2c00eed733ce54f6b2bcac3da8.png)

Đây là kiểu kết nối phù hợp khi MCP Server được cung cấp qua một URL HTTP/HTTPS.

# Nhập thông tin MCP Server

Tiếp theo, tại trường URL, bạn nhập địa chỉ MCP Server của hệ thống Publishing, ví dụ như ảnh dưới đây.

![8.png](/api/v1/media/b26c8e52eabd812c441d8355617aa07c516ee861b78a6d2c73d96b9e144f2376.png)

**Lưu ý:** URL cần trỏ đúng đến endpoint MCP. Nếu chỉ nhập domain chính mà chưa có đường dẫn MCP, kết nối có thể không gọi được đúng server.

# Lấy Access Token từ trang quản trị EzyPlatform

Để MCP Server xác thực được người dùng, bạn cần lấy Access Token từ trang quản trị EzyPlatform.Bạn truy cập trang admin, ví dụ: `https://publishing-admin.ezyplatform.com/?lang=vi`

![7.png](/api/v1/media/b0e6667e58a2190b111c8dac639bc8e4fc1dc9e4e6a6a697a7b467d63e5eb49f.png)<br>

Sau đó vào phần Hồ sơ quản trị viên.Tại đây, tìm mục **Access Token và bấm Sao chép để copy token**.

![6.png](/api/v1/media/97a82ffea2fbd93e133fb0174d90f69b7afeab3b386108c2ff2df8a445f1a546.png)

**Lưu ý bảo mật:** Không chia sẻ Access Token công khai, không đưa token vào tài liệu public, ảnh chụp màn hình hoặc mã nguồn dùng chung.

# Cấu hình Authorization Header

Quay lại màn hình cấu hình MCP Server trong Codex.Tại phần Headers, thêm một header mới và nhập thông tin. Trong đó <access_token> là token vừa sao chép từ trang quản trị EzyPlatform.

![6.1.png](/api/v1/media/406fb69f4a62c7bbbbb8a417d689b2612982b5dcf934d8e0a2f58ee317b1aa5a.png)

Sau khi nhập xong, bấm **Save** để lưu cấu hình.

# Kiểm tra trạng thái MCP Server

Sau khi lưu, MCP Server sẽ xuất hiện trong danh sách Servers.Nếu nút bật/tắt hiển thị trạng thái đang bật, nghĩa là server đã được thêm vào Codex.

![10.png](/api/v1/media/1ac8c08d90e8a3ea050da6375ac2d1ded101fa9c2ae96b4cf747f67ad01ebbb0.png)

Trong trường hợp Codex chưa nhận server ngay, bạn có thể bấm **Restart extension** để khởi động lại extension và tải lại cấu hình MCP.

# Gọi thử MCP Server

Sau khi kết nối thành công, bạn có thể gọi thử bằng cách yêu cầu Codex kiểm tra MCP Server, ví dụ sẽ hiển thị kết quả như ảnh dưới đây.

![12.png](/api/v1/media/d17057bc95d0c0db0aa9e01e730943534a14d3c9eac17ffc3d6e819d137f95e9.png)

Điều này cho thấy Codex đã kết nối được với MCP Server và có thể truy xuất thông tin từ hệ thống Publishing.

# Một số lỗi thường gặp

Nếu kết nối không thành công, bạn nên kiểm tra lại các điểm sau:

- Sai URL MCP Server: cần dùng đúng endpoint, ví dụ /graphql/mcp.
- Sai hoặc thiếu Authorization Header: cần nhập đúng key là Authorization.
- Chưa restart extension: sau khi lưu MCP Server, nên bấm Restart extension nếu Codex chưa nhận cấu hình mới.

👉 Nếu trong quá trình cài đặt bạn gặp khó khăn cần hỗ trợ cài đặt nhanh hoặc xử lý lỗi kỹ thuật? Hãy Inbox [Fanpage](https://www.facebook.com/youngmonkeys.org/)  chính thức của Young Monkeys để được hỗ trợ nhanh chóng nhé!