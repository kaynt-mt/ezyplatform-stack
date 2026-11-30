<!--
Mirrored from official marketplace documentation.
Source: https://ezyplatform.com/market/items/ecommerce/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-cac-nha-ban-hang
API: https://ezyplatform.com/api/v1/projects/ecommerce/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-cac-nha-ban-hang/markdown?lang=vi
Plugin: ecommerce | Fetched: 2026-11-30 | Lang: vi
Do not edit by hand — rerun target/mirror_official_docs.py to refresh.
-->

# Mô tả chi tiết tính năng quản lý các nhà bán hàng

Nhà bán hàng là người dùng hoặc quản trị viên được hưởng hoa hồng khi bán được hàng cho cửa hàng: cộng tác viên, đại lý bán lẻ, nhân viên kinh doanh hay KOL. Tính năng quản lý nhà bán hàng giúp bạn chỉ định ai là nhà bán hàng của từng cửa hàng, đặt tỷ lệ hoa hồng, gắn khách hàng cho từng nhà bán hàng, theo dõi hoa hồng theo tháng và đánh dấu đã chi trả.

Bài viết đi từ danh sách nhà bán hàng, cách thêm nhà bán hàng và khách hàng được liên kết, tới cách hoa hồng được tính, theo dõi và chi trả.

# Danh sách nhà bán hàng

Menu **E-Commerce > Các nhà bán hàng** hiển thị nhà bán hàng của tất cả cửa hàng. Trang chi tiết mỗi cửa hàng cũng có bảng **Các nhà bán hàng** riêng của cửa hàng đó.

![Danh sách nhà bán hàng](/api/v1/media/ff2b39eb5a389f9a8dce6f1a06b292b2a9c63acf30269d0f55ba1267a911de0a.png)

1. **Thêm mới**: mở hộp thêm nhà bán hàng.
2. Bộ lọc theo **Trạng thái**, ô **Tìm kiếm** theo từ khoá và số dòng mỗi trang.
3. **Tên đăng nhập** và **Tên hiển thị** của nhà bán hàng; trong ngoặc là loại tài khoản (**Người dùng** hoặc **Quản trị viên**).
4. **Phần trăm hoa hồng** của nhà bán hàng và **Tổng số dư**, tức số hoa hồng đã được cộng nhưng chưa chi trả (xem phần Theo dõi và chi trả hoa hồng bên dưới).
5. **Các hành động**: xem chi tiết, sửa và xoá nhà bán hàng.

# Thêm nhà bán hàng

Bấm **Thêm mới** ở danh sách, hoặc ở bảng **Các nhà bán hàng** trong trang chi tiết cửa hàng:

![Thêm mới nhà bán hàng](/api/v1/media/2b20eb330ecdca49f943f8b9b71b5d55ee7efdfa695d35d3d5982032d661f8c1.png)

1. **Cửa hàng** mà nhà bán hàng bán hàng cho (khi thêm từ trang cửa hàng thì đã chọn sẵn).
2. **Loại** tài khoản: **Người dùng** (tài khoản trên website) hoặc **Quản trị viên**.
3. **Nhà bán hàng**: gõ tên đăng nhập để chọn tài khoản.
4. **Phần trăm hoa hồng** (0–100) mặc định của nhà bán hàng, dùng khi voucher hoặc mã tiếp thị liên kết không tự đặt mức hoa hồng.

Bấm **Thêm** để lưu. Tài khoản được thêm sẽ có vai trò **Seller**, dùng để phân quyền riêng cho nhà bán hàng. Hộp **Sửa** có các trường giống hộp thêm mới.

Mỗi cửa hàng còn có **Hoa hồng mặc định cho nhà bán hàng**, đặt trong form sửa cửa hàng:

![Hoa hồng mặc định cho nhà bán hàng](/api/v1/media/9c6b271bb2338b35f7256cb91d22d4cbe7dc4cfd0c9a4036c1026a477d10e329.png)

1. Tỷ lệ này được dùng khi chạy **Trình thêm nhà bán hàng cho cửa hàng mặc định** ở phần cài đặt (xem phần Cài đặt tính hoa hồng bên dưới).

# Trang chi tiết nhà bán hàng

Bấm vào nhà bán hàng hoặc biểu tượng xem trong danh sách để mở trang chi tiết. Trang gồm thông tin nhà bán hàng, các khách hàng được liên kết, tổng hoa hồng theo năm và tháng, và lịch sử hoa hồng.

## Thông tin nhà bán hàng

Phần đầu trang hiển thị cửa hàng, tài khoản, liên hệ và số dư của nhà bán hàng.

![Chi tiết nhà bán hàng](/api/v1/media/db73b96fe535a24c2f4e417a6278725ce81dcb97aa556768d1f580eb1856c379.png)

1. **Sửa**: đổi cửa hàng, tài khoản hoặc phần trăm hoa hồng.
2. **Nhà bán hàng**: tên hiển thị, tên đăng nhập và loại tài khoản, bấm để mở trang tài khoản.
3. **Phần trăm hoa hồng** mặc định của nhà bán hàng.
4. **Tổng số dư** theo loại tiền đang chọn. Số dư được tính riêng cho từng loại tiền, đổi loại tiền ở ô bên cạnh để xem.
5. **Xoá**: gỡ tài khoản khỏi danh sách nhà bán hàng của cửa hàng và thu hồi vai trò **Seller**. Lịch sử hoa hồng và số dư của tài khoản vẫn được giữ lại.

## Các khách hàng được liên kết

Khách hàng được liên kết là những người mua do nhà bán hàng phụ trách. Mỗi đơn hàng mà khách này mua ở cửa hàng sau ngày liên kết đều mang lại hoa hồng cho nhà bán hàng, không cần voucher hay link giới thiệu.

![Các khách hàng được liên kết](/api/v1/media/fdd35ba442cd64a5d7256745fdb66523a1c693a4dd6a09bf357938858b0805a0.png)

1. **Thêm mới**: liên kết thêm một khách hàng.
2. Lọc theo **Trạng thái** liên kết và tìm theo từ khoá.
3. **Phần trăm hoa hồng** riêng của từng khách và **Tiền hoa hồng tháng này** nhà bán hàng nhận được từ khách đó.
4. **Trạng thái** liên kết và **Ngày liên kết**.
5. **Các hành động**: sửa tỷ lệ hoặc ngày liên kết, và xoá liên kết.

Hộp thêm khách hàng được liên kết:

![Thêm khách hàng được liên kết](/api/v1/media/392f4566de7040fcccaffc41a5e502b56126544491b14f02e40c2823e6059c6c.png)

1. **Khách hàng**: gõ tên đăng nhập để chọn tài khoản người dùng.
2. **Phần trăm hoa hồng** nhà bán hàng nhận trên mỗi đơn của khách này.
3. **Ngày liên kết**: chỉ các đơn hàng sau ngày này mới được tính. Nếu chọn một ngày trong quá khứ, hệ thống tính bù hoa hồng cho các đơn đã thanh toán của khách từ ngày đó (cần bật trình tính hoa hồng từ người dùng).

# Cách hoa hồng được tính

Hoa hồng của nhà bán hàng đến từ ba nguồn. Mỗi nguồn được tính bởi một trình chạy nền riêng trong phần cài đặt, và chỉ hoạt động khi trình đó đã được bật:

- **Khách hàng được liên kết**: đơn hàng của khách được liên kết với nhà bán hàng. Hoa hồng = giá trị sản phẩm của cửa hàng trong đơn × **Phần trăm hoa hồng** của liên kết khách đó.
- **Voucher**: đơn hàng dùng voucher có nhà bán hàng là **Người nhận hoa hồng**. Hoa hồng là **Số tiền hoa hồng** của voucher; nếu không có thì là giá trị sản phẩm × **Phần trăm hoa hồng** của voucher; nếu voucher cũng không đặt phần trăm thì dùng phần trăm hoa hồng của nhà bán hàng (xem bài [quản lý các voucher](/market/items/ecommerce/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-cac-voucher)).
- **Tiếp thị liên kết**: đơn hàng đặt qua link của mã tiếp thị có nhà bán hàng là người được liên kết. Cách tính giống voucher, dùng số tiền hoặc phần trăm hoa hồng của mã tiếp thị (xem bài [quản lý tiếp thị liên kết](/market/items/ecommerce/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-tiep-thi-lien-ket)).

Một số quy tắc chung:

- Giá trị sản phẩm là tổng giá × số lượng của các sản phẩm thuộc cửa hàng đó trong đơn, chưa trừ giảm giá, phí vận chuyển và thuế.
- Hoa hồng được cộng khi đơn hàng chuyển sang **Đã thanh toán** và bị trừ lại nếu sau đó đơn bị **Từ chối**.
- Với voucher và mã tiếp thị, người nhận phải là nhà bán hàng của cửa hàng có sản phẩm trong đơn và không phải chính người mua.
- Hoa hồng tính theo loại tiền của đơn hàng, không quy đổi.

# Theo dõi và chi trả hoa hồng

Hoa hồng được cộng vào tổng của tháng phát sinh và vào **Tổng số dư** của nhà bán hàng. Trang chi tiết nhà bán hàng có bảng tổng hợp theo năm, theo tháng và lịch sử từng khoản.

![Tổng tiền hoa hồng theo năm và tháng](/api/v1/media/d6a7c84781ed2c027bfe47e926c28ad09f30cdfbfa990519504b6a6685b47752.png)

1. **Tổng tiền hoa hồng hàng năm**: mỗi dòng là một năm.
2. **Xem**: mở bảng hoa hồng các tháng của năm đó.
3. **Trạng thái** chi trả của từng tháng: **Chưa thanh toán**, **Đã thanh toán**, **Lỗi thanh toán** hoặc **Bị từ chối**.
4. **Cập nhật trạng thái**: đánh dấu kết quả chi trả của tháng.

Sau khi chuyển tiền cho nhà bán hàng, bấm **Cập nhật trạng thái** ở tháng đó:

![Cập nhật trạng thái hoa hồng hàng tháng](/api/v1/media/7d0a9e7bdb33191eec3c003d573f9985f1bd7492dc1c215cf28bb195fb7e5560.png)

1. **Tháng** đang cập nhật.
2. **Trạng thái** mới. Chuyển sang **Đã thanh toán** sẽ trừ tổng hoa hồng của tháng khỏi **Tổng số dư**; chuyển từ **Đã thanh toán** sang trạng thái khác sẽ cộng lại. Các trạng thái còn lại chỉ dùng để ghi nhận, không đổi số dư.

Bảng **Lịch sử hoa hồng** liệt kê từng khoản hoa hồng được cộng hoặc trừ:

![Lịch sử hoa hồng](/api/v1/media/6bea6910668a85aad6dcc8294fb6813a39c74cea42bda46b3f2cc4969a1971f4.png)

1. **Số tiền hoa hồng** và **Phần trăm hoa hồng** đã áp dụng.
2. **Từ**: nguồn của khoản hoa hồng (liên kết khách hàng, voucher hoặc mã tiếp thị).
3. **Mã đơn hàng** (bấm để mở đơn) và **Trạng thái đơn hàng**. Một đơn đã thanh toán rồi bị từ chối sẽ có hai dòng: dòng **Đã thanh toán** cộng hoa hồng và dòng **Bị từ chối** trừ lại.
4. **Nhận lúc**: thời điểm khoản hoa hồng được ghi nhận.

Nhà bán hàng là người dùng của cửa hàng mặc định cũng tự xem được hoa hồng theo năm, theo tháng và chi tiết từng đơn ở trang hoa hồng trong tài khoản trên website (đường dẫn `/commission`).

# Cài đặt tính hoa hồng

Các trình tính hoa hồng nằm ở menu **E-Commerce > Cài đặt**, mục các trình chạy nền. Bấm **Bắt đầu** để bật, **Dừng** để tạm dừng.

![Các trình tính hoa hồng](/api/v1/media/3c34eccf12fae5761edfbdefa69006105091e333dfdf4cdf58ff48bd8c0a152c.png)

1. Ba trình tính hoa hồng, tương ứng ba nguồn: từ người dùng (khách hàng được liên kết), từ phiếu giảm giá (voucher) và từ tiếp thị liên kết. Nguồn nào chưa bật thì đơn hàng từ nguồn đó chưa được tính hoa hồng.
2. **Trình thêm thông báo hoa hồng cho nhà bán hàng**: tạo thông báo mỗi khi nhà bán hàng nhận hoặc bị trừ một khoản hoa hồng, kèm tổng hoa hồng của tháng và năm.
3. **Trình thêm nhà bán hàng cho cửa hàng mặc định**: thêm mọi người dùng làm nhà bán hàng của cửa hàng mặc định với **Hoa hồng mặc định cho nhà bán hàng** của cửa hàng, và nâng tỷ lệ của nhà bán hàng đã có nếu đang thấp hơn. Phù hợp với mô hình ai cũng có thể giới thiệu và nhận hoa hồng.

Cách gửi thông báo cho nhà bán hàng được chọn ở mục cài đặt chung:

![Cài đặt thông báo hoa hồng](/api/v1/media/ed26516da1408f6886350cae1f368a3ecc88cd4d8cd1b2817d5a3edc5fb57495.png)

1. **Cho phép gửi thông báo tiền hoa hồng cho nhà bán hàng**: gửi thông báo trong ứng dụng.
2. **Cho phép gửi email thông báo tiền hoa hồng cho nhà bán hàng**: gửi email theo mẫu nhận hoặc huỷ hoa hồng.

Cả hai chỉ có tác dụng khi **Trình thêm thông báo hoa hồng cho nhà bán hàng** đang chạy, và chỉ gửi cho nhà bán hàng là người dùng.

# Lưu ý khi quản lý nhà bán hàng

- Bật đúng trình tính hoa hồng cho nguồn bạn dùng trước khi phát voucher, mã tiếp thị hay liên kết khách hàng.
- Đặt **Ngày liên kết** đúng ngày bắt đầu phụ trách khách hàng để không tính hoa hồng cho các đơn trước đó.
- Chỉ chuyển tháng sang **Đã thanh toán** sau khi đã chuyển tiền thật, vì thao tác này trừ số dư của nhà bán hàng.
- Muốn nhà bán hàng chỉ thấy đúng phần việc của mình trong admin, hãy cấp quyền cho vai trò **Seller** thay vì cấp cho từng tài khoản.
