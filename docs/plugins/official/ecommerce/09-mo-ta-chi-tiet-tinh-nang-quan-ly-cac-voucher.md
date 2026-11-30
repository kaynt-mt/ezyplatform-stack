<!--
Mirrored from official marketplace documentation.
Source: https://ezyplatform.com/market/items/ecommerce/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-cac-voucher
API: https://ezyplatform.com/api/v1/projects/ecommerce/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-cac-voucher/markdown?lang=vi
Plugin: ecommerce | Fetched: 2026-11-30 | Lang: vi
Do not edit by hand — rerun target/mirror_official_docs.py to refresh.
-->

# Mô tả chi tiết tính năng quản lý các voucher

Voucher là mã giảm giá mà khách hàng nhập ở giỏ hàng để được giảm tiền hoặc miễn phí giao hàng. Trong E-Commerce, quản trị viên tạo và quản lý voucher ở menu **E-Commerce > Các voucher** của trang quản trị: đặt mức giảm, số lượt dùng, thời gian hiệu lực, chọn voucher áp dụng cho người dùng, sản phẩm hay danh mục nào, và theo dõi lịch sử sử dụng. Voucher còn có thể gắn với một người nhận hoa hồng, dùng làm mã giới thiệu cho người bán hoặc cộng tác viên.

Bài viết đi theo đúng hành trình của một voucher: khách hàng dùng mã ở giỏ hàng như thế nào, quản trị viên tạo voucher ra sao, gắn mục tiêu áp dụng, rồi theo dõi lượt dùng và hoa hồng.

# Khách hàng sử dụng voucher ở giỏ hàng

Ở trang giỏ hàng, khách hàng nhập mã voucher vào ô **Mã giảm giá** rồi bấm **Sử dụng** (hoặc nhấn Enter). Hệ thống kiểm tra mã, tính số tiền được giảm và cập nhật tổng tiền ngay.

![Áp dụng voucher ở giỏ hàng](/api/v1/media/2249ed1673f806d7ea95bf7dde7afd2c509a7239da254d11b1e42c8aca4b0cd2.png)

1. Ô nhập mã. Khi mã hợp lệ, ô bị khoá lại và nút **Sử dụng** đổi thành **Hủy** để khách bỏ mã và nhập mã khác.
2. **Các ghi chú** của voucher (nhập trong trang quản trị) hiện ngay dưới ô mã, dùng để giải thích ưu đãi cho khách.
3. Số tiền **Giảm giá** và **Tổng tiền** sau khi giảm. Trong ví dụ, giỏ hàng có 2 bánh kem giá 80.000đ, voucher giảm 20% nên khách được giảm 32.000đ.

Khi mã không dùng được, ô nhập chuyển sang trạng thái lỗi kèm thông báo: mã không tồn tại hoặc chưa được kích hoạt, chưa đến thời gian hiệu lực, đã hết hạn, đã hết lượt sử dụng, hoặc không có sản phẩm nào trong giỏ hàng thuộc phạm vi áp dụng của voucher.

Nếu khách đến cửa hàng qua một liên kết của tính năng **Tiếp thị liên kết** có gắn voucher, mã sẽ được tự động điền và áp dụng ở giỏ hàng.

Toàn bộ những gì khách thấy ở trên đều do các thiết lập của voucher trong trang quản trị quyết định, được mô tả ở các phần tiếp theo.

# Danh sách voucher

Menu **Các voucher** hiển thị toàn bộ voucher của hệ thống, voucher mới tạo nằm ở trên cùng.

![Danh sách voucher](/api/v1/media/de8767ba118c82675a254f35f74c5a8ce0ff195de2e45a2eb43013d8641d1ff5.png)

1. **Thêm mới**: mở form tạo voucher.
2. Bộ lọc theo **Trạng thái** (**Đã kích hoạt**, **Chưa kích hoạt**, **Đã hết hạn**, **Đã thu hồi**), theo **Kiểu** voucher và ô **Tìm kiếm** theo từ khoá.
3. Ô chọn voucher. Các voucher được chọn có thể gắn thẻ hàng loạt bằng thanh công cụ thẻ của trang quản trị.
4. **Trạng thái** và thời điểm tạo của voucher. Chỉ voucher **Đã kích hoạt** mới dùng được ở giỏ hàng.
5. **Các hành động**: xem chi tiết, kích hoạt hoặc ngừng kích hoạt (biểu tượng thay đổi theo trạng thái hiện tại), sửa và xoá voucher.

Các cột **Cửa hàng**, **Mã**, **Tên hiển thị**, **Số tiền chiết khấu**, **Phần trăm chiết khấu**, **Số lượng** và **Kiểu** cho biết nhanh nội dung ưu đãi. Voucher không chọn cửa hàng (cột **Cửa hàng** để trống) áp dụng cho sản phẩm của mọi cửa hàng.

# Tạo voucher mới

Bấm **Thêm mới** ở danh sách để mở trang **Thêm Voucher**. Các trường được nhóm lại như sau.

![Form thêm voucher](/api/v1/media/8998a6b0f42d0da1cb6b2c920ba435ad9c15f81236c5f68c96844b3263b0ebbc.png)

1. **Cửa hàng**, **Mã** và **Tên hiển thị**. **Mã** là chuỗi khách hàng nhập ở giỏ hàng và không được trùng với voucher khác. **Tên hiển thị** giúp quản trị viên nhận ra voucher trong danh sách. Khi chọn **Cửa hàng**, voucher chỉ tính trên sản phẩm của cửa hàng đó; để trống thì áp dụng cho mọi cửa hàng.
2. Mức giảm:
    - **Số tiền chiết khấu**: số tiền giảm cố định.
    - **Phần trăm chiết khấu**: tỉ lệ giảm từ 0 đến 100 trên tổng tiền các sản phẩm được áp dụng.
    - **Số tiền giảm giá tối đa**: mức trần của số tiền giảm, để trống nếu không giới hạn.
    - **Số tiền tối thiểu để được giảm giá**: giá trị đơn hàng tối thiểu của chương trình.
    - **Đối với loại tiền**: loại tiền dùng cho các số tiền ở trên.

    Khi nhập cả số tiền và phần trăm, khách được hưởng mức có lợi hơn, sau đó số tiền giảm bị giới hạn bởi **Số tiền giảm giá tối đa**.
3. **Số lượng** là tổng số lượt voucher có thể được dùng; **Số lượng với mỗi người dùng** là số lượt một khách hàng được dùng.
4. **Kiểu**: **Giảm giá** (giảm tiền hàng) hoặc **Miễn phí giao hàng** (đơn hàng được miễn phí vận chuyển).
5. Hoa hồng: **Người nhận hoa hồng** (một người dùng) hoặc **Quản trị viên nhận hoa hồng**, kèm **Phần trăm hoa hồng** hoặc **Số tiền hoa hồng**. Cách tính hoa hồng được mô tả ở phần **Hoa hồng của voucher** bên dưới.
6. **Hợp lệ từ** và **Hết hạn lúc**: khoảng thời gian voucher dùng được. **Hết hạn lúc** phải sau **Hợp lệ từ**; để trống thì voucher không hết hạn.
7. **Các tham số theo dõi** (mỗi dòng một cặp `tên=giá trị`, ví dụ `utm_source=yms`) dùng để gắn nguồn chiến dịch cho voucher, và **Các ghi chú** hiển thị cho khách ở giỏ hàng.
8. **Trạng thái** ban đầu của voucher: chọn **Đã kích hoạt** để dùng ngay, hoặc **Chưa kích hoạt** để chuẩn bị trước rồi kích hoạt sau từ danh sách.

Bấm **Gửi đi** để lưu, hệ thống chuyển sang trang chi tiết của voucher vừa tạo. Lúc này voucher giảm giá chưa áp dụng cho ai cả: cần thêm ít nhất một mục tiêu ở trang chi tiết như mô tả bên dưới.

# Trang chi tiết voucher

Bấm vào tên hoặc biểu tượng xem của một voucher để mở trang **Chi tiết Voucher**. Trang gồm ba phần: thông tin voucher, các mục tiêu áp dụng và lịch sử sử dụng.

## Thông tin voucher

Phần đầu hiển thị toàn bộ thiết lập của voucher. Ví dụ dưới đây là một mã giới thiệu có người nhận hoa hồng và tham số theo dõi.

![Thông tin chi tiết voucher](/api/v1/media/780dedfee94a56f3f325cd5fd53e3d4fc34cb35ad486828b0e963c14eee7870c.png)

1. **Sửa**: mở form sửa voucher, có các trường giống form thêm mới.
2. Mức giảm và số lượt sử dụng.
3. Người nhận hoa hồng và mức hoa hồng.
4. Các tham số theo dõi và ghi chú. Hệ thống tự thêm tham số `utm_hash` được tính từ các tham số còn lại.
5. Khoảng thời gian hiệu lực.
6. **Xoá** voucher (có hộp thoại xác nhận) và **Tạo bản sao**. Bản sao có mã dạng `COPY-<mã cũ>-<chuỗi ngẫu nhiên>`, tên `Copy of <tên cũ>`, giữ nguyên mức giảm, số lượng, thời gian hiệu lực, người nhận hoa hồng, tham số theo dõi và mục tiêu của voucher gốc, rồi mở ngay form sửa để bạn đổi mã và tên.

## Mục tiêu áp dụng

Mục tiêu quyết định voucher giảm giá dùng được cho ai và cho sản phẩm nào. Voucher có mức giảm (số tiền hoặc phần trăm) mà chưa có mục tiêu nào thì không áp dụng được cho bất kỳ giỏ hàng nào.

![Mục tiêu và lịch sử sử dụng](/api/v1/media/382d34d6f4cf9bec6a8ca2fc7846b47cc9242753f9d6e4593bf9d91ec8bdad04.png)

1. **Thêm mới**: mở hộp thoại thêm mục tiêu.
2. Một mục tiêu gồm ba cột **Người dùng**, **Sản phẩm** và **Danh mục sản phẩm**; cột nào để trống được hiển thị là **Tất cả**. Ví dụ trên áp dụng cho mọi khách hàng, với các sản phẩm thuộc danh mục **Bánh**.
3. Nút xoá mục tiêu.
4. **Lịch sử sử dụng**, mô tả ở phần sau.

Hộp thoại **Thêm mục tiêu mới** có ba ô, đều có gợi ý khi gõ:

![Thêm mục tiêu cho voucher](/api/v1/media/b7db3eeb6cb70690e0d58268a0bf28d11c567c528a7364dea361c04f9d525d98.png)

1. **Người dùng**: tên đăng nhập của khách hàng được dùng voucher.
2. **Sản phẩm**: mã sản phẩm được giảm giá.
3. **Danh mục sản phẩm**: tên danh mục có sản phẩm được giảm giá.

Bỏ trống một ô nghĩa là không giới hạn theo tiêu chí đó, nên một mục tiêu để trống cả ba ô sẽ áp dụng voucher cho mọi khách hàng và mọi sản phẩm. Một voucher có thể có nhiều mục tiêu. Khi khách nhập mã, hệ thống chỉ tính giảm giá trên các sản phẩm trong giỏ hàng khớp với mục tiêu (và thuộc cửa hàng của voucher nếu có chọn cửa hàng); các sản phẩm khác vẫn giữ nguyên giá.

## Lịch sử sử dụng

Mỗi lần một đơn hàng dùng voucher, hệ thống ghi một dòng vào **Lịch sử sử dụng** gồm người dùng, mã đơn hàng (bấm để mở đơn), số lượng, số tiền đã giảm, trạng thái và thời điểm. Khi đơn hàng bị huỷ, trạng thái **Đã được sử dụng** chuyển thành **Bị huỷ** và lượt dùng đó không còn được tính. Bộ lọc **Trạng thái** và ô **Tìm kiếm** giúp tìm nhanh trong lịch sử.

# Hoa hồng của voucher

Khi voucher có **Người nhận hoa hồng** hoặc **Quản trị viên nhận hoa hồng**, mỗi đơn hàng dùng voucher và được thanh toán sẽ tạo hoa hồng cho người đó. Cách tính:

- Người nhận phải là nhà bán hàng của cửa hàng có sản phẩm trong đơn (thiết lập ở tính năng [Quản lý các nhà bán hàng](/market/items/ecommerce/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-cac-nha-ban-hang)).
- Nếu có **Số tiền hoa hồng**, mỗi cửa hàng trong đơn trả số tiền này; nếu không, hoa hồng bằng **Phần trăm hoa hồng** nhân với giá trị sản phẩm của cửa hàng đó trong đơn. Voucher không đặt phần trăm hoa hồng thì dùng tỉ lệ hoa hồng của nhà bán hàng.
- Nếu đơn hàng bị từ chối sau đó, khoản hoa hồng đã cộng được trừ lại.
- Không tính hoa hồng khi người nhận chính là người mua.

Cách này phù hợp để cấp cho mỗi cộng tác viên một mã giới thiệu riêng: khách được giảm giá khi dùng mã, còn người giới thiệu nhận hoa hồng trên đơn hàng.

# Lưu ý khi quản lý voucher

- Mã voucher là duy nhất. Hạn chế đổi mã sau khi đã gửi cho khách hàng, vì mã cũ sẽ không dùng được nữa.
- Luôn thêm mục tiêu cho voucher giảm giá ngay sau khi tạo, nếu không khách sẽ nhận thông báo voucher không áp dụng được.
- Dùng **Số tiền giảm giá tối đa** cho voucher giảm theo phần trăm để kiểm soát chi phí với các đơn giá trị lớn.
- Muốn tạm dừng một chương trình, hãy ngừng kích hoạt voucher thay vì xoá, để giữ lại lịch sử sử dụng.
- Dùng **Tạo bản sao** khi cần một voucher tương tự (ví dụ cùng mức giảm cho cộng tác viên khác), sau đó chỉ cần đổi mã, tên và người nhận hoa hồng.
