<!--
Mirrored from official marketplace documentation.
Source: https://ezyplatform.com/market/items/ezysupport/docs/mo-ta-tinh-nang-cai-dat-socket-voi-ezysupport
API: https://ezyplatform.com/api/v1/projects/ezysupport/docs/mo-ta-tinh-nang-cai-dat-socket-voi-ezysupport/markdown?lang=vi
Plugin: ezysupport | Fetched: 2026-11-30 | Lang: vi
Do not edit by hand — rerun target/mirror_official_docs.py to refresh.
-->

# Mô tả tính năng cài đặt socket với EzySupport

Nếu website của bạn dùng Socket server của EzyPlatform (ví dụ để chat, thông báo hoặc cập nhật dữ liệu theo thời gian thực), trình duyệt sẽ kết nối tới Socket server qua Websocket. Khi website chạy bằng `https://`, trình duyệt chỉ cho phép kết nối Websocket bảo mật (`wss://`), nên Socket server cũng cần có chứng chỉ SSL. Tính năng **Cài đặt socket** của EzySupport giúp bạn dùng lại chứng chỉ SSL (Let's Encrypt) đã cấp cho tên miền của website để bật SSL cho Websocket, và tự động cập nhật khi chứng chỉ được gia hạn, mà không phải gõ lệnh `openssl` hay `keytool` trên máy chủ.

#Mở trang cài đặt socket

Trong trang quản trị, chọn **EzySupport → Cài đặt socket**.

![Menu Cài đặt socket trong EzySupport](/api/v1/media/ec3f55d295b8b7b501548b8b0d997f84816b40b0b35402f7f19efa57063c7700.png)

Trang gồm hai phần: **Trình tải lại Socket SSL keystore** ở trên cùng để tự động cập nhật chứng chỉ, và phần **Socket SSL** để chọn chứng chỉ và tải lại SSL ngay.

![Trang Cài đặt socket](/api/v1/media/c68d5fa72f6dcaf7920345524c91f21e4a0634121bfe3b1a43ba8681a49edb59.png)

1. **Trình tải lại Socket SSL keystore**: nhấn **Bắt đầu** để bật tính năng tự động cập nhật chứng chỉ cho Socket server (xem phần 4). Khi đang chạy, nút đổi thành **Dừng** và **Khởi động lại**.
2. **Cert Pem Path**: đường dẫn tới tệp chứng chỉ trên máy chủ, mặc định là `/etc/letsencrypt/live/<tên miền website>/cert.pem`.
3. **Private Key Path**: đường dẫn tới tệp khoá riêng của chứng chỉ, mặc định là `/etc/letsencrypt/live/<tên miền website>/privkey.pem`.
4. **Tìm chứng chỉ**: tự tìm chứng chỉ Let's Encrypt phù hợp với tên miền website và điền sẵn hai đường dẫn ở trên.
5. **Lưu**: lưu hai đường dẫn mà không thay đổi SSL hiện tại của Socket server.
6. **Tải lại**: lưu hai đường dẫn, tạo lại keystore SSL cho Socket server từ chứng chỉ và bật Websocket SSL.

#Chuẩn bị chứng chỉ SSL

Tính năng này dùng chứng chỉ có sẵn trên máy chủ, không tự cấp chứng chỉ mới. Cách đơn giản nhất là cấp chứng chỉ cho tên miền website bằng tính năng **Cài đặt tên miền**, xem [Hướng dẫn sử dụng tính năng cài đặt tên miền với EzySupport](/market/items/ezysupport/docs/huong-dan-su-dung-tinh-nang-cai-dat-ten-mien-voi-ezysupport). Chứng chỉ do Certbot cấp được lưu trong thư mục `/etc/letsencrypt/live/<tên chứng chỉ>/`.

Tên miền dùng để tìm chứng chỉ là tên miền trong **Web URL** của EzyPlatform. Hãy chắc chắn ứng dụng EzyPlatform có quyền đọc các tệp chứng chỉ trong thư mục trên, và máy chủ đã cài `openssl` cùng `keytool` (có sẵn khi cài Java).

#Bật SSL cho Socket server

Phần này hướng dẫn chọn chứng chỉ rồi tải lại SSL cho Socket server lần đầu tiên.

##Tìm chứng chỉ

Nhấn **Tìm chứng chỉ**. EzySupport tìm trong thư mục `/etc/letsencrypt/live` theo thứ tự sau:

- Nếu có thư mục mang đúng tên miền website, chứng chỉ trong thư mục đó được chọn.
- Nếu không, EzySupport xem các chứng chỉ còn lại và chọn chứng chỉ dùng chung có bao gồm tên miền website (kể cả chứng chỉ wildcard như `*.example.com`). Nếu có nhiều chứng chỉ phù hợp, chứng chỉ hết hạn muộn nhất được chọn.

![Kết quả tìm chứng chỉ](/api/v1/media/256af2cafb6379e47e9160d42a6982040734c5cda1f85ac6eb8a031ca5174194.png)

1. Kết quả tìm kiếm: tên miền đã tìm thấy chứng chỉ, các tên miền mà chứng chỉ bao gồm và thời điểm hết hạn. Hai ô **Cert Pem Path** và **Private Key Path** được điền sẵn đường dẫn của chứng chỉ này.

Nếu không tìm thấy chứng chỉ nào phù hợp, trang hiển thị thông báo màu đỏ. Khi đó bạn cần cấp chứng chỉ bằng Certbot trước, hoặc tự nhập đường dẫn tới tệp chứng chỉ và tệp khoá riêng nếu chứng chỉ của bạn nằm ở nơi khác.

##Lưu và tải lại

Nhấn **Lưu** nếu bạn chỉ muốn ghi nhớ đường dẫn, hoặc nhấn **Tải lại** để áp dụng ngay. Trước khi lưu, EzySupport kiểm tra:

- Hai ô không được để trống.
- Hai tệp phải tồn tại trên máy chủ. Nếu không, ô đó báo **Tệp không tồn tại**.
- Tệp ở ô **Cert Pem Path** phải là chứng chỉ hợp lệ. Nếu không, ô đó báo **Tệp chứng chỉ không hợp lệ**.

Khi bạn nhấn **Tải lại**, EzySupport chuyển chứng chỉ sang dạng keystore mà Socket server dùng được và bật Websocket SSL trong cấu hình của Socket server. Mật khẩu của chứng chỉ và của keystore được tạo ngẫu nhiên ở lần đầu và lưu trên máy chủ, bạn không cần tự đặt.

![Thông báo tải lại thành công](/api/v1/media/ae8b051d09d71929ae18406a82e3436326a330cdacad8bd5fbd5e29ecfd6104b.png)

1. **Bảng điều khiển Socket**: mở trang quản lý Socket server để khởi động lại.

Socket server chỉ dùng chứng chỉ mới sau khi được khởi động lại, nên bạn cần vào **Bảng điều khiển Socket** và khởi động lại Socket server thủ công. Sau đó, giao diện website có thể kết nối tới Socket server qua `wss://`.

#Tự động cập nhật khi chứng chỉ được gia hạn

Chứng chỉ Let's Encrypt chỉ có hạn 90 ngày và thường được Certbot tự gia hạn. Nếu không cập nhật, Socket server sẽ tiếp tục dùng chứng chỉ cũ cho tới khi nó hết hạn và trình duyệt từ chối kết nối.

Để tránh việc này, nhấn **Bắt đầu** ở dòng **Trình tải lại Socket SSL keystore** rồi xác nhận. Khi trình tải lại đang chạy, EzySupport định kỳ kiểm tra tệp ở ô **Cert Pem Path**: nếu tệp đã được thay mới kể từ lần kiểm tra trước, EzySupport tự tạo lại keystore SSL từ chứng chỉ mới, giống như khi bạn nhấn **Tải lại**. Nếu tệp chưa đổi, không có gì xảy ra.

Trình tải lại chỉ cập nhật keystore. Socket server vẫn cần được khởi động lại để dùng chứng chỉ mới, vì vậy bạn nên khởi động lại Socket server định kỳ hoặc sau mỗi lần chứng chỉ được gia hạn. Nhấn **Dừng** nếu bạn không muốn EzySupport tự cập nhật nữa.

#Lưu ý

- Nếu chạy nhiều máy chủ EzyPlatform, mặc định trình tải lại chỉ chạy trên máy chủ chính.
- Nếu nhấn **Tải lại** mà nhận thông báo **Tải lại thất bại**, hãy kiểm tra máy chủ đã cài `openssl` và `keytool`, và ứng dụng EzyPlatform có quyền đọc tệp chứng chỉ và tệp khoá riêng.
- Sau khi khởi động lại Socket server, hãy mở website và kiểm tra các tính năng dùng Socket vẫn hoạt động bình thường.

Nếu gặp khó khăn, bạn có thể nhắn tin cho [Fanpage](https://www.facebook.com/youngmonkeys.org/) chính thức của Young Monkeys để được hỗ trợ.
