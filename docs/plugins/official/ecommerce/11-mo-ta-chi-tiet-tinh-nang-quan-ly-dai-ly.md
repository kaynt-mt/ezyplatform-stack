<!--
Mirrored from official marketplace documentation.
Source: https://ezyplatform.com/market/items/ecommerce/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-dai-ly
API: https://ezyplatform.com/api/v1/projects/ecommerce/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-dai-ly/markdown?lang=vi
Plugin: ecommerce | Fetched: 2026-11-30 | Lang: vi
Do not edit by hand — rerun target/mirror_official_docs.py to refresh.
-->

# Mô tả chi tiết tính năng quản lý đại lý

Tính năng quản lý đại lý giúp cửa hàng lưu lại toàn bộ đối tác trong chuỗi phân phối: nhà phân phối, đại lý các cấp, thương hiệu, nhà cung cấp, nhà xuất bản và công ty phát hành. Với mỗi đối tác, bạn quản lý thông tin liên hệ, người phụ trách, các thành viên được làm việc cùng đại lý và danh sách sản phẩm đại lý được phân phối.

Bài viết đi lần lượt từ danh sách đại lý, cách tạo một đại lý mới, trang chi tiết với thành viên và sản phẩm, cho tới cách gắn thương hiệu và nhà cung cấp vào sản phẩm.

# Các loại đại lý

Mỗi đại lý có một **Loại**, quyết định đại lý được dùng ở đâu trong hệ thống:

- **Đại lý**: đại lý bán hàng, có thể xếp thành nhiều cấp dưới một nhà phân phối.
- **Công ty phát hành**: nhà phân phối hoặc công ty phát hành; với sản phẩm là sách, đây là công ty phát hành trong phần thông tin sách.
- **Thương hiệu** và **Nhà cung cấp**: được gắn vào sản phẩm ở mục **Các thương hiệu** và **Các nhà cung cấp** của trang chi tiết sản phẩm.
- **Nhà xuất bản**: được chọn trong phần thông tin sách của sản phẩm.

Nếu cần thêm loại khác, khai báo ở menu **E-Commerce > Cài đặt**, mục **Các kiểu đại lý cấp bổ sung**:

![Cài đặt các kiểu đại lý bổ sung](/api/v1/media/a5b593dc87c683b932e6d73d35aa25b6cee579694064916cd2e4f1bcbd28c1d5.png)

1. Nhập tên các loại mới, cách nhau bởi dấu phẩy, ví dụ `WHOLESALER,RETAILER`, rồi lưu cài đặt. Các loại này xuất hiện thêm trong ô **Loại** của form đại lý và bộ lọc danh sách.

# Danh sách đại lý

Menu **E-Commerce > Các đại lý** hiển thị đại lý của tất cả cửa hàng. Mỗi cửa hàng cũng có bảng **Các đại lý** riêng trong trang chi tiết cửa hàng, chỉ gồm đại lý của cửa hàng đó.

![Danh sách đại lý](/api/v1/media/f4020d2d55a1b61998b6c94dbc1082191419a36389035fd40076cd3c5dcd55c9.png)

1. **Thêm mới**: mở form tạo đại lý.
2. Bộ lọc theo **Trạng thái**, **Loại**, ô **Tìm kiếm** theo từ khoá (id, mã, tên, email hoặc số điện thoại) và số dòng mỗi trang.
3. **Loại**, **Mã** và **Tên hiển thị** của đại lý. Bấm vào tên để mở trang chi tiết.
4. **Cấp độ đại lý** và **Trạng thái** (**Đã kích hoạt** hoặc **Chưa kích hoạt**).
5. **Các hành động**: xem chi tiết, ngừng kích hoạt (hoặc kích hoạt lại với đại lý đang tạm ngưng), sửa và xoá.

Bảng còn cho biết cửa hàng sở hữu, số điện thoại, địa chỉ đầy đủ và thời điểm tạo của từng đại lý.

# Tạo đại lý mới

Đại lý luôn thuộc về một cửa hàng. Bấm **Thêm mới** ở trang **Các đại lý** của menu thì đại lý được tạo cho cửa hàng mặc định; để tạo đại lý cho cửa hàng khác, mở trang chi tiết cửa hàng đó rồi bấm **Thêm mới** ở bảng **Các đại lý**. Ví dụ dưới đây tạo đại lý cấp 2 trực thuộc nhà phân phối miền Bắc của cửa hàng Tiệm bánh Mây.

![Form thêm đại lý](/api/v1/media/83e7133ded2a26b85b85b3aaabc5ae12fbb6cf517481ba8425bf8b966efe6165.png)

1. **Cửa hàng** sở hữu đại lý.
2. **Loại** đại lý, **Mã** và **Tên hiển thị** (bắt buộc). Tên hiển thị không được trùng với đại lý khác trong cùng cửa hàng; mã là mã nội bộ để tra cứu, nên đặt ngắn và duy nhất.
3. **Đại lý cha**: gõ để chọn đại lý cấp trên, ví dụ nhà phân phối mà đại lý này lấy hàng.
4. Người phụ trách đại lý: **Người quản lý (Quản trị viên)** là một tài khoản quản trị, **Người quản lý (Người dùng)** là một tài khoản người dùng trên website. Gõ tên đăng nhập để chọn.
5. Địa chỉ: **Quốc gia**, **Tỉnh/Thành phố**, **Quận/Huyện**, **Phường/Xã** và **Địa chỉ** chi tiết. Danh sách tỉnh, huyện, xã lấy từ dữ liệu của tính năng [quản lý các quốc gia](/market/items/ecommerce/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-cac-quoc-gia).
6. **Email** và **Số điện thoại** liên hệ.
7. **Cấp độ đại lý** (số nguyên từ 0, ví dụ 1 cho nhà phân phối, 2 cho đại lý cấp dưới) và **Trạng thái** ban đầu.
8. **Gửi đi**: lưu đại lý và mở trang chi tiết của đại lý vừa tạo.

Form sửa đại lý có các trường giống form thêm mới.

# Trang chi tiết đại lý

Bấm vào tên đại lý hoặc biểu tượng xem trong danh sách để mở trang chi tiết. Trang gồm ba phần: thông tin đại lý, các thành viên và các sản phẩm.

## Thông tin đại lý

Phần đầu trang hiển thị những gì đã nhập ở form, kèm liên kết tới cửa hàng và đại lý cha.

![Chi tiết đại lý](/api/v1/media/0434d9e357fcc6e2fc53d9db69987f1d823e0a153937448ade047b792c4733cc.png)

1. **Sửa**: mở form sửa đại lý.
2. **Loại**, **Mã** và **Tên** của đại lý.
3. **Đại lý cha**, bấm để mở trang chi tiết đại lý cấp trên.
4. Người quản lý là quản trị viên và người quản lý là người dùng.
5. **Cấp độ đại lý** và **Trạng thái**.
6. **Xoá**: xoá đại lý. Đại lý bị xoá được chuyển sang trạng thái đã xoá và không còn hiện trong danh sách.

## Các thành viên

Thành viên là những tài khoản làm việc cho đại lý. Một đại lý có thể có cả thành viên là quản trị viên lẫn thành viên là người dùng trên website.

![Các thành viên của đại lý](/api/v1/media/069a1a183985fb8df0c6daf816be07219c3fad5ba54e2514ffab9484ac7222a6.png)

1. **Thêm thành viên quản trị** và **Thêm thành viên người dùng**: mở hộp tìm kiếm tài khoản, chọn tài khoản để thêm vào đại lý. Tài khoản được thêm sẽ được gán vai trò **Agency Member**, dùng để phân quyền riêng cho thành viên đại lý ở phần quản lý vai trò của EzyPlatform.
2. Lọc thành viên theo **Loại** và tìm theo từ khoá.
3. **Loại** thành viên: **Quản trị viên** hoặc **Người dùng**.
4. **Các hành động**: xem tài khoản và loại thành viên khỏi đại lý.

## Các sản phẩm của đại lý

Bảng **Các sản phẩm** liệt kê những sản phẩm đại lý được phân phối, cùng giá, giá gốc, phần trăm chiết khấu, số lượng còn lại và trạng thái của sản phẩm.

![Các sản phẩm của đại lý](/api/v1/media/ffcd6f599e339a0cbff9253e651e614c90ea8ea5ce1be2f180ccc6dc816f2494.png)

1. **Thêm mới**: chuyển bảng sang chế độ thêm sản phẩm.
2. **Hành động hàng loạt** cho các sản phẩm được đánh dấu: gỡ khỏi đại lý, nhập giá từ file, xuất file, giảm giá, đổi trạng thái... rồi bấm **Thực thi**. Các hành động này giống ở trang danh sách sản phẩm (xem bài [quản lý các tính năng hàng loạt](/market/items/ecommerce/docs/mo-ta-chi-tiet-quan-ly-cac-tinh-nang-hang-loat)).
3. Tìm sản phẩm theo từ khoá và lọc theo **Trạng thái**.
4. **Các hành động**: mở trang sản phẩm trên website, sửa sản phẩm và gỡ sản phẩm khỏi đại lý.

Sau khi bấm **Thêm mới**, bảng hiển thị các sản phẩm của cửa hàng chưa có trong đại lý:

![Thêm sản phẩm vào đại lý](/api/v1/media/53638a4db5a92ebe472115bc3a8a60ccdbbbd74bcf37fc2de3bd7be06f16f258.png)

1. **Xong**: kết thúc việc thêm và quay lại danh sách sản phẩm của đại lý.
2. Chọn **Thêm sản phẩm vào đại lý** rồi bấm **Thực thi** để thêm cùng lúc mọi sản phẩm đã đánh dấu.
3. Ô đánh dấu sản phẩm.
4. Biểu tượng dấu cộng: thêm từng sản phẩm vào đại lý.

# Gắn thương hiệu và nhà cung cấp cho sản phẩm

Đại lý loại **Thương hiệu** và **Nhà cung cấp** được gắn vào sản phẩm ngay trong trang chi tiết sản phẩm (menu **E-Commerce > Các sản phẩm**, mở một sản phẩm):

![Thương hiệu và nhà cung cấp của sản phẩm](/api/v1/media/c1cad1af076041eec8faa5c5d7d8b710dbadc05a8b76e2c3794e9f032d6eb2c3.png)

1. **Các thương hiệu**: gõ tên để chọn một đại lý loại Thương hiệu rồi bấm **Thêm**. Danh sách bên dưới là các thương hiệu đã gắn, bấm biểu tượng thùng rác để gỡ.
2. **Các nhà cung cấp**: tương tự, với đại lý loại Nhà cung cấp.

Sản phẩm được gắn theo cách này cũng xuất hiện trong bảng **Các sản phẩm** ở trang chi tiết của thương hiệu hoặc nhà cung cấp đó. Với sản phẩm là sách, nhà xuất bản và công ty phát hành được chọn trong phần **Thông tin sách** của sản phẩm.

# Lưu ý khi quản lý đại lý

- Đặt **Cấp độ đại lý** và **Đại lý cha** nhất quán (ví dụ nhà phân phối cấp 1, đại lý cấp 2) để dễ lọc và theo dõi cây phân phối.
- Khi tạm ngừng hợp tác, hãy ngừng kích hoạt đại lý thay vì xoá để giữ lại thông tin và lịch sử.
- Đại lý tạo từ menu **Các đại lý** thuộc cửa hàng mặc định; với hệ thống nhiều cửa hàng, hãy tạo đại lý từ trang chi tiết của đúng cửa hàng.
- Muốn thành viên đại lý chỉ thấy đúng phần việc của mình, hãy cấp quyền cho vai trò **Agency Member** thay vì cấp quyền cho từng tài khoản.
