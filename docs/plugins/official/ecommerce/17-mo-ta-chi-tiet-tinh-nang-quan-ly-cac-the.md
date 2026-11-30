<!--
Mirrored from official marketplace documentation.
Source: https://ezyplatform.com/market/items/ecommerce/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-cac-the
API: https://ezyplatform.com/api/v1/projects/ecommerce/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-cac-the/markdown?lang=vi
Plugin: ecommerce | Fetched: 2026-11-30 | Lang: vi
Do not edit by hand — rerun target/mirror_official_docs.py to refresh.
-->

# Mô tả chi tiết tính năng quản lý các thẻ

Thẻ (tag) là các nhãn ngắn bạn gắn vào sản phẩm để nhóm chúng theo những tiêu chí mà danh mục không thể hiện được, ví dụ một tiệm bánh gắn thẻ **Bán chạy**, **Hàng mới về**, **Quà tặng sinh nhật** hay **Ít đường**. Một sản phẩm có thể mang nhiều thẻ và một thẻ có thể gắn cho nhiều sản phẩm thuộc nhiều danh mục khác nhau, nhờ đó giao diện website có thể hiển thị nhãn trên trang sản phẩm hoặc liệt kê tất cả sản phẩm cùng một thẻ. Bài viết này đi lần lượt qua màn hình danh sách thẻ, cách thêm, sửa, xoá thẻ, trang chi tiết để quản lý sản phẩm của thẻ và cách gắn thẻ ngay trên trang sản phẩm.

Bạn mở tính năng này trong trang quản trị tại menu **E-Commerce** > **Các thẻ**.

# Danh sách các thẻ

Màn hình danh sách cho thấy toàn bộ thẻ của hệ thống, kèm các thao tác nhanh mà không cần mở từng thẻ.

![Danh sách các thẻ](/api/v1/media/dc193422ff49ec9c503e373379115b1272a8490bfde140c92e389c7467472c4a.png)

1. **Thêm mới**: mở hộp thoại thêm thẻ (xem phần **Thêm mới thẻ** bên dưới).
2. **Hành động hàng loạt**: tích chọn nhiều thẻ ở cột đầu tiên (hoặc ô trên tiêu đề để chọn tất cả), chọn **Xoá các thẻ** rồi nhấn **Thực thi**. Hệ thống hỏi xác nhận trước khi xoá.
3. Bộ lọc: **Tìm kiếm** theo từ khoá, lọc theo **Tên** và chọn số dòng mỗi trang (**Giới hạn**). Gõ nội dung rồi nhấn **Enter** để lọc, xoá trống ô để trở về danh sách đầy đủ.
4. **Tên** của thẻ, nhấn vào tên để mở trang chi tiết của thẻ.
5. **Trạng thái** của thẻ: **Đã kích hoạt** hoặc **Chưa kích hoạt**. Thẻ tạo mới luôn ở trạng thái **Đã kích hoạt**.
6. **Các hành động**: xem chi tiết (con mắt), sửa tên (bút) và xoá (thùng rác).

Bảng còn cho biết **Người tạo** (quản trị viên đã tạo thẻ), thời điểm **Tạo lúc** và **Cập nhật lúc**. Bên dưới bảng là tổng số thẻ và các nút chuyển trang.

# Thêm, sửa và xoá thẻ

Thẻ chỉ có một thông tin cần nhập là tên, nên việc thêm và sửa đều làm trong một hộp thoại nhỏ ngay trên màn hình danh sách. Phần này cũng nói rõ điều gì xảy ra với sản phẩm khi bạn xoá một thẻ.

## Thêm mới thẻ

Nhấn **Thêm mới** trên màn hình danh sách để mở hộp thoại **Thêm thẻ mới**.

![Hộp thoại thêm thẻ mới](/api/v1/media/c26bf4c10278825c7bea4238e02563bd8e8dd203d9e83e453865bdc30971ab6d.png)

1. **Tên**: tên thẻ khách sẽ nhìn thấy, ví dụ "Bánh quy". Tên là bắt buộc và không được trùng với thẻ đã có; hệ thống so sánh không phân biệt chữ hoa, chữ thường nên "bánh quy" và "Bánh Quy" bị coi là trùng và báo lỗi ngay dưới ô nhập.
2. **Thêm**: lưu thẻ (hoặc nhấn **Enter** trong ô tên). Thẻ mới xuất hiện ở đầu danh sách.

Bạn cũng có thể tạo thẻ nhanh khi đang sửa một sản phẩm, xem phần **Gắn thẻ trên trang sản phẩm**.

## Sửa tên thẻ

Nhấn biểu tượng bút ở cột **Các hành động** để mở hộp thoại **Sửa thẻ**.

![Hộp thoại sửa thẻ](/api/v1/media/fd22baaf6c3a9a8b590bac979652e012e6542783488993e4571d220507b2f04f.png)

1. **Tên**: tên mới của thẻ, cũng phải không trùng với các thẻ khác.
2. **Sửa**: lưu thay đổi. Các sản phẩm đang gắn thẻ vẫn giữ nguyên liên kết và hiển thị theo tên mới.

## Xoá thẻ

Nhấn biểu tượng thùng rác ở cột **Các hành động** (hoặc nút **Xoá** trên trang chi tiết thẻ), hệ thống hỏi xác nhận trước khi xoá.

![Xác nhận xoá thẻ](/api/v1/media/cfc9273a030e34bc5c625c76e99905722e0af9199c11212c24d13bb417fd0910.png)

Khi xoá, thẻ bị xoá hẳn và mọi liên kết giữa thẻ đó với sản phẩm cũng bị gỡ theo. Bản thân các sản phẩm không bị ảnh hưởng, chúng chỉ không còn mang thẻ này nữa. Thao tác không thể hoàn tác, nên hãy mở trang chi tiết để xem thẻ đang gắn cho những sản phẩm nào trước khi xoá.

# Trang chi tiết thẻ

Nhấn vào tên thẻ hoặc biểu tượng con mắt trên màn hình danh sách để mở trang **Chi tiết thẻ**. Trang gồm phần thông tin chung của thẻ và bên dưới là danh sách các sản phẩm đang gắn thẻ đó.

## Thông tin chung

![Thông tin chung của thẻ](/api/v1/media/9a26b12550663eabbd2ddf4d5c332053c02eb8242520afb02377d43a8767fa62.png)

1. **Id** và **Tên** của thẻ.
2. **Thứ tự hiển thị** và **Trạng thái** của thẻ.
3. **Người tạo** (nhấn vào để mở trang của quản trị viên đó), thời điểm **Tạo lúc** và **Cập nhật lúc**.
4. **Xoá**: xoá thẻ, giống nút thùng rác trên màn hình danh sách.

Để đổi tên thẻ, hãy dùng biểu tượng bút trên màn hình danh sách như phần **Sửa tên thẻ** ở trên.

## Sản phẩm của thẻ

Phần **Các sản phẩm** liệt kê các sản phẩm đang gắn thẻ, với ảnh, mã, tên hiển thị, giá, giá gốc, phần trăm chiết khấu, số lượng còn lại, trạng thái và ngày tạo.

![Các sản phẩm đang gắn thẻ](/api/v1/media/82a1b5a10505af18d118666413237c9a7b615bc113dce9716df620ac9afe335c.png)

1. **Thêm mới**: chuyển sang chế độ thêm sản phẩm vào thẻ (xem bên dưới).
2. **Hành động hàng loạt**: tích chọn các sản phẩm rồi chọn một hành động và nhấn **Thực thi**. Ngoài **Loại bỏ các sản phẩm ra khỏi thẻ**, danh sách này còn có các hành động hàng loạt giống màn hình sản phẩm như nhập giá từ file CSV/Excel, xuất sản phẩm ra file, giảm giá hoặc huỷ giảm giá, xuất bản, chuyển nháp, lưu trữ, xoá, đổi loại hoặc trạng thái sản phẩm.
3. Bộ lọc: **Tìm kiếm** theo từ khoá (nhấn **Enter**) và lọc theo **Trạng thái** sản phẩm.
4. **Các hành động** trên từng sản phẩm: mở trang sản phẩm trên website (chỉ hiện khi đã cấu hình tiền tố đường dẫn sản phẩm trong cài đặt), mở trang sửa sản phẩm và gỡ sản phẩm ra khỏi thẻ (dấu trừ màu đỏ, có hỏi xác nhận).

Khi nhấn **Thêm mới**, danh sách chuyển sang hiển thị các sản phẩm **chưa** gắn thẻ này để bạn chọn thêm vào.

![Chế độ thêm sản phẩm vào thẻ](/api/v1/media/02004a4713bec39556f33c896befc2be3306b5736aef28f69ba66bc9c0a21c24.png)

1. **Xong**: kết thúc việc thêm và quay lại danh sách sản phẩm đang gắn thẻ.
2. **Thêm các sản phẩm vào thẻ**: tích chọn nhiều sản phẩm, chọn hành động này rồi nhấn **Thực thi** để thêm tất cả cùng lúc. Dùng ô **Tìm kiếm** để tìm nhanh sản phẩm cần thêm.
3. Dấu cộng ở cột **Các hành động**: thêm từng sản phẩm vào thẻ sau khi xác nhận.

# Gắn thẻ trên trang sản phẩm

Ngoài trang chi tiết thẻ, bạn có thể gắn hoặc gỡ thẻ ngay khi đang xem một sản phẩm tại **E-Commerce** > **Các sản phẩm** > chọn sản phẩm, ở dòng **Các thẻ**.

![Gắn thẻ trên trang chi tiết sản phẩm](/api/v1/media/e9f72c112db8bf1787f40abd318ea074ec82d541811b21490915926a6d39b86d.png)

1. Ô nhập tên thẻ: gõ vài chữ để chọn trong danh sách gợi ý các thẻ đã có, rồi nhấn **Thêm** (hoặc **Enter**). Có thể nhập nhiều thẻ một lúc, ngăn cách bằng dấu phẩy, ví dụ `Ít đường, Hàng mới về`. Nếu tên chưa có thẻ nào, hệ thống tự tạo thẻ mới với tên đó rồi gắn vào sản phẩm.
2. Danh sách các thẻ sản phẩm đang mang: nhấn vào tên để mở trang chi tiết thẻ, nhấn biểu tượng thùng rác để gỡ thẻ khỏi sản phẩm (thẻ vẫn còn, chỉ không gắn với sản phẩm này nữa).

# Thẻ hiển thị trên website

Thẻ được dùng ở phía website thông qua giao diện (theme) bạn đang cài:

- Dữ liệu chi tiết sản phẩm trả về danh sách thẻ của sản phẩm (`tags`), để giao diện hiển thị nhãn như "Bán chạy" hay "Hàng mới về" trên trang sản phẩm.
- API danh sách sản phẩm `GET /api/v1/products` nhận tham số `tagId` để lấy các sản phẩm cùng một thẻ, giao diện dùng nó để làm trang hoặc khối "Sản phẩm bán chạy", "Hàng mới về"...

Việc thẻ được hiển thị ở đâu và trông như thế nào do giao diện quyết định, nên sau khi gắn thẻ hãy mở website để kiểm tra kết quả.

# Lưu ý

- Đặt tên thẻ ngắn gọn, dễ hiểu với khách hàng và thống nhất cách viết, vì tên thẻ có thể được hiển thị trực tiếp trên website.
- Dùng danh mục cho cách phân loại chính (Bánh kem, Bánh nướng...) và dùng thẻ cho các đặc điểm phụ hoặc tạm thời (Bán chạy, Giảm giá cuối tuần...); khi chương trình kết thúc, gỡ thẻ khỏi sản phẩm hoặc xoá thẻ để danh sách không bị loãng.
- Trước khi xoá một thẻ, hãy xem phần **Các sản phẩm** trong trang chi tiết thẻ vì việc xoá sẽ gỡ thẻ khỏi tất cả sản phẩm và không thể hoàn tác.
- Gõ tên thẻ trên trang sản phẩm nên chọn trong danh sách gợi ý để tránh vô tình tạo thêm thẻ mới do gõ sai chính tả.
