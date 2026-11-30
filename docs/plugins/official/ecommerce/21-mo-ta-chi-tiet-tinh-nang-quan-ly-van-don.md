<!--
Mirrored from official marketplace documentation.
Source: https://ezyplatform.com/market/items/ecommerce/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-van-don
API: https://ezyplatform.com/api/v1/projects/ecommerce/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-van-don/markdown?lang=vi
Plugin: ecommerce | Fetched: 2026-11-30 | Lang: vi
Do not edit by hand — rerun target/mirror_official_docs.py to refresh.
-->

# Mô tả chi tiết tính năng quản lý vận đơn

Vận đơn là phiếu giao hàng của một đơn hàng: sản phẩm nào, gửi từ kho nào, giao cho ai, qua dịch vụ vận chuyển nào, thu hộ bao nhiêu và đang ở trạng thái nào. Trang **Các vận đơn** là nơi quản trị viên gửi vận đơn sang đơn vị giao hàng và theo dõi quá trình giao cho đến khi khách nhận hàng.

Bài viết đi theo hành trình của một đơn hàng: vận đơn được tạo ra như thế nào, gửi vận đơn sang đơn vị giao hàng từ bảng đơn hàng cần giao, theo dõi và cập nhật trạng thái ở bảng **Theo dõi**, rồi xem và sửa chi tiết một vận đơn.

# Vận đơn được tạo ra như thế nào

Quản trị viên không tạo vận đơn bằng tay. Hệ thống tự tạo vận đơn cho các đơn hàng đủ điều kiện, theo các bước sau:

1. Đơn hàng có thông tin người nhận (tên, số điện thoại, địa chỉ, tùy chọn giao hàng) được nhập lúc đặt hàng.
2. Khi đơn hàng được duyệt (đã thanh toán, hoặc chưa thanh toán nhưng được duyệt để giao và thu tiền khi nhận hàng), người nhận chuyển sang trạng thái **Được chấp thuận**. Đơn đã thanh toán có loại **Trả trước**, đơn chưa thanh toán có loại **COD**.
3. Tác vụ chạy nền **Trình tạo vận đơn** (trong menu **E-Commerce > Cài đặt**) tự tạo vận đơn cho các đơn hàng đã được duyệt mà chưa có vận đơn:
   - Chỉ các sản phẩm có đánh dấu **Yêu cầu vận chuyển** (trong form sản phẩm) mới được đưa vào vận đơn. Đơn hàng không có sản phẩm nào như vậy thì không có vận đơn. Cài đặt **Mặc định các sản phẩm là yêu cầu vận chuyển** quyết định giá trị mặc định của ô này khi tạo sản phẩm.
   - Sản phẩm được chia theo kho đang chứa chúng: mỗi kho một vận đơn.
   - Vận đơn dùng dịch vụ vận chuyển **mặc định**, có trạng thái ban đầu **Đã tạo yêu cầu**. Với đơn **COD**, số tiền thu hộ là tiền hàng sau giảm giá.
   - Người trả phí vận chuyển lấy theo cài đặt **Người trả phí vận chuyển mặc định**. Đơn miễn phí vận chuyển luôn do người gửi trả.

Dịch vụ vận chuyển mặc định được chọn ở trang **Các dịch vụ vận chuyển**, xem [Hướng dẫn thiết lập dịch vụ vận chuyển](/market/items/ecommerce/docs/huong-dan-thiet-lap-dich-vu-van-chuyen).

# Mở trang Các vận đơn

Trong admin, chọn **E-Commerce > Các vận đơn**. Trang gồm hai bảng: bảng đầu liệt kê **đơn hàng cần giao**, bảng **Theo dõi** bên dưới liệt kê từng vận đơn.

![Menu Các vận đơn](/api/v1/media/de230ea7a8c3186363ad58c5622921bb16ee4c103eb1196df4c6e388433598ba.png)

1. Menu **Các vận đơn** trong nhóm **E-Commerce**.

# Giao đơn hàng

Bảng đầu tiên có mỗi dòng là một đơn hàng (người nhận của đơn hàng). Đây là nơi gửi toàn bộ vận đơn của một đơn hàng sang đơn vị giao hàng chỉ với một thao tác.

![Bảng đơn hàng cần giao](/api/v1/media/c4f2de103cc1335ec9ad830f365e05f11b588f5eec9b058ccf2cf1fcdbf4dd25.png)

1. **Hành động hàng loạt**: chọn nhiều đơn bằng ô đánh dấu đầu dòng, chọn **Giao các đơn hàng đã chọn** rồi bấm **Thực thi**. Hệ thống lần lượt giao từng đơn, đơn nào lỗi thì báo lỗi và tiếp tục với đơn sau.
2. Bộ lọc: **Tìm kiếm** theo từ khoá, **Loại** (COD, Trả trước), **Trạng thái** của người nhận (mặc định **Được chấp thuận**, tức các đơn đang chờ giao), **Tùy chọn giao hàng**, **Trạng thái đơn hàng** và số dòng mỗi trang (**Giới hạn**).
3. **Người nhận**, **Số điện thoại** và **Địa chỉ** sửa được ngay trong bảng: bấm biểu tượng bút, sửa rồi nhấn Enter. Địa chỉ được sửa trong một hộp thoại riêng. Thông tin này dùng chung cho mọi vận đơn của đơn hàng.
4. **Số vận đơn**: số vận đơn đã được tạo cho đơn hàng. Nút giao hàng chỉ xuất hiện khi số này lớn hơn 0.
5. **Các hành động**:
   - Con mắt: mở trang chi tiết đơn hàng.
   - Xe tải (**giao hàng**): gửi các vận đơn chưa gửi của đơn hàng (trạng thái **Đã tạo yêu cầu** hoặc **Gửi yêu cầu thất bại**) sang dịch vụ vận chuyển mặc định. Vận đơn gửi thành công nhận mã theo dõi và chuyển sang **Đã gửi yêu cầu**; đơn hàng chuyển sang **Đang giao hàng**. Nếu có lỗi, vận đơn chuyển sang **Gửi yêu cầu thất bại**, đơn hàng chuyển sang **Yêu cầu giao hàng thất bại** và trang hiển thị lỗi từ đơn vị giao hàng. Nếu chưa có dịch vụ mặc định đang kích hoạt, trang báo **Chưa cài đặt dịch vụ vận chuyển**. Nút này xuất hiện với đơn ở trạng thái **Được chấp thuận**, **Yêu cầu giao hàng thất bại** hoặc **Bị từ chối**.
   - Dấu tích xanh (**đã giao hàng**): đánh dấu đơn hàng và các vận đơn chưa gửi của nó là **Đã giao hàng**, dùng khi cửa hàng tự giao hoặc giao ngoài hệ thống.
   - Dấu x đỏ (**từ chối**): đánh dấu đơn hàng và các vận đơn chưa gửi là **Bị từ chối**.

# Theo dõi vận đơn

Bảng **Theo dõi** liệt kê từng vận đơn, kể cả khi một đơn hàng có nhiều vận đơn (nhiều kho). Đây là nơi theo dõi trạng thái giao hàng và xử lý từng vận đơn riêng lẻ.

![Bảng theo dõi vận đơn](/api/v1/media/fbc276e639ca61b5ca323065a8ba731b8a585eedcdef78e80f383caefaee2f87.png)

1. **Hành động hàng loạt**:
   - **Cập nhật trạng thái cho các đơn giao hàng đã chọn**: đặt cùng một trạng thái cho nhiều vận đơn.
   - **Giao các đơn giao hàng đã chọn**: gửi lần lượt các vận đơn đã chọn sang đơn vị giao hàng.
   - **In hoá đơn**: in phiếu giao hàng, cần plugin EzyDelivery.
2. Bộ lọc: **Tìm kiếm** theo từ khoá, **Id** vận đơn, **Mã theo dõi**, **Loại**, **Trạng thái**, thời gian **Cập nhật lúc** (một mốc hoặc một khoảng) và số dòng mỗi trang.
3. **Mã theo dõi**: mã vận đơn do đơn vị giao hàng cấp sau khi gửi thành công. Bấm biểu tượng bút ở tiêu đề cột để sửa mã theo dõi của các dòng, ví dụ khi tạo vận đơn trực tiếp trên trang của đơn vị giao hàng.
4. **Dịch vụ vận chuyển** của vận đơn. Các cột tiếp theo là người nhận, số điện thoại, địa chỉ (sửa được như ở bảng trên), **Loại**, **COD** (số tiền thu hộ), **Tiền hàng hoá**, **Tùy chọn giao hàng** và **Ghi chú**.
5. **Trạng thái** của vận đơn. Bấm biểu tượng bút để mở hộp thoại cập nhật trạng thái (xem bên dưới).
6. **Các hành động**:
   - Con mắt: mở trang chi tiết vận đơn.
   - Xe tải: gửi vận đơn sang dịch vụ vận chuyển mặc định, xuất hiện khi vận đơn ở trạng thái **Đã tạo yêu cầu**, **Gửi yêu cầu thất bại** hoặc **Bị từ chối**.
   - Dấu tích xanh: đánh dấu vận đơn **Đã giao hàng**.
   - Máy in: in phiếu giao hàng, xuất hiện khi vận đơn đã có mã theo dõi (cần plugin EzyDelivery).
   - Dấu x đỏ: đánh dấu vận đơn **Bị từ chối**.

## Cập nhật trạng thái bằng tay

Sau khi vận đơn được gửi đi, đơn vị giao hàng gọi về **Đường dẫn gọi lại** của dịch vụ vận chuyển mỗi khi trạng thái thay đổi (đã lấy hàng, đang giao, đã giao, trả hàng...). Website kiểm tra chữ ký của yêu cầu, đối chiếu mã theo dõi rồi tự cập nhật trạng thái và thêm một dòng lịch sử. Khi cần cập nhật bằng tay, bấm biểu tượng bút ở cột **Trạng thái**:

![Hộp thoại cập nhật trạng thái vận đơn](/api/v1/media/94c451f57a579f255393e7ad275a80db75ab289b3a75acfaea04db9cf2e288ae.png)

1. **Trạng thái** mới của vận đơn, chọn trong danh sách các trạng thái (gồm cả các trạng thái riêng mà đơn vị giao hàng gửi về).
2. **Cập nhật lịch sử**: khi được đánh dấu (mặc định), lần cập nhật này cũng được ghi vào lịch sử của vận đơn.

Các trạng thái thường gặp theo thứ tự của một lần giao hàng: **Đã tạo yêu cầu**, **Đã gửi yêu cầu** (hoặc **Gửi yêu cầu thất bại**), **Đã nhận yêu cầu**, **Đang lấy hàng**, **Đã lấy hàng**, **Đang giao hàng**, **Sẵn sàng giao hàng**, **Đã giao hàng**. Khi giao không thành công, vận đơn có thể chuyển sang **Đang trả hàng**, **Bị trả lại** hoặc **Bị huỷ**.

# Chi tiết vận đơn

Bấm con mắt hoặc Id của vận đơn để mở trang **Chi tiết vận đơn**. Trang hiển thị toàn bộ thông tin của vận đơn, danh sách sản phẩm và lịch sử giao hàng.

![Trang chi tiết vận đơn](/api/v1/media/090aca5a559453b9b16751c5ae45086ed4839968813ce0cdfd301d39c2d67d6d.png)

1. **Sửa**: mở form sửa vận đơn (xem phần Sửa vận đơn).
2. Các nút thao tác: **In mã theo dõi** (khi đã có mã theo dõi, cần plugin EzyDelivery), **Cập nhật trạng thái**, **Giao hàng** (khi vận đơn chưa được gửi thành công), **Đã giao hàng** và **Từ chối**. Các nút này hoạt động giống các biểu tượng ở bảng **Theo dõi**.

Phần thông tin gồm mã vận đơn, mã đơn hàng, dịch vụ vận chuyển, mã theo dõi, kho gửi, người gửi, người nhận (email, số điện thoại, địa chỉ), số tiền thu hộ, tiền hàng hoá, ghi chú, các mốc thời gian, tùy chọn giao hàng, loại và trạng thái. Bên dưới là bảng **Các sản phẩm** của vận đơn (biểu tượng, mã, tên, màu sắc, kích thước, chất liệu, số lượng, giá, cửa hàng).

## Lịch sử vận đơn

Bảng **Lịch sử** ghi lại mọi lần trạng thái của vận đơn thay đổi, mới nhất ở trên cùng.

![Lịch sử vận đơn](/api/v1/media/6c49e19a91ca0792f677ebfb20015ae99774a72f177341dd7201b094a0bbb953.png)

1. **Người tạo** (quản trị viên thực hiện thay đổi, để trống khi do đơn vị giao hàng gửi về), **Người giao hàng** và **Số điện thoại** của người giao hàng.
2. **Địa điểm** của kiện hàng tại thời điểm cập nhật, ví dụ bưu cục hay kho trung chuyển.
3. **Trạng thái** của vận đơn tại thời điểm đó và **Trạng thái cập nhật lúc** do đơn vị giao hàng gửi về.

Các cột còn lại gồm mã theo dõi, dịch vụ vận chuyển, kho chứa, ngày giao hàng dự kiến, trạng thái giao hàng và ghi chú do đơn vị giao hàng gửi về, thời điểm tạo và nút **Xem** siêu dữ liệu đi kèm.

# Sửa vận đơn

Bấm **Sửa** ở trang chi tiết để mở form **Sửa vận đơn**. Mỗi lần lưu, hệ thống cũng thêm một dòng vào lịch sử vận đơn.

![Form sửa vận đơn](/api/v1/media/7ffa2f78fe6ad0ac6a352e2844e74d58af2e85d2e8741516583c43143446a877.png)

1. **Mã theo dõi**, **Từ kho** (kho gửi hàng) và **Dịch vụ vận chuyển** (chỉ liệt kê các dịch vụ đang kích hoạt). Đổi dịch vụ ở đây khi muốn gửi vận đơn này qua một đơn vị khác dịch vụ mặc định.
2. Thông tin người gửi: **Mã người gửi**, **Tên người gửi**, **Số điện thoại**, **Email** và **Địa chỉ**.
3. **Thanh toán khi nhận hàng** (số tiền thu hộ), **Tiền hàng hoá** và **Người trả phí vận chuyển**.
4. **Ghi chú**, **Trạng thái** (bắt buộc) và **Đã giao hàng lúc**.

Thông tin người nhận không sửa ở form này mà sửa ngay trong hai bảng của trang **Các vận đơn**.

# Lưu ý

- Kiểm tra dịch vụ vận chuyển mặc định đã được cấu hình và kích hoạt trước khi giao đơn, nếu không nút giao hàng sẽ báo **Chưa cài đặt dịch vụ vận chuyển**.
- Kiểm tra lại địa chỉ và số điện thoại người nhận trước khi giao: sau khi vận đơn đã gửi sang đơn vị giao hàng, sửa thông tin trên website không làm thay đổi vận đơn ở phía đơn vị giao hàng.
- Khi giao hàng báo lỗi, đọc thông báo lỗi của đơn vị giao hàng, sửa thông tin (địa chỉ, cấu hình dịch vụ) rồi bấm giao lại: chỉ các vận đơn chưa gửi thành công mới được gửi lại.
- Nếu trạng thái vận đơn không tự cập nhật, kiểm tra **Đường dẫn gọi lại** của dịch vụ vận chuyển đã được khai báo ở trang quản trị của đơn vị giao hàng.
