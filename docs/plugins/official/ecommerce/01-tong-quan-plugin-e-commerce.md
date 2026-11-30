<!--
Mirrored from official marketplace documentation.
Source: https://ezyplatform.com/market/items/ecommerce/docs/tong-quan-plugin-e-commerce
API: https://ezyplatform.com/api/v1/projects/ecommerce/docs/tong-quan-plugin-e-commerce/markdown?lang=vi
Plugin: ecommerce | Fetched: 2026-11-30 | Lang: vi
Do not edit by hand — rerun target/mirror_official_docs.py to refresh.
-->

# Tổng quan plugin E-Commerce

E-Commerce là plugin thương mại điện tử do Young Monkeys phát triển cho nền tảng EzyPlatform. Sau khi cài đặt, website của bạn có đủ các thành phần để bán hàng trực tuyến: sản phẩm, giỏ hàng, đơn hàng, thanh toán, vận chuyển, khuyến mãi, cửa hàng và kho. Bài viết này giới thiệu bức tranh tổng thể của plugin, giúp bạn biết mỗi tính năng nằm ở đâu và nên đọc tài liệu nào tiếp theo.

# Plugin gồm những thành phần nào

E-Commerce không chỉ là một trang quản trị: plugin gồm nhiều module, mỗi module chạy ở một phần khác nhau của EzyPlatform:

- **Admin plugin**: các màn hình quản trị trong menu **E-Commerce** để quản lý sản phẩm, đơn hàng, thanh toán, vận chuyển, cửa hàng và cài đặt.
- **Web plugin**: các trang và API phía website như chi tiết sản phẩm, giỏ hàng, thanh toán, theo dõi đơn hàng, voucher, hoa hồng và số dư của người dùng. Giao diện hiển thị do theme của bạn đảm nhận, theme gọi các API này để lấy dữ liệu.
- **Socket plugin**: nạp E-Commerce vào socket server để các plugin socket khác dùng được dữ liệu thương mại điện tử.
- **SDK**: các entity, service và repository dùng chung, để các plugin khác (cổng thanh toán, đơn vị vận chuyển, theme...) có thể mở rộng E-Commerce.

Toàn bộ dữ liệu được lưu trong các bảng có tiền tố `ecommerce_` trong database của EzyPlatform.

# Giao diện quản trị

Sau khi kích hoạt plugin, trang quản trị có thêm menu **E-Commerce**. Mọi màn hình quản lý đều có chung bố cục: bộ lọc và tìm kiếm ở trên, danh sách ở dưới, mỗi dòng mở được trang chi tiết.

![Danh sách đơn hàng trong trang quản trị](/api/v1/media/d6aea9874fe9267f8a167b98974ca8e6797472243fabc57bdca822eac8376aca.png)

## Menu E-Commerce

Menu E-Commerce gom các tính năng của plugin thành một danh sách. Bảng dưới đây xếp các mục theo nhóm công việc để bạn dễ hình dung.

![Menu E-Commerce](/api/v1/media/21cc0b853056599c08d4d5fd8c79a3bd47182ed8061dfbcb26fc71d86a64c1b4.png)

| Nhóm | Mục menu | Dùng để |
|---|---|---|
| Bán hàng | Các đơn hàng, Các vận đơn | Xử lý đơn hàng và theo dõi giao hàng |
| Sản phẩm | Các sản phẩm, Các danh mục sản phẩm, Các thẻ, Các bảng giá | Quản lý sản phẩm, cách phân loại và giá bán |
| Khuyến mãi | Các voucher, Tiếp thị liên kết | Mã giảm giá và link giới thiệu có hoa hồng |
| Tài chính | Các loại tiền, Các tỉ giá, Các ngân hàng, Các dịch vụ thanh toán | Tiền tệ, quy đổi và các kênh thanh toán |
| Vận chuyển | Các dịch vụ vận chuyển, Các quốc gia | Đơn vị vận chuyển và địa chỉ hành chính |
| Mạng lưới bán hàng | Các đại lý, Các kho chứa, Các nhà bán hàng, Các cửa hàng | Cửa hàng, chi nhánh, kho, đại lý và người bán |
| Tiện ích | Các công cụ, Cài đặt | Tạo link thanh toán và cấu hình plugin |

# Quản lý sản phẩm

Sản phẩm là trung tâm của plugin: đơn hàng, giỏ hàng, voucher và kho đều tham chiếu đến sản phẩm. Màn hình **Các sản phẩm** liệt kê mã, tên, giá, giá gốc, phần trăm chiết khấu, số lượng còn lại, số đã bán, cửa hàng, kiểu và trạng thái của từng sản phẩm.

![Danh sách sản phẩm](/api/v1/media/bda33634adcd6a6339c3699d9c09616239a4b8fc99e568b9bb48c6f3a85c1207.png)

Từ danh sách, bạn có thể tìm theo từ khoá, lọc theo kiểu, trạng thái hoặc sản phẩm cha, và dùng **Hành động hàng loạt** để đổi trạng thái hay kiểu của nhiều sản phẩm cùng lúc. Bấm vào một sản phẩm để mở trang chi tiết:

![Chi tiết sản phẩm](/api/v1/media/6ab119695e1681c5775635201298b50a1353d297052921e2e6d8463bb3116501.png)

Một sản phẩm có thể có:

- Giá và giá gốc theo từng loại tiền, phần trăm chiết khấu được tính tự động từ hai giá này.
- Giá và số lượng riêng theo kích thước, màu sắc và chất liệu, kèm ảnh riêng cho từng màu.
- Danh mục, bộ sưu tập, thẻ, thương hiệu và nhà cung cấp.
- Sản phẩm liên quan, sản phẩm con (thông qua sản phẩm cha) và bộ sản phẩm.
- Thông tin sách (tác giả, kiểu sách) nếu bạn bán sách.
- Mô tả chi tiết, siêu dữ liệu tuỳ chỉnh và lịch sử thay đổi.
- Số lượng theo từng kho chứa.

Giá và số lượng của nhiều sản phẩm có thể nhập một lần từ file Excel. Cách tạo sản phẩm từng bước có trong bài [Hướng dẫn tạo mới sản phẩm trong Admin](/market/items/ecommerce/docs/huong-dan-tao-moi-san-pham-trong-admin).

# Quản lý đơn hàng và vận đơn

Đơn hàng được tạo khi khách thanh toán trên website, hoặc do quản trị viên tạo trong admin. Màn hình **Các đơn hàng** mặc định chỉ hiện các đơn **Chờ xác nhận**, để bạn biết ngay đơn nào cần xử lý. Trạng thái mặc định này đổi được bằng **Trạng thái tìm kiếm đơn hàng mặc định** trong Cài đặt.

![Danh sách đơn hàng](/api/v1/media/85a54a1ca287acca05c6f3064f0af6ac78765b62a7ee28d28f33a2821aa79bfa.png)

Mỗi dòng cho biết sản phẩm trong đơn, người tạo, người phê duyệt, tổng tiền, kiểu đơn (COD hay trả trước), dịch vụ thanh toán và trạng thái. Trong trang chi tiết đơn hàng, quản trị viên xử lý đơn bằng các nút thao tác:

![Chi tiết đơn hàng](/api/v1/media/96f42a0e6e6994c013a68da4d1be980dc183843cd201015824f224edc38700ef.png)

- **Yêu cầu thanh toán**: gửi cho khách thông báo hoặc email nhắc thanh toán, có thể kèm mã QR chuyển khoản.
- **Chấp thuận (Chưa thanh toán)**: duyệt đơn và thu tiền sau, ví dụ đơn COD.
- **Chấp thuận (Đã thanh toán)**: duyệt đơn đã nhận đủ tiền.
- **Từ chối**: huỷ đơn.
- **Tải xuống hoá đơn**: xuất hoá đơn theo mẫu cấu hình trong **Cài đặt hoá đơn**.

Khi đơn cần giao, plugin tạo **vận đơn** gửi sang đơn vị vận chuyển. Trạng thái vận đơn được cập nhật qua callback của đơn vị vận chuyển và xem được trong **Các vận đơn**. Khách có thể chọn giao tận nhà, nhận tại cửa hàng hoặc nhận tại kho. Xem thêm [Hướng dẫn tạo đơn hàng mới trong Admin](/market/items/ecommerce/docs/huong-dan-tao-don-hang-moi-trong-admin) và [Mô tả chi tiết tính năng quản lý vận đơn](/market/items/ecommerce/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-van-don).

# Thanh toán, tiền tệ và vận chuyển

Nhóm tính năng này quyết định khách trả tiền bằng gì và nhận hàng ra sao:

- **Các loại tiền** và **Các tỉ giá**: bật các loại tiền website dùng (VND, USD, EUR...) và tỉ giá quy đổi giữa chúng.
- **Các ngân hàng**: danh sách ngân hàng dùng cho tài khoản nhận tiền của cửa hàng và mã QR chuyển khoản.
- **Các dịch vụ thanh toán**: các kênh thanh toán đang hoạt động. Một dịch vụ có thể là cổng thanh toán, dịch vụ theo dõi biến động số dư tài khoản (tự xác nhận đơn khi tiền về) hoặc dịch vụ kết hợp. Mỗi dịch vụ thường do một plugin riêng cung cấp. Xem [Hướng dẫn thiết lập dịch vụ thanh toán cho website](/market/items/ecommerce/docs/huong-dan-thiet-lap-dich-vu-thanh-toan-cho-website).
- **Các dịch vụ vận chuyển**: các đơn vị giao hàng và phí vận chuyển. Xem [Hướng dẫn thiết lập dịch vụ vận chuyển](/market/items/ecommerce/docs/huong-dan-thiet-lap-dich-vu-van-chuyen).
- **Các quốc gia**: quốc gia, tỉnh/thành, quận/huyện, phường/xã dùng trong form địa chỉ giao hàng.

# Khuyến mãi, tiếp thị liên kết và bảng giá

E-Commerce có sẵn các công cụ giúp tăng doanh số:

- **Các voucher**: mã giảm giá, quà tặng hoặc miễn phí vận chuyển. Voucher giảm theo số tiền hoặc phần trăm, có mức giảm tối đa, giá trị đơn tối thiểu, tổng số lượng và số lượng cho mỗi người, thời gian hiệu lực, và áp dụng được cho người dùng, sản phẩm hoặc danh mục cụ thể. Mỗi lần sử dụng đều được lưu lịch sử.
- **Tiếp thị liên kết**: tạo link giới thiệu cho người dùng hoặc nhà bán hàng, đơn hàng đến từ link được ghi nhận để tính hoa hồng.
- **Hoa hồng cho nhà bán hàng**: tính từ khách hàng do họ mang về, từ link tiếp thị và từ voucher. Mỗi cách tính có một trình tính riêng trong Cài đặt.
- **Các bảng giá**: thay đổi giá của nhiều sản phẩm cùng lúc, áp dụng thủ công, theo lịch hoặc giảm giá khi mua số lượng lớn.

# Cửa hàng, kho và đại lý

Plugin dùng được cho một cửa hàng duy nhất hoặc cho cả một mạng lưới bán hàng:

- **Các cửa hàng**: mỗi cửa hàng có chi nhánh, tài khoản ngân hàng, kho và đại lý riêng. Khách có thể chọn nhận hàng tại một chi nhánh.
- **Các kho chứa**: quản lý số lượng sản phẩm theo kho, có thể tính lại số lượng dựa trên lịch sử nhập xuất.
- **Các đại lý**: đại lý của cửa hàng, phân loại theo kiểu đại lý và thêm được kiểu tuỳ chỉnh trong Cài đặt.
- **Các nhà bán hàng**: người bán thuộc cửa hàng, gắn với hoa hồng hàng tháng.

# Phía website

Web plugin cung cấp những phần mà khách hàng nhìn thấy và sử dụng. Theme của website hiển thị chúng theo phong cách riêng:

- Trang sản phẩm và trang thanh toán nhanh cho một sản phẩm (`/ecommerce/products/{code}/checkout`), dùng được làm link thanh toán gắn vào bài viết hoặc landing page. Xem [Hướng dẫn gắn link thanh toán sản phẩm](/market/items/ecommerce/docs/huong-dan-gan-link-thanh-toan-san-pham).
- Giỏ hàng và trang thanh toán giỏ hàng (`/ecommerce/checkout/shopping-cart`): chọn địa chỉ, cách nhận hàng, voucher, phí vận chuyển và dịch vụ thanh toán.
- Trang kết quả thanh toán: nhận callback từ cổng thanh toán và hiển thị trạng thái đơn hàng, có mã QR khi thanh toán bằng chuyển khoản.
- Các API cho theme: danh sách sản phẩm, danh mục, bộ sưu tập, giỏ hàng, đơn hàng của tôi, voucher của tôi, số dư, hoa hồng, tính phí vận chuyển, đơn vị hành chính... Ví dụ gọi API giỏ hàng có trong bài [Hướng dẫn gọi API lấy số lượng và danh sách sản phẩm trong giỏ hàng](/market/items/ecommerce/docs/huong-dan-goi-api-lay-so-luong-va-danh-sach-san-pham-trong-gio-hang-de-hien-thi-len-giao-dien).

# Cài đặt

Hầu hết hành vi của plugin được điều chỉnh trong **E-Commerce > Cài đặt**. Đầu trang là các trình đánh chỉ mục tìm kiếm (sản phẩm, đơn hàng, vận đơn, cửa hàng, đơn vị hành chính...), có nút dừng và khởi động lại. Bên dưới là các nhóm cài đặt.

## Cài đặt chung

Nhóm này mở rộng dữ liệu mặc định của plugin cho phù hợp với mô hình kinh doanh của bạn: trạng thái đơn hàng mặc định khi mở danh sách, kiểu và trạng thái sản phẩm bổ sung, siêu dữ liệu sản phẩm tuỳ chỉnh, kiểu danh mục, kiểu sách, kiểu đại lý và trình soạn thảo mô tả.

![Cài đặt chung](/api/v1/media/dd4fa9a58ba26243123f065e04dc0775b0e08f6c8f4cb58b38c71410ef2f40fa.png)

## Quản lý đơn hàng và thanh toán

Nhóm **Quản lý đơn hàng** và **Cài đặt thanh toán** quyết định quy trình mua hàng: số sản phẩm tối đa trong giỏ, có bắt buộc email hay địa chỉ không, gửi thông báo và email nào cho khách khi đơn đổi trạng thái, có tạo mã QR khi yêu cầu thanh toán không, thời gian chờ thanh toán, tự động xác nhận đơn và công thức tính phí vận chuyển.

![Cài đặt thanh toán](/api/v1/media/142a0c57e6d02da3377d3ea045a88a4eba3118deefc8826c5265d59658240f45.png)

## Web, hoá đơn và các mẫu

**Web Settings** điều chỉnh những gì khách thấy trên website, ví dụ có hiện ô chọn quốc gia hay không. **Cài đặt hoá đơn** quy định ký hiệu hoá đơn và script tạo hoá đơn. **Các mẫu** chứa nội dung email và thông báo gửi cho khách và quản trị viên: đơn hàng mới, đang xem xét, được duyệt, bị từ chối, yêu cầu thanh toán, xác nhận thanh toán, đơn mới cho quản lý, hoa hồng của nhà bán hàng. Giải thích chi tiết từng cài đặt có trong bài [Mô tả chi tiết tính năng quản lý cài đặt](/market/items/ecommerce/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-cai-dat).

# Bắt đầu từ đâu

Nếu bạn mới cài plugin, nên thiết lập theo thứ tự sau để có thể nhận đơn hàng đầu tiên:

1. Bật loại tiền cho website trong **Các loại tiền**.
2. Tạo cửa hàng, chi nhánh và tài khoản ngân hàng trong **Các cửa hàng**.
3. Tạo danh mục, rồi thêm sản phẩm với giá và số lượng.
4. Thiết lập dịch vụ thanh toán và dịch vụ vận chuyển.
5. Rà lại **Cài đặt thanh toán** và các mẫu email, sau đó thử đặt một đơn trên website.

Mỗi bước có một bài hướng dẫn chi tiết riêng trong menu tài liệu bên trái.
