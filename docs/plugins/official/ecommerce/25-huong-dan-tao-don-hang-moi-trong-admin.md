<!--
Mirrored from official marketplace documentation.
Source: https://ezyplatform.com/market/items/ecommerce/docs/huong-dan-tao-don-hang-moi-trong-admin
API: https://ezyplatform.com/api/v1/projects/ecommerce/docs/huong-dan-tao-don-hang-moi-trong-admin/markdown?lang=vi
Plugin: ecommerce | Fetched: 2026-11-30 | Lang: vi
Do not edit by hand — rerun target/mirror_official_docs.py to refresh.
-->

# Hướng dẫn tạo đơn hàng mới trong Admin

Ngoài các đơn hàng khách tự đặt trên website, E-Commerce cho phép quản trị viên tạo đơn hàng ngay trong trang quản trị. Tính năng này phù hợp khi cửa hàng nhận đơn qua điện thoại, Facebook, Zalo, bán trực tiếp tại quầy hoặc cần lập đơn thay cho khách rồi gửi yêu cầu thanh toán.

Bài viết đi theo vòng đời của một đơn hàng do quản trị viên tạo: nhập thông tin khách hàng và giao hàng, thêm sản phẩm vào đơn nháp, hoàn thành đơn nháp, rồi yêu cầu khách thanh toán và chấp thuận đơn. Ví dụ dưới đây tạo đơn cho khách Trần Thu Hà đặt bánh qua điện thoại.

# Mở trang tạo đơn hàng

Vào menu **E-Commerce > Các đơn hàng**.

![Menu Các đơn hàng](/api/v1/media/75630f3a4c51665dab743f0bcc65cf00d44951b1df19522278f172c9f7f8fc40.png)

1. **Các đơn hàng**: danh sách toàn bộ đơn hàng của hệ thống.

Trên trang danh sách, bấm **Thêm mới** để mở trang **Tạo đơn hàng**.

![Nút Thêm mới trên trang Các đơn hàng](/api/v1/media/cef8f5a9fb48b06f478df2a1d00ab56a34b02c6354fa48157b5467eb00701de2.png)

1. **Thêm mới**: mở trang tạo đơn hàng.

# Nhập thông tin đơn hàng

Trang **Tạo đơn hàng** gồm hai phần: thông tin khách hàng và thanh toán ở trên, thông tin giao hàng ở dưới. Sản phẩm chưa được chọn ở bước này mà được thêm sau khi đơn nháp đã được tạo.

## Khách hàng và thanh toán

![Thông tin khách hàng và thanh toán](/api/v1/media/938f24d6a4a30a882aebd1176298a6acb7459ef0b0bcbddf6ad9aaacdfb742db.png)

1. Thông tin khách hàng: **Tên đăng nhập**, **Tên đầy đủ** (bắt buộc), **Email** và **Số điện thoại**. Khi gõ tên đăng nhập, hệ thống gợi ý các tài khoản có sẵn; khi chọn một gợi ý hoặc rời khỏi ô tên đăng nhập, email hay số điện thoại, hệ thống tìm tài khoản khớp và tự điền các ô còn trống, kể cả thông tin người nhận ở phần giao hàng. Nếu không có tài khoản nào khớp với tên đăng nhập, email hoặc số điện thoại, một tài khoản người dùng mới sẽ được tạo cho khách khi lưu đơn.
2. **Loại tiền** của đơn hàng (mặc định là loại tiền mặc định của cửa hàng) và **Dịch vụ thanh toán** khách sẽ dùng, chọn trong các dịch vụ thanh toán đang được kích hoạt (xem bài [thiết lập dịch vụ thanh toán](/market/items/ecommerce/docs/huong-dan-thiet-lap-dich-vu-thanh-toan-cho-website)).
3. Chiết khấu cho cả đơn: **Phần trăm chiết khấu** hoặc **Số tiền chiết khấu**. Ví dụ này giảm 5%.
4. **Các ghi chú**: ghi chú nội bộ của đơn hàng.

## Thông tin giao hàng

Khi đơn hàng cần giao tới khách, đánh dấu **Yêu cầu vận chuyển** để hiện các trường giao hàng. Bỏ đánh dấu với đơn khách nhận tại cửa hàng hoặc sản phẩm không cần vận chuyển.

![Thông tin giao hàng](/api/v1/media/080904ba8150627b0ce2e48b791b74465670401e6b853f37b3b0d6b4c677ce00.png)

1. **Yêu cầu vận chuyển**: bật phần thông tin giao hàng.
2. **Trạng thái thanh toán**: **Đã thanh toán** khi khách đã trả tiền trước, hoặc **COD** khi khách trả tiền lúc nhận hàng.
3. Thông tin người nhận: **Tên đầy đủ người nhận**, **Email người nhận**, **Số điện thoại người nhận** và **Địa chỉ người nhận**.
4. **Người trả phí vận chuyển** (**Người gửi** hoặc **Người nhận**) và **Phí vận chuyển**.
5. **Ghi chú** cho việc giao hàng, ví dụ thời gian hoặc cách liên hệ người nhận.
6. **Gửi đi**: lưu đơn hàng.

Sau khi bấm **Gửi đi**, đơn hàng được tạo ở trạng thái **Nháp** và trang chuyển sang **Chi tiết đơn hàng**.

# Đơn nháp và thêm sản phẩm

Ở trạng thái nháp, đơn hàng chưa có sản phẩm và chưa được gửi cho khách. Đây là lúc quản trị viên thêm sản phẩm và kiểm tra lại thông tin trước khi hoàn thành đơn.

## Trang chi tiết đơn nháp

![Chi tiết đơn hàng ở trạng thái nháp](/api/v1/media/0ee49037d7c276ef19d111231d50922d4a9c642500a1b85b0eba53c038bb29e6.png)

1. **Người tạo**: quản trị viên đã tạo đơn, kèm khách hàng mà đơn được tạo cho.
2. **Tổng tiền** của đơn, bằng 0 khi chưa có sản phẩm. Biểu tượng QR bên cạnh mở mã QR thanh toán của đơn.
3. **Trạng thái**: **Nháp**.
4. **Siêu dữ liệu**: các giá trị nháp nhập ở form tạo đơn (phí vận chuyển, chiết khấu, người trả phí vận chuyển).
5. **Hoàn thành đơn nháp**: kết thúc việc soạn đơn (xem phần tiếp theo).
6. **Thêm sản phẩm**: chỉ hiện khi đơn đang ở trạng thái nháp.

Nút **Sửa** cạnh tiêu đề mở lại form của đơn hàng để thay đổi thông tin khách hàng, thanh toán hoặc giao hàng.

## Thêm sản phẩm vào đơn

Bấm **Thêm sản phẩm** để mở hộp thoại chọn sản phẩm.

![Hộp thoại Thêm sản phẩm](/api/v1/media/24525c7859b389543ef7ce83a9c57bf44aeac83341f8b04871049bcbdfd58d50.png)

1. **Sản phẩm** (bắt buộc): gõ tên hoặc mã sản phẩm rồi chọn trong danh sách gợi ý.
2. **Màu sắc**, **Kích thước**, **Chất liệu**: được nạp theo sản phẩm đã chọn; ô nào sản phẩm không có biến thể sẽ bị khoá. Ví dụ này chọn bánh kem cỡ **Vừa**.
3. **Số lượng** (bắt buộc).
4. **Thêm**: đưa sản phẩm vào đơn.

Lặp lại để thêm các sản phẩm khác. Mỗi lần thêm, sửa hoặc xoá sản phẩm, tổng của đơn được tính lại.

![Đơn nháp sau khi thêm sản phẩm](/api/v1/media/36c65c61ad7a5990cd28aa7cae7f9108814134a8dcb5b6ea4af2e302ea96ae59.png)

1. Các tổng của đơn được cập nhật: **Tổng sản phẩm**, **Tổng số lượng sản phẩm**, **Số tiền chiết khấu** (5% của 320,000 VND là 16,000 VND) và **Tổng tiền**.
2. Bảng **Các sản phẩm** với màu sắc, kích thước, chất liệu, số lượng, giá và cửa hàng của từng sản phẩm. Các nút ở cột **Các hành động** dùng để xem, sửa số lượng/biến thể hoặc xoá sản phẩm khỏi đơn.

# Hoàn thành đơn nháp

Khi đơn đã đủ sản phẩm và thông tin, bấm **Hoàn thành đơn nháp** rồi xác nhận. Đơn chuyển sang trạng thái **Chờ thanh toán** và quản trị viên hoàn thành đơn được ghi là người phê duyệt. Từ lúc này không thể thêm hay bớt sản phẩm nữa.

![Đơn hàng ở trạng thái Chờ thanh toán](/api/v1/media/4dcc4343e42b63c2aa0f581fc456b300ee926ae25e555ce8032f591b3b4a651a.png)

1. **Người phê duyệt**: quản trị viên đã hoàn thành đơn nháp.
2. **Trạng thái**: **Chờ thanh toán**.
3. **Yêu cầu thanh toán**: gửi yêu cầu thanh toán cho khách (xem phần tiếp theo).
4. **Chấp thuận (Chưa thanh toán)** và **Chấp thuận (Đã thanh toán)**: chấp thuận đơn và đặt trạng thái **Chưa thanh toán** hoặc **Đã thanh toán**.
5. **Từ chối**: huỷ đơn hàng.
6. **Tải xuống hoá đơn**: tải hoá đơn của đơn hàng.

# Yêu cầu và xác nhận thanh toán

Với đơn khách chưa trả tiền, quản trị viên gửi yêu cầu thanh toán để khách tự thanh toán, rồi chấp thuận đơn khi đã nhận được tiền.

## Gửi yêu cầu thanh toán

Bấm **Yêu cầu thanh toán**, hệ thống báo **Gửi thành công** và gửi cho khách:

- Một email nhắc khách rằng đơn hàng đang chờ thanh toán, kèm mã QR thanh toán và nút **Continue to Payment** dẫn về trang giỏ hàng của website để tiếp tục thanh toán.
- Một thông báo trong ứng dụng, nếu cài đặt **Cho phép gửi thông báo yêu cầu thanh toán** đang bật.

Các thành phần này được điều khiển trong **E-Commerce > Cài đặt**, phần **Cài đặt thanh toán**: **Cho phép gửi email yêu cầu thanh toán** và **Cho phép tạo QR Code khi thông báo yêu cầu thanh toán** (mặc định bật), **Cho phép gửi thông báo yêu cầu thanh toán** (mặc định tắt). Có thể bấm nút này nhiều lần để nhắc lại khách.

Để khách quét mã ngay tại quầy hoặc gửi qua tin nhắn, bấm biểu tượng QR cạnh **Tổng tiền** để mở mã QR thanh toán của đơn.

![Hộp thoại QR thanh toán](/api/v1/media/cdf5d85e877150f072efff646c30e690262ffe513503a4aac2aba0076206bb03.png)

Mã QR chứa số tiền của đơn và thông tin tài khoản nhận tiền (đã làm mờ trong ảnh). Bấm **Tải xuống** để lưu ảnh mã QR.

## Chấp thuận hoặc từ chối đơn

Sau khi kiểm tra thanh toán, chọn một trong các nút ở trang chi tiết đơn hàng:

- **Chấp thuận (Đã thanh toán)**: khi đã nhận đủ tiền. Đơn chuyển sang **Đã thanh toán**.
- **Chấp thuận (Chưa thanh toán)**: khi chấp nhận đơn nhưng khách sẽ trả tiền sau, ví dụ đơn COD. Đơn chuyển sang **Chưa thanh toán** và vẫn có thể chấp thuận đã thanh toán sau.
- **Từ chối**: khi đơn không hợp lệ hoặc khách huỷ. Đơn chuyển sang **Bị từ chối**.

Với đơn có yêu cầu vận chuyển, bước tiếp theo là tạo vận đơn, xem bài [quản lý vận đơn](/market/items/ecommerce/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-van-don).

# Lưu ý

- Đơn do quản trị viên tạo luôn bắt đầu ở trạng thái **Nháp**; chỉ trong trạng thái này mới thêm, sửa, xoá được sản phẩm.
- Kiểm tra kỹ sản phẩm và tổng tiền trước khi bấm **Hoàn thành đơn nháp**, vì sau đó không thay đổi được sản phẩm của đơn.
- Nhập email hoặc số điện thoại của khách hàng để gắn đơn vào đúng tài khoản có sẵn, tránh tạo thêm tài khoản trùng.
- Chỉ gửi yêu cầu thanh toán khi tổng tiền đã chính xác, vì email và mã QR dùng số tiền tại thời điểm gửi.
