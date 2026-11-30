<!--
Mirrored from official marketplace documentation.
Source: https://ezyplatform.com/market/items/ecommerce/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-kho
API: https://ezyplatform.com/api/v1/projects/ecommerce/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-kho/markdown?lang=vi
Plugin: ecommerce | Fetched: 2026-11-30 | Lang: vi
Do not edit by hand — rerun target/mirror_official_docs.py to refresh.
-->

# Mô tả chi tiết tính năng quản lý kho

Kho chứa là nơi cửa hàng cất hàng và là điểm lấy hàng khi giao cho đơn vị vận chuyển. Mỗi kho thuộc về một cửa hàng, có địa chỉ đến cấp phường/xã và danh sách sản phẩm kèm số lượng còn lại. Bài viết này giải thích kho được dùng thế nào khi tạo vận đơn, sau đó hướng dẫn tạo kho, chọn kho chính và quản lý sản phẩm trong kho.

# Kho được dùng ở đâu

Khi tạo vận đơn cho một đơn hàng, plugin dựa vào kho để biết lấy hàng ở đâu:

- Chỉ các kho **Đã kích hoạt** và đang chứa sản phẩm của đơn hàng mới được xét.
- Với đơn không phải COD, sản phẩm nằm trong kho ở quận/huyện lân cận địa chỉ người nhận (theo danh sách **Lân cận** của quận/huyện trong trang [Các quốc gia](/market/items/ecommerce/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-cac-quoc-gia)) được lấy từ kho đó. Các sản phẩm còn lại, và toàn bộ sản phẩm của đơn COD, được lấy từ một kho chung trong số các kho trên.
- Mỗi kho được dùng tạo một vận đơn riêng với địa chỉ lấy hàng là địa chỉ của kho, nên một đơn có thể có nhiều vận đơn.

Vì địa chỉ kho là địa chỉ lấy hàng mà đơn vị vận chuyển nhận được, hãy nhập đủ tỉnh/thành phố, quận/huyện và phường/xã. Cách xem và xử lý vận đơn có trong bài [quản lý vận đơn](/market/items/ecommerce/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-van-don).

# Danh sách kho chứa

Trang **E-Commerce > Các kho chứa** liệt kê kho của mọi cửa hàng, kèm người quản lý, số điện thoại, địa chỉ, trạng thái và ngày tạo.

![Danh sách kho chứa](/api/v1/media/92dc9a4644fbf1e6264a1a74313a7ea945d647e355f2bc605cfdcab7b9948193.png)

1. **Thêm mới**: mở form tạo kho cho cửa hàng mặc định.
2. **Tìm kiếm** và **Giới hạn**: tìm theo từ khoá và chọn số dòng mỗi trang.
3. **Cửa hàng**: cửa hàng sở hữu kho, bấm để mở trang chi tiết cửa hàng.
4. **Các hành động**: con mắt để xem chi tiết, máy bay giấy để kích hoạt kho đang chưa kích hoạt (hoặc ngắt liên kết để vô hiệu hoá kho đang kích hoạt), bút để sửa và thùng rác để xoá.

Mỗi cửa hàng cũng có bảng **Các kho chứa** riêng trong trang chi tiết cửa hàng, với nút **Thêm mới** tạo kho cho đúng cửa hàng đó, bộ lọc trạng thái và cột **Kho chính**:

![Các kho chứa trong trang chi tiết cửa hàng](/api/v1/media/383eba32d78a0fcb2fd7ecd0e36697e0c83aaeeedc2adcdfde71f8b3c9697067.png)

1. **Kho chính**: kho chính của cửa hàng hiện chữ **Đúng**. Bấm **Lựa chọn** ở một kho khác để đặt kho đó làm kho chính.

# Thêm kho chứa

Form **Thêm kho chứa** giống nhau ở cả hai nơi, chỉ khác cửa hàng được gắn với kho.

![Thêm kho chứa](/api/v1/media/3b67dfcdf999d4813097028dfe7b3b777f684c77007d9246260aa8f4d0151175.png)

1. **Cửa hàng**: mở từ trang **Các kho chứa** thì kho thuộc cửa hàng mặc định; mở từ trang chi tiết cửa hàng thì kho thuộc cửa hàng đó.
2. **Người quản lý**: một quản trị viên và/hoặc một người dùng phụ trách kho. Gõ tên vào ô rồi chọn trong danh sách gợi ý.
3. **Địa chỉ**: **Quốc gia** (bắt buộc), **Tỉnh/Thành phố**, **Quận/Huyện**, **Phường/Xã** lấy dữ liệu từ trang **Các quốc gia**; ô **Địa chỉ** chỉ cần số nhà và tên đường.
4. **Trạng thái**: chọn **Đã kích hoạt** để kho được dùng khi tạo vận đơn.

**Tên hiển thị** là bắt buộc. **Email** và **Số điện thoại** là thông tin liên hệ của kho. Bấm **Gửi đi** để lưu. Trang sửa kho có các trường giống hệt.

Ngoài form này, khi thêm chi nhánh cửa hàng và đánh dấu **Nó cũng là kho chứa**, plugin tự tạo một kho với tên, địa chỉ và số điện thoại của chi nhánh (xem [quản lý các cửa hàng](/market/items/ecommerce/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-cac-cua-hang)).

# Sản phẩm trong kho

Trang **Chi tiết kho chứa** hiện thông tin của kho, nút **Sửa**, **Xoá**, và bảng **Các sản phẩm** đang có trong kho cùng số lượng còn lại.

![Chi tiết kho chứa và các sản phẩm trong kho](/api/v1/media/c195ca52a0f94f3aeef82c9362503ebb1cd9ff9bbf3275d3c79af9dce6f924bb.png)

1. **Thêm mới**: chuyển bảng sang danh sách mọi sản phẩm của cửa hàng. Bấm biểu tượng dấu cộng ở một sản phẩm, chọn kho và nhập **Số lượng** để thêm vào kho. Bấm **Xong** để quay lại danh sách sản phẩm trong kho.
2. **Hành động hàng loạt**: chọn nhiều sản phẩm bằng ô đánh dấu rồi thực hiện cùng lúc, ví dụ **Thêm các sản phẩm vào kho** (khi đang thêm mới), **Loại bỏ các sản phẩm ra khỏi kho**, xuất bản, lưu trữ, giảm giá, nhập giá từ tệp CSV/Excel hoặc xuất sản phẩm ra tệp.
3. **Còn lại**: số lượng sản phẩm hiện có trong kho.
4. **Các hành động**: bút để sửa số lượng, dấu trừ để bỏ sản phẩm ra khỏi kho (sản phẩm không bị xoá).

Bấm biểu tượng bút để mở hộp thoại sửa số lượng:

![Sửa số lượng sản phẩm trong kho](/api/v1/media/3bb2f6ded7cdbca5b918a68c94bd8fb1870a9e3353ae8fc15520f06da5f533e4.png)

Số lượng trong kho được cập nhật bằng tay ở đây, plugin không tự trừ khi có đơn hàng. Mỗi lần thêm, sửa hoặc bỏ sản phẩm, plugin ghi lại lịch sử thao tác kèm số lượng thay đổi và số lượng hiện tại.

Khi tạo sản phẩm mới, bạn cũng có thể chọn một hoặc nhiều kho ở trường **Kho chứa**: sản phẩm được thêm vào các kho đã chọn, với số lượng của sản phẩm chia đều cho các kho.

# Xoá và vô hiệu hoá kho

Nút **Xoá** (ở trang chi tiết hoặc biểu tượng thùng rác trong danh sách) xoá hẳn kho sau khi bạn xác nhận, và plugin không kiểm tra kho còn sản phẩm hay không. Nếu chỉ muốn tạm ngừng lấy hàng ở một kho, hãy vô hiệu hoá kho: kho không còn được dùng khi tạo vận đơn, còn sản phẩm và số lượng trong kho vẫn được giữ nguyên.
