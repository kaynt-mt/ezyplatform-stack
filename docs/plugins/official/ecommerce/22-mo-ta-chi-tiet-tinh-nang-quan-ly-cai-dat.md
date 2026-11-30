<!--
Mirrored from official marketplace documentation.
Source: https://ezyplatform.com/market/items/ecommerce/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-cai-dat
API: https://ezyplatform.com/api/v1/projects/ecommerce/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-cai-dat/markdown?lang=vi
Plugin: ecommerce | Fetched: 2026-11-30 | Lang: vi
Do not edit by hand — rerun target/mirror_official_docs.py to refresh.
-->

# Mô tả chi tiết tính năng quản lý cài đặt

Trang **E-Commerce > Cài đặt** gom toàn bộ cấu hình dùng chung của plugin: các trình xử lý chạy nền (đánh chỉ mục tìm kiếm, tạo vận đơn, tính hoa hồng, nhắc thanh toán...), cách trang quản trị hiển thị đơn hàng và sản phẩm, quy tắc thanh toán trên website, thông báo gửi cho khách hàng và nhà bán hàng, hoá đơn và các file mẫu. Bài viết này đi lần lượt từ trên xuống dưới theo đúng thứ tự các phần trên trang, giải thích mỗi tuỳ chọn ảnh hưởng tới đâu và tuỳ chọn nào cần đi kèm với trình xử lý nào.

# Mở trang cài đặt

Trang cài đặt nằm ở mục cuối cùng của menu **E-Commerce** trong trang quản trị. Tài khoản quản trị cần được phân quyền tính năng quản lý cài đặt mới mở và lưu được trang này.

![Menu Cài đặt của E-Commerce](/api/v1/media/3cc5201dec390e35d0b981358e57744ffc561b9d1b4795ded9c5640f226b647d.png)

1. **Cài đặt**: mở trang cài đặt của E-Commerce. Trang gồm hai khối lớn: danh sách các trình xử lý nền ở phía trên và form cài đặt (Cài đặt chung, Quản lý đơn hàng, Cài đặt thanh toán, Các cài đặt web, Cài đặt hoá đơn) cùng phần **Các mẫu** ở phía dưới.

# Các trình xử lý nền

Phần đầu trang liệt kê các trình xử lý chạy nền định kỳ của plugin. Mỗi trình xử lý quét dữ liệu mới hoặc vừa thay đổi (sản phẩm, đơn hàng, vận đơn...) và làm một việc cố định với dữ liệu đó. Nhiều tuỳ chọn trong form cài đặt bên dưới chỉ có tác dụng khi trình xử lý tương ứng đang chạy, nên đây là phần cần kiểm tra đầu tiên khi một tính năng "không chạy".

## Bật, dừng và khởi động lại

Mỗi dòng gồm tên trình xử lý, các nút điều khiển và một dòng mô tả ngắn.

![Các trình đánh chỉ mục](/api/v1/media/c7d79876e4b9bd3cb7b6da3c35b327244ed4b5fd8fc18d46541d35058bb559d1.png)

1. **Tên trình xử lý**: ví dụ **Trình đánh chỉ mục đơn vị hành chính**.
2. **Dừng** và **Khởi động lại**: hiện khi trình xử lý đang chạy. **Dừng** tắt trình xử lý, **Khởi động lại** dừng rồi chạy lại ngay, hữu ích khi trình xử lý bị treo sau khi đổi dữ liệu hoặc cài đặt. Khởi động lại không quét lại dữ liệu cũ, trình xử lý tiếp tục từ vị trí đã xử lý gần nhất.
3. **Mô tả**: trình xử lý làm gì với dữ liệu.

Trạng thái chạy được lưu lại, nên sau khi khởi động lại server, trình xử lý vẫn giữ trạng thái bạn đã chọn.

![Bắt đầu một trình xử lý và phím tắt lưu cài đặt](/api/v1/media/d44e6be3d357fc6205d83b6731fd683d3b0d3aed4e5954441e8359611a7eb713.png)

1. **Bắt đầu**: hiện khi trình xử lý đang dừng. Trong ảnh, **Trình thêm nhà bán hàng cho cửa hàng mặc định** đang dừng, bấm **Bắt đầu** để chạy.
2. **Trình áp dụng bảng giá sản phẩm** cũng có các nút **Dừng** / **Khởi động lại** giống những dòng khác. Trình này cần chạy thì các bảng giá đã lên lịch mới được áp dụng vào giá sản phẩm.
3. **Nhấn tổ hợp phím Ctrl + S hoặc Command + S để lưu cài đặt**: phím tắt dùng cho form cài đặt bên dưới (xem phần **Lưu cài đặt**).

## Trình đánh chỉ mục và trình thêm liên kết

Các trình đánh chỉ mục tạo từ khoá tìm kiếm cho dữ liệu mới hoặc vừa cập nhật, để ô tìm kiếm trong trang quản trị và trên website tìm thấy chúng. Nếu một trình đánh chỉ mục bị dừng, dữ liệu thêm mới của loại đó sẽ không tìm thấy được bằng ô tìm kiếm cho đến khi bạn chạy lại.

| Trình xử lý | Tác dụng |
|---|---|
| Đơn vị hành chính, quốc gia, tỉnh/thành, quận/huyện, phường/xã | Tạo từ khoá tìm kiếm cho dữ liệu địa chỉ |
| Sản phẩm | Tạo từ khoá từ mã, tên, tên đa ngôn ngữ, danh mục và tag của sản phẩm |
| Danh mục sản phẩm, đơn hàng, vận đơn, voucher | Tạo từ khoá tìm kiếm cho từng loại dữ liệu |
| Cửa hàng, đại lý, chi nhánh, nhà bán hàng | Tạo từ khoá tìm kiếm cho dữ liệu cửa hàng |
| Màu sản phẩm cửa hàng, chất liệu sản phẩm cửa hàng | Tạo từ khoá tìm kiếm cho màu và chất liệu |
| Dịch vụ vận chuyển, dịch vụ thanh toán | Tạo từ khoá từ mã, tên và dịch vụ xử lý |
| Trình thêm liên kết sản phẩm | Tạo liên kết (đường dẫn, ảnh, mô tả) cho sản phẩm sắp ra mắt, đã xuất bản hoặc nổi bật, để chọn khi dựng menu và trang |
| Trình thêm liên kết danh mục sản phẩm | Tạo liên kết cho danh mục và bộ sưu tập đang kích hoạt hoặc đang hiển thị |
| Trình thêm liên kết tag sản phẩm | Tạo liên kết cho tag sản phẩm |

## Trình xử lý đơn hàng, vận đơn và hoa hồng

Nhóm này tự động hoá vòng đời đơn hàng. Cột cuối cho biết cài đặt nào bên dưới điều khiển hành vi của trình xử lý.

| Trình xử lý | Tác dụng | Cài đặt liên quan |
|---|---|---|
| Trình thông báo có đơn hàng mới đến quản trị viên | Định kỳ gửi email số đơn mới và số đơn chờ xác nhận | **Các email quản lý đơn hàng**, **Chu kỳ thông báo có đơn hàng mới** |
| Trình thông báo yêu cầu thanh toán | Nhắc khách thanh toán đơn chưa thanh toán, lỗi thanh toán hoặc đã hết hạn (chỉ đơn mới nhất của khách). Đơn đã hết hạn được mở lại và gia hạn | **Số lần gửi thông báo yêu cầu thanh toán tối đa**, **Chu kỳ gửi thông báo yêu cầu thanh toán**, các tuỳ chọn gửi thông báo/email/QR yêu cầu thanh toán |
| Trình tự động chấp thuận đơn hàng miễn phí | Chuyển đơn chờ xác nhận có tổng tiền bằng 0 sang đã thanh toán | |
| Trình tạo vận đơn | Tạo vận đơn cho đơn đã được duyệt (đã hoặc chưa thanh toán) mà chưa có vận đơn | **Người trả phí vận chuyển mặc định** |
| Trình cập nhật mã lịch sử vận đơn mới nhất | Lưu bản ghi lịch sử mới nhất của từng vận đơn để tra cứu nhanh trạng thái | |
| Trình cập nhật thông tin người tạo đơn hàng | Khi tài khoản khách (ẩn danh) đặt hàng, cập nhật tên, email, số điện thoại, địa chỉ từ đơn vào tài khoản đó và chuyển thành tài khoản thường | |
| Trình thông báo trạng thái đơn hàng cho người dùng | Gửi thông báo và/hoặc email cho khách mỗi khi đơn đổi trạng thái | **Cho phép gửi thông báo đơn hàng**, **Cho phép gửi email thông báo đơn hàng**, **Cho phép gửi thông báo xác nhận thanh toán** |
| Trình cập nhật trạng thái đơn hàng đã hết hạn | Chuyển đơn chờ thanh toán hoặc lỗi thanh toán sang hết hạn khi quá hạn, trả lại voucher và mã tiếp thị liên kết đã dùng | **Khoảng thời gian xác nhận thanh toán** |
| Trình tính hoa hồng cho nhà bán hàng từ người dùng | Khi đơn được thanh toán hoặc bị từ chối, tính (hoặc hoàn lại) hoa hồng tháng cho nhà bán hàng được liên kết với khách | |
| Trình tính hoa hồng cho nhà bán hàng từ phiếu giảm giá | Tính hoa hồng cho nhà bán hàng giới thiệu của voucher, theo hoa hồng của voucher hoặc tỷ lệ mặc định của nhà bán hàng | |
| Trình tính hoa hồng cho nhà bán hàng từ tiếp thị liên kết | Tính hoa hồng cho nhà bán hàng tiếp thị, theo hoa hồng của mã tiếp thị hoặc tỷ lệ mặc định của nhà bán hàng | |
| Trình thêm thông báo hoa hồng cho nhà bán hàng | Thông báo cho nhà bán hàng mỗi khi nhận hoa hồng, kèm tổng hoa hồng tháng và năm | **Cho phép gửi thông báo / email thông báo tiền hoa hồng cho nhà bán hàng** |
| Trình thêm nhà bán hàng cho cửa hàng mặc định | Thêm mọi người dùng (trừ người đã xoá) làm nhà bán hàng của cửa hàng mặc định với tỷ lệ hoa hồng mặc định | |
| Trình cập nhật số lượng sản phẩm từ đơn hàng | Giảm tồn kho, tăng số lượng đã bán khi đơn được duyệt, hoàn lại khi đơn đã duyệt bị từ chối | |
| Tính số lượng sản phẩm trong kho theo lịch sử hành động | Cập nhật số lượng còn lại trong từng kho từ các thao tác nhập kho, xuất kho | |
| Trình áp dụng bảng giá sản phẩm | Áp dụng bảng giá đã lên lịch khi đến thời gian bắt đầu và kết thúc khi đến thời gian kết thúc | |

# Form cài đặt

Bên dưới các trình xử lý là form cài đặt, chia thành năm phần. Mỗi ô đều có dòng mô tả ngay bên dưới. Các thay đổi trong form chỉ được áp dụng sau khi bạn lưu.

## Cài đặt chung

Phần này điều chỉnh các danh sách và form trong trang quản trị.

![Cài đặt chung](/api/v1/media/e8e2f4db733cff676ce8ec7de10fbd46f5e5be08fbf8bd9843af6a0b64365b9b.png)

1. **Trạng thái tìm kiếm đơn hàng mặc định**: trạng thái được chọn sẵn khi mở trang **Các đơn hàng**, ví dụ **Chờ xác nhận** để nhân viên thấy ngay các đơn cần xử lý. Chọn **Tất cả** để không lọc.
2. **Các kiểu sản phẩm bổ sung** và **Trạng thái sản phẩm bổ sung**: thêm loại và trạng thái tự định nghĩa vào danh sách chọn trong form sản phẩm, cách nhau bởi dấu phẩy, ví dụ `COMBO,GIFT`.
3. **Các trạng thái đơn hàng có thể tìm kiếm trên trang admin**: giới hạn các trạng thái hiện trong bộ lọc trạng thái của danh sách đơn hàng, cách nhau bởi dấu phẩy. Để trống để hiện tất cả.
4. **Các siêu dữ liệu sản phẩm bổ sung**: JSON khai báo các trường bổ sung hiện trong form sản phẩm. Mỗi key là một meta key kèm kiểu dữ liệu (`type`, ví dụ `TEXT`, `HTML`) và giá trị mặc định (`defaultValue`). JSON sai định dạng sẽ bị báo lỗi khi lưu.
5. **Các kiểu danh mục bổ sung**, **Các kiểu sách bổ sung**, **Các kiểu đại lý cấp bổ sung**: thêm loại tự định nghĩa cho danh mục (bên cạnh danh mục và bộ sưu tập), sách và đại lý, cách nhau bởi dấu phẩy.
6. **Trình soạn thảo mô tả**: trình soạn thảo dùng để viết mô tả sản phẩm trong trang quản trị, ví dụ TinyMCE. Danh sách gồm các trình soạn thảo đang được cài đặt trên hệ thống.

## Quản lý đơn hàng

Hai tuỳ chọn này điều khiển **Trình thông báo có đơn hàng mới đến quản trị viên** ở phần trên, nên trình xử lý đó phải đang chạy.

![Quản lý đơn hàng](/api/v1/media/aa80df2c0a53fdc925362a9756eda5ba185be58e8811e34cc567d41fd534eb07.png)

1. **Các email quản lý đơn hàng**: các địa chỉ nhận email thông báo đơn hàng mới, cách nhau bởi dấu phẩy hoặc xuống dòng. Để trống thì không có email nào được gửi.
2. **Chu kỳ thông báo có đơn hàng mới** (phút): khoảng thời gian tối thiểu giữa hai lần gửi email. Giá trị phải lớn hơn 0.

## Cài đặt thanh toán

Đây là phần dài nhất, gồm quy tắc ở trang giỏ hàng và thanh toán của website, các thông báo gửi cho khách và nhà bán hàng, thời hạn thanh toán và phí vận chuyển.

![Cài đặt thanh toán, phần 1](/api/v1/media/707b491eec3805ef905191fcc383e2739d8c04606660f897489ab9231ce0eff2.png)

1. **Giỏ hàng và trang thanh toán**:
    - **Mặc định các sản phẩm là yêu cầu vận chuyển**: khi thêm sản phẩm mới, tuỳ chọn cần giao hàng được tích sẵn.
    - **Số sản phẩm tối đa trong giỏ hàng**: số sản phẩm tối đa khách có thể cho vào giỏ, phải lớn hơn 0.
    - **Yêu cầu email thanh toán**: khách bắt buộc nhập email khi thanh toán.
    - **Cho phép thay đổi số lượng sản phẩm thanh toán**: khách đổi được số lượng ngay ở trang thanh toán, không cần quay lại giỏ hàng.
2. **Thông báo trạng thái đơn hàng cho khách**: **Cho phép gửi thông báo đơn hàng** (thông báo trong ứng dụng), **Cho phép gửi email thông báo đơn hàng** và **Cho phép gửi thông báo xác nhận thanh toán** (phát sự kiện để các plugin nhắn tin như EzyOA gửi tin cho khách khi đơn được thanh toán). Cả ba cần **Trình thông báo trạng thái đơn hàng cho người dùng** đang chạy.
3. **Yêu cầu thanh toán**: **Cho phép gửi thông báo yêu cầu thanh toán**, **Cho phép gửi email yêu cầu thanh toán** và **Cho phép tạo QR Code khi thông báo yêu cầu thanh toán** (đính kèm mã QR gồm số tiền và nội dung chuyển khoản).
4. **Hoa hồng cho nhà bán hàng**: **Cho phép gửi thông báo tiền hoa hồng cho nhà bán hàng** và bản email tương ứng. Cần **Trình thêm thông báo hoa hồng cho nhà bán hàng** đang chạy.
5. **Cho phép gửi sự kiện hệ thống đơn hàng của người dùng**: phát sự kiện hệ thống kèm thông tin đơn hàng, khách hàng và sản phẩm mỗi khi đơn đổi trạng thái, để plugin khác hoặc hệ thống bên ngoài xử lý tiếp.
6. **Tiền tố thông báo thanh toán**: tiền tố của nội dung chuyển khoản được tạo cho từng đơn (trong mã QR thanh toán), ví dụ `SHOP`. Khi tiền về tài khoản, nội dung này giúp nhận diện đơn hàng, vì vậy nên đặt ngắn, không dấu và không đổi sau khi đã có đơn.

![Cài đặt thanh toán, phần 2](/api/v1/media/86d95ec12bbec6d08724129476ba4e135d1e7d80654ebae6685ccdebcd37b26d.png)

1. **Địa chỉ và điều khoản trên website**:
    - **Hiển thị lựa chọn quốc gia trên web**: hiện ô chọn quốc gia trong form địa chỉ, cần cho website bán ra nhiều quốc gia. Danh sách quốc gia lấy từ trang [Các quốc gia](/market/items/ecommerce/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-cac-quoc-gia).
    - **Yêu cầu địa chỉ người dùng trên web**: khách bắt buộc nhập địa chỉ.
    - **Yêu cầu người dùng đồng ý điều khoản dịch vụ khi checkout**: khách phải đồng ý điều khoản dịch vụ trước khi đặt hàng.
2. **Người trả phí vận chuyển mặc định**: **Người gửi** hoặc **Người nhận**, được gán cho vận đơn khi tạo vận đơn từ đơn hàng. Đơn miễn phí vận chuyển luôn do người gửi trả, bất kể cài đặt này.
3. **Cho phép tự động xác nhận đơn hàng** và **Chu kỳ kiểm tra trạng thái đơn hàng khi thanh toán** (giây): khi bật, trang thanh toán tự kiểm tra trạng thái đơn theo chu kỳ này và hiện kết quả ngay khi nhận được tiền, khách không phải tải lại trang.
4. **Cho phép người dùng thanh toán đơn hàng trong một khoảng thời gian** và **Khoảng thời gian xác nhận thanh toán** (phút): khách có khoảng thời gian này để thanh toán sau khi đặt hàng và xác nhận đã thanh toán cho đơn đang chờ. Quá thời gian, **Trình cập nhật trạng thái đơn hàng đã hết hạn** chuyển đơn sang hết hạn.
5. **Số lần gửi thông báo yêu cầu thanh toán tối đa** và **Chu kỳ gửi thông báo yêu cầu thanh toán (giờ)**: số lần nhắc tối đa cho một đơn và khoảng cách giữa hai lần nhắc, dùng bởi **Trình thông báo yêu cầu thanh toán**.
6. **Công thức tính chi phí vận chuyển đơn hàng**: đoạn script tính phí vận chuyển khi khách đặt hàng, giá trị của biểu thức cuối cùng là phí. Các biến có sẵn: `orderAmount` (tổng tiền hàng), `minFee` (phí thấp nhất trong các dịch vụ vận chuyển theo loại tiền của đơn) và `userRequestedDomain` (tên miền khách đang truy cập). Ví dụ `if (orderAmount > 350000) { 0; } else { 20000; }` miễn phí vận chuyển cho đơn trên 350.000. Để trống thì phí vận chuyển bằng `minFee`. Công thức lỗi sẽ bị báo khi lưu.

## Các cài đặt web

Phần này quyết định sản phẩm nào hiện trên website và đường dẫn tới chúng.

![Các cài đặt web](/api/v1/media/93ff5ade8456d234422118308a3152a8c5fcddd4507452fe3f322af1d3d70066.png)

1. **Thời gian hiển thị các sản phẩm mới về** (tháng): sản phẩm được tạo trong số tháng này được coi là hàng mới về trên website, phải lớn hơn 0.
2. **Các kích thước sản phẩm có thể tìm kiếm**: các kích cỡ hiện làm bộ lọc tìm kiếm trên website, cách nhau bởi dấu phẩy, ví dụ `S,M,L,XL,XXL`. Chỉ kích cỡ có trong sản phẩm mới được hiện.
3. **Đường dẫn các sản phẩm** và **Tiền tố đường dẫn sản phẩm**: đường dẫn trang danh sách sản phẩm (dùng cho liên kết tiếp tục mua sắm khi giỏ hàng trống) và tiền tố đường dẫn trang chi tiết sản phẩm (ví dụ `/products/`), dùng để tạo liên kết sản phẩm. Hai giá trị này cần khớp với các trang thực tế của theme.
4. **Hiển thị tên bộ sưu tập** và **Hiển thị tên bộ sưu tập chính**: hiện tên các bộ sưu tập, hoặc chỉ bộ sưu tập chính, của sản phẩm trên website (xem [quản lý các bộ sưu tập](/market/items/ecommerce/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-cac-bo-suu-tap)).
5. **Các trạng thái sản phẩm có thể hiển thị** và **Các trạng thái danh mục sản phẩm có thể hiển thị**: chỉ sản phẩm, danh mục và bộ sưu tập có các trạng thái này mới hiện trên website, cách nhau bởi dấu phẩy. Ví dụ bỏ `COMING_SOON` khỏi danh sách để ẩn các sản phẩm sắp ra mắt.

## Cài đặt hoá đơn

Phần cuối của form dùng khi xuất hoá đơn cho đơn hàng.

![Cài đặt hoá đơn](/api/v1/media/9dd33ef49838b62120b34125e9abf6dc2917336c00ee2651626e5a8f5068690f.png)

1. **Ký hiệu hoá đơn mặc định** và **Ký hiệu hoá đơn bán lẻ mặc định**: ký hiệu dùng khi tạo hoá đơn mà không nhập ký hiệu, và ký hiệu mặc định cho hoá đơn bán lẻ.
2. **Script tạo hoá đơn mặc định**: mẫu script nội dung dùng để tạo tài liệu hoá đơn.
3. **Lưu**: lưu toàn bộ form (xem phần tiếp theo).

## Lưu cài đặt

Bấm **Lưu** ở cuối form hoặc nhấn **Ctrl + S** (**Command + S** trên macOS) khi con trỏ đang ở một ô của form hoặc không ở ô nào trên trang. Plugin kiểm tra toàn bộ form trước khi lưu: các ô số như chu kỳ thông báo, thời gian hiển thị sản phẩm mới, khoảng thời gian xác nhận thanh toán, số sản phẩm tối đa trong giỏ, số lần gửi yêu cầu thanh toán phải lớn hơn 0, JSON siêu dữ liệu và công thức phí vận chuyển phải chạy được. Ô nào sai sẽ hiện thông báo lỗi màu đỏ bên cạnh và không có gì được lưu. Khi lưu thành công, góc màn hình hiện thông báo **Lưu thành công** và cài đặt có hiệu lực ngay.

# Các mẫu

Phần **Các mẫu** nằm dưới cùng trang, quản lý các file Excel mẫu mà quản trị viên tải về khi nhập giá hoặc số lượng sản phẩm từ Excel. Khác với form ở trên, thay đổi ở đây được lưu ngay, không cần bấm **Lưu**.

![Các mẫu](/api/v1/media/2ca601b4b243b364dcfce58494bdf70c06dec827dcec92e66159cbb8bcfe39ff.png)

1. **Mẫu danh sách giá sản phẩm để nhập**: file mẫu ở trang nhập giá sản phẩm từ Excel. Khi đã tải file riêng lên, tên file hiện bên cạnh và bấm vào để tải về.
2. **Thay đổi** và **Mặc định**: **Thay đổi** mở thư viện media để chọn hoặc tải lên file của bạn, **Mặc định** bỏ file riêng và quay về file có sẵn của plugin.
3. **Mẫu danh sách số lượng sản phẩm để nhập**: tương tự, cho trang nhập số lượng sản phẩm từ Excel.
