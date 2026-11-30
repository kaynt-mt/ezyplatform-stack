<!--
Mirrored from official marketplace documentation.
Source: https://ezyplatform.com/market/items/ecommerce/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-mau-sac-kich-thuoc-cua-san-pham
API: https://ezyplatform.com/api/v1/projects/ecommerce/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-mau-sac-kich-thuoc-cua-san-pham/markdown?lang=vi
Plugin: ecommerce | Fetched: 2026-11-30 | Lang: vi
Do not edit by hand — rerun target/mirror_official_docs.py to refresh.
-->

# Mô tả chi tiết tính năng quản lý màu sắc, kích thước của sản phẩm

Nhiều sản phẩm được bán với nhiều lựa chọn: một chiếc bánh kem có cỡ nhỏ, vừa, lớn, có vị dâu hay vị socola, phủ kem tươi hay kem bơ. E-Commerce cho phép khai báo các lựa chọn này ngay trên một sản phẩm bằng ba thuộc tính **kích thước**, **màu sắc** và **chất liệu**, sau đó đặt giá và số lượng tồn kho riêng cho từng tổ hợp. Bài viết này đi qua từng bước: khai báo kích thước, màu sắc, chất liệu, gắn ảnh cho từng màu, rồi đặt giá và số lượng theo tổ hợp.

Mọi thao tác đều nằm trên trang **Chi tiết sản phẩm**: vào **E-Commerce** > **Các sản phẩm**, nhấn vào sản phẩm cần cấu hình. Cách tạo sản phẩm có trong bài [Hướng dẫn tạo mới sản phẩm trong Admin](/market/items/ecommerce/docs/huong-dan-tao-moi-san-pham-trong-admin).

# Khai báo kích thước, màu sắc và chất liệu

Ba thuộc tính nằm liền nhau trên trang chi tiết sản phẩm, ngay dưới phần danh mục và thẻ.

![Kích thước, màu sắc và chất liệu của sản phẩm](/api/v1/media/d0088e919c6d6de22b3a69b2b19d60eb1b0f4a2e1c7e01f22ec0b81c8b3f423c.png)

1. **Các kích thước**: nhập toàn bộ danh sách kích thước, cách nhau bởi dấu phẩy (ví dụ `Nhỏ,Vừa,Lớn` hoặc `S,M,L,XL`), rồi nhấn **Lưu**. Thêm giá trị `Customize` nếu cho phép khách đặt kích thước tuỳ chỉnh.
2. Danh sách kích thước đã lưu, mỗi dòng gồm tên và ID.
3. **Thêm** màu sắc mới (xem phần **Thêm màu sắc** bên dưới).
4. Danh sách màu sắc, mỗi dòng gồm tên hiển thị, tên, ID và mã màu. Nhấn vào tên màu để mở trang ảnh của màu, biểu tượng bút để sửa, thùng rác để xoá.
5. **Thêm** chất liệu mới (xem phần **Thêm chất liệu** bên dưới).
6. Danh sách chất liệu, thao tác giống danh sách màu sắc.

Ô kích thước luôn chứa toàn bộ danh sách: khi lưu, kích thước nào không còn trong ô sẽ bị xoá cùng với giá đã đặt cho kích thước đó. Hãy kiểm tra kỹ trước khi xoá bớt một kích thước của sản phẩm đang bán.

## Thêm màu sắc

Nhấn **Thêm** cạnh **Các màu sắc** để mở hộp thoại **Thêm màu sản phẩm mới**.

![Hộp thoại thêm màu sản phẩm](/api/v1/media/08c2eb2e80abcd5784d0bb6fedc2179c40120a885fc737223c2bc047ab947d15.png)

1. **Các màu có sẵn**: danh sách các màu đã dùng cho những sản phẩm khác của cùng cửa hàng. Chọn một màu để điền sẵn tên, tên hiển thị và mã màu, giúp các sản phẩm dùng chung một bộ màu thống nhất.
2. **Tên** (định danh, viết chữ thường không dấu, nối bằng dấu gạch ngang, ví dụ `vang-chanh`) và **Tên hiển thị** là tên khách nhìn thấy (ví dụ "Vàng chanh").
3. **Mã**: mã màu dạng hex (ví dụ `#fdd835`), giao diện dùng mã này để vẽ ô màu cho khách chọn.
4. **Số lượng sản phẩm**: số lượng còn của sản phẩm theo màu này.
5. **Thêm**: lưu màu, danh sách màu được cập nhật ngay.

## Ảnh theo màu sắc

Mỗi màu có thể có bộ ảnh riêng, để khi khách chọn màu thì giao diện hiển thị đúng ảnh của màu đó. Nhấn vào tên màu trong danh sách màu để mở trang **Các đa phương tiện màu sản phẩm**.

![Trang ảnh của một màu sản phẩm](/api/v1/media/3f923ac58306e5cdb5e215211bb4efd6d0f9641d14758a7e51d3236f4ec1bf6b.png)

1. **Thêm mới**: chọn một hoặc nhiều ảnh, video trong thư viện đa phương tiện.
2. Thông tin của màu: sản phẩm, ID, tên, tên hiển thị và mã màu.
3. Danh sách ảnh của màu: kéo thả để đổi thứ tự, nhấn dấu × để gỡ.

Chất liệu cũng có trang ảnh riêng tương tự, mở bằng cách nhấn vào tên chất liệu.

## Thêm chất liệu

Nhấn **Thêm** cạnh **Các chất liệu** để mở hộp thoại **Thêm chất liệu sản phẩm mới**.

![Hộp thoại thêm chất liệu sản phẩm](/api/v1/media/d24a15278e2295c342f24631e2808da03428cc96f3b622928e0b2f336e120b18.png)

1. **Các chất liệu có sẵn**: chọn lại chất liệu đã dùng cho sản phẩm khác của cùng cửa hàng.
2. **Tên** (định danh) và **Tên hiển thị** của chất liệu.
3. **Số lượng sản phẩm** theo chất liệu này.
4. **Thêm**: lưu chất liệu.

# Giá và số lượng theo tổ hợp

Sau khi đã có kích thước, màu sắc và chất liệu, bạn đặt giá và số lượng cho từng tổ hợp ở hai bảng **Giá theo kích thước và màu sắc** và **Số lượng theo kích thước và màu sắc**, nằm ngay dưới phần giá của sản phẩm.

![Bảng giá và bảng số lượng theo tổ hợp](/api/v1/media/ad50fb4d5c949062bdd5a2766cd62b6567863d7cb2a6ed4f83c07c3109449989.png)

1. Bảng giá: mỗi dòng là một tổ hợp kích thước, màu sắc, chất liệu cùng **Giá** và **Giá gốc** của tổ hợp đó.
2. **Các hành động**: sửa hoặc xoá giá của một tổ hợp.
3. **Thêm mới** giá cho một tổ hợp.
4. Bảng số lượng: **Số lượng còn lại** và **Số lượng đã bán** của từng tổ hợp, cùng các nút sửa, xoá.
5. **Thêm mới** số lượng cho một tổ hợp.

## Đặt giá cho một tổ hợp

Nhấn **Thêm mới** dưới bảng giá (hoặc biểu tượng bút ở một dòng) để mở hộp thoại **Cập nhật giá sản phẩm theo kích thước và màu sắc**.

![Hộp thoại cập nhật giá theo kích thước và màu sắc](/api/v1/media/cfa4e502fd2fc165060bd000c3180269b789f67400ad638cf4cf51b6ddfe3f7a.png)

1. Chọn **Kích thước**, **Màu sắc** và **Chất liệu** của tổ hợp. Có thể bỏ trống thuộc tính không dùng, ví dụ sản phẩm chỉ có kích thước thì chỉ chọn kích thước.
2. **Giá** của tổ hợp, theo loại tiền đang chọn ở ô **Loại tiền của sản phẩm** phía trên trang. Muốn đặt giá cho loại tiền khác, đổi loại tiền ở ô đó trước rồi mới thêm giá.
3. **Gửi đi**: lưu giá, bảng giá được cập nhật ngay.

## Đặt số lượng cho một tổ hợp

Nhấn **Thêm mới** dưới bảng số lượng (hoặc biểu tượng bút ở một dòng) để mở hộp thoại **Số lượng theo kích thước và màu sắc**.

![Hộp thoại số lượng theo kích thước và màu sắc](/api/v1/media/b268fe75abeaf956bb8f4d5971ac0d4817278e9ad5a788750744d130a7bb20a6.png)

1. Chọn **Kích thước**, **Màu sắc** và **Chất liệu** của tổ hợp.
2. **Số lượng còn lại** và **Số lượng đã bán** của tổ hợp.
3. **Gửi đi**: lưu số lượng.

# Lưu ý

Một vài gợi ý để khai báo biến thể gọn gàng, chính xác:

- Đặt **Tên** màu, chất liệu theo một quy ước thống nhất trong cửa hàng và dùng lại qua ô **Các màu có sẵn** / **Các chất liệu có sẵn** thay vì tạo mới mỗi lần.
- Kiểm tra mã màu trước khi lưu, nhập sai mã thì ô màu trên website sẽ hiển thị sai màu.
- Chỉ đặt giá riêng cho những tổ hợp có giá khác giá chung của sản phẩm, và đặt số lượng cho mọi tổ hợp đang bán để tránh bán quá số hàng còn lại.
- Cách giao diện website hiển thị các lựa chọn (ô màu, nút kích thước, bảng size...) phụ thuộc vào giao diện (theme) bạn đang dùng.
