<!--
Mirrored from official marketplace documentation.
Source: https://ezyplatform.com/market/items/ecommerce/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-tiep-thi-lien-ket
API: https://ezyplatform.com/api/v1/projects/ecommerce/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-tiep-thi-lien-ket/markdown?lang=vi
Plugin: ecommerce | Fetched: 2026-11-30 | Lang: vi
Do not edit by hand — rerun target/mirror_official_docs.py to refresh.
-->

# Mô tả chi tiết tính năng quản lý tiếp thị liên kết

Tiếp thị liên kết (affiliate) cho phép cửa hàng cấp cho mỗi cộng tác viên, người bán hoặc KOL một mã riêng. Từ mã này, người đó tạo link giới thiệu tới bất kỳ trang nào của website; khách bấm vào link rồi mua hàng thì đơn hàng được ghi nhận cho mã, người giới thiệu nhận hoa hồng, và khách có thể được tự động áp một voucher ưu đãi.

Bài viết đi theo hành trình của một mã tiếp thị: quản trị viên tạo mã, cộng tác viên tạo link giới thiệu, khách mua hàng qua link, rồi đơn hàng được ghi nhận và tính hoa hồng.

# Cách tiếp thị liên kết hoạt động

Trước khi đi vào từng màn hình, phần này tóm tắt cả luồng để bạn biết mỗi thiết lập ảnh hưởng tới bước nào:

1. Quản trị viên tạo một **mã tiếp thị liên kết** ở menu **E-Commerce > Tiếp thị liên kết**, gắn mã với người được hưởng hoa hồng và (tuỳ chọn) một voucher.
2. Người được gắn mã vào trang **Tiếp thị liên kết** trong tài khoản trên website, dán link của trang muốn giới thiệu và bấm **Tạo liên kết tiếp thị**.
3. Khách bấm vào link: website lưu mã giới thiệu vào cookie của trình duyệt (mặc định 30 ngày) rồi chuyển khách tới trang được giới thiệu, kèm các tham số theo dõi của mã.
4. Khi khách mở giỏ hàng, voucher gắn với mã (nếu có) được tự động điền và áp dụng.
5. Khi khách đặt hàng, đơn hàng được ghi vào **Lịch sử sử dụng** của mã. Khi đơn được thanh toán, người được gắn mã nhận hoa hồng.

# Danh sách mã tiếp thị liên kết

Menu **E-Commerce > Tiếp thị liên kết** hiển thị toàn bộ mã của hệ thống. Mỗi cửa hàng cũng có bảng mã tiếp thị liên kết riêng trong trang chi tiết cửa hàng.

![Danh sách mã tiếp thị liên kết](/api/v1/media/71f27e2fe96f382dc06b1de96d2057cf325294ec3a634da6dd15525bbaa6264f.png)

1. **Thêm mới**: mở form tạo mã.
2. Bộ lọc theo **Trạng thái**, **Kiểu** và ô **Tìm kiếm** theo từ khoá.
3. **Voucher** gắn với mã, được tự động áp dụng cho khách đến từ link của mã.
4. Giới hạn sử dụng: **Bị giới hạn**, **Số lượng** và **Số lượng với mỗi người dùng**.
5. Hoa hồng (**Phần trăm hoa hồng**, **Số tiền hoa hồng**) và **Người dùng được liên kết**, người nhận hoa hồng.
6. **Các hành động**: xem chi tiết, kích hoạt hoặc ngừng kích hoạt, sửa và xoá mã.

Ngoài các cột trong ảnh, bảng còn có các cột **Người tạo**, **Các ghi chú**, **Hợp lệ từ**, **Hết hạn lúc**, **Tạo lúc** và **Cập nhật lúc**.

# Tạo mã tiếp thị liên kết

Bấm **Thêm mới** để mở trang **Thêm mã tiếp thị liên kết**. Ví dụ dưới đây tạo mã cho cộng tác viên Thu Hà, hưởng 5% hoa hồng.

![Form thêm mã tiếp thị liên kết](/api/v1/media/26825a87c31db6d3091c90680f686924e50a270dab3f3c5cbba5c5ea0c614e16.png)

1. Thông tin chung:
    - **Cửa hàng**: cửa hàng sở hữu mã.
    - **Mã tiếp thị liên kết** (bắt buộc): chuỗi xuất hiện trong link giới thiệu, nên ngắn và dễ nhận biết.
    - **Loại mã**: hiện có loại **Hoa hồng**.
    - **Danh mục**: nhãn tự do để nhóm các mã, ví dụ "Cộng tác viên" hay "KOL".
2. **Voucher**: gõ để chọn một voucher có sẵn. Khách đến từ link của mã sẽ được tự động điền và áp dụng voucher này ở giỏ hàng. Voucher vẫn phải hợp lệ theo các điều kiện của chính nó (xem bài [quản lý các voucher](/market/items/ecommerce/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-cac-voucher)).
3. Giới hạn: đánh dấu **Bị giới hạn** để áp dụng **Số lượng** (tổng số đơn hàng được ghi nhận cho mã) và **Số lượng với mỗi người dùng** (số đơn mỗi khách được ghi nhận). Khi mã hết lượt, voucher không còn được tự động điền nữa.
4. Hoa hồng: **Phần trăm hoa hồng** hoặc **Số tiền hoa hồng**, và **Đối với loại tiền**. Khi bật **Bị giới hạn**, voucher chỉ được tự động điền nếu giỏ hàng của khách dùng đúng loại tiền này.
5. Người nhận hoa hồng: **Người dùng được liên kết** (một tài khoản người dùng trên website) hoặc **Quản trị viên được liên kết**. Người dùng được liên kết sẽ thấy mã này trong trang tài khoản của mình.
6. **Các tham số theo dõi** (mỗi dòng một cặp `tên=giá trị`, ví dụ `utm_source=thuha`) được gắn vào trang đích của mọi link tạo từ mã, giúp công cụ phân tích như Google Analytics nhận ra nguồn truy cập. **Các ghi chú** là ghi chú nội bộ.
7. **Hợp lệ từ**, **Hết hạn lúc** và **Trạng thái**. Ngoài khoảng thời gian hiệu lực, voucher của mã không được tự động điền.

Bấm **Gửi đi** để lưu.

# Trang chi tiết mã tiếp thị liên kết

Bấm vào mã hoặc biểu tượng xem trong danh sách để mở trang chi tiết. Trang gồm thông tin của mã, các mục tiêu và lịch sử sử dụng.

![Chi tiết mã tiếp thị liên kết](/api/v1/media/097cc87e0f43ff7c601f5673fc0acf43c31c7507a36512bc20f2ca263e777337.png)

1. **Sửa**: mở form sửa mã, có các trường giống form thêm mới. Nút **Xoá** nằm ở cuối phần thông tin.
2. Voucher được tự động áp dụng cho khách đến từ link.
3. Giới hạn sử dụng và mức hoa hồng.
4. Người dùng hoặc quản trị viên nhận hoa hồng.
5. Các tham số theo dõi. Hệ thống tự thêm tham số `utm_hash` được tính từ các tham số còn lại.
6. **Cho các mục tiêu**: danh sách người dùng, sản phẩm hoặc danh mục mà chương trình hướng tới, thêm bằng nút **Thêm mới** giống như mục tiêu của voucher. Danh sách này dùng để ghi lại phạm vi của chương trình; việc ghi nhận đơn hàng và tính hoa hồng không phụ thuộc vào nó.
7. **Lịch sử sử dụng**: mỗi đơn hàng đặt qua link của mã là một dòng, gồm khách hàng, mã đơn hàng (bấm để mở đơn), số lượng, trạng thái và thời điểm. Khi đơn hàng bị huỷ hoặc hết hạn thanh toán, trạng thái **Đã được sử dụng** chuyển thành **Bị huỷ** và lượt đó không còn được tính. Lịch sử này cũng hiện trong trang chi tiết đơn hàng.

# Cộng tác viên tạo link giới thiệu

Người dùng được gắn với một mã sẽ thấy mã đó ở trang **Tiếp thị liên kết** trong tài khoản của mình trên website (đường dẫn `/affiliate`).

![Trang tiếp thị liên kết của người dùng](/api/v1/media/8bc50f74eafcc107e597fc57e95e0f1120feb361704f442f1a21885110829b02.png)

1. Bảng **Các mã tiếp thị liên kết** liệt kê các mã của người dùng, kèm **Mã ưu đãi** (voucher) gắn với từng mã.
2. **Xem**: mở trang tạo link giới thiệu của mã.
3. Bảng **Các mã ưu đãi** liệt kê các voucher mà người dùng là **Người nhận hoa hồng**, để họ gửi mã trực tiếp cho khách.

Trong trang của một mã, người dùng dán link của trang muốn giới thiệu (trang chủ, một sản phẩm, một danh mục...) rồi tạo link:

![Tạo link giới thiệu](/api/v1/media/ccae57da1e9f9585c7fa794537697faf9d3350696bbf55ee0801104b424fa8f0.png)

1. **Liên kết**: link của trang đích trên website.
2. **Tạo liên kết tiếp thị**: tạo link giới thiệu.
3. Link giới thiệu được tạo, bấm **Sao chép** để copy. Link có dạng `/referral?referralToken=<mã>&callbackUri=<trang đích kèm tham số theo dõi>`. Nếu website có plugin rút gọn link, link trả về sẽ là link rút gọn.

# Khách mua hàng qua link giới thiệu

Khi khách bấm vào link giới thiệu, website lưu mã vào cookie `referralToken` trong 30 ngày rồi chuyển khách tới trang đích. Trong thời gian này, các đơn hàng khách đặt trên trình duyệt đó đều được ghi nhận cho mã (trong giới hạn lượt của mã), kể cả khi khách quay lại sau vài ngày.

Nếu mã có gắn voucher, voucher được tự động điền ở giỏ hàng:

![Voucher được tự động áp dụng ở giỏ hàng](/api/v1/media/ab20a090b7545af6631f77bba0f172161eb0c59eb08241100f47f5d5fe9f8ff0.png)

1. Mã voucher của mã tiếp thị được điền sẵn và áp dụng ngay, khách vẫn có thể bấm **Hủy** để dùng mã khác.
2. Ghi chú của voucher.
3. Số tiền được giảm và tổng tiền sau khi giảm.

# Hoa hồng tiếp thị liên kết

Khi một đơn hàng được ghi nhận cho mã chuyển sang trạng thái đã thanh toán, plugin cộng hoa hồng cho người dùng hoặc quản trị viên được liên kết với mã:

- Người nhận phải là nhà bán hàng của cửa hàng có sản phẩm trong đơn (thiết lập ở tính năng [quản lý các nhà bán hàng](/market/items/ecommerce/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-cac-nha-ban-hang)).
- Nếu mã có **Số tiền hoa hồng**, mỗi cửa hàng trong đơn trả số tiền này. Nếu không, hoa hồng bằng **Phần trăm hoa hồng** của mã nhân với giá trị sản phẩm của cửa hàng đó trong đơn; mã không đặt phần trăm thì dùng tỉ lệ hoa hồng của nhà bán hàng.
- Không tính hoa hồng khi người nhận chính là người mua.
- Nếu đơn hàng bị từ chối sau đó, khoản hoa hồng đã cộng được trừ lại.

Hoa hồng được cộng dồn vào hoa hồng hàng tháng của nhà bán hàng.

# Lưu ý khi quản lý tiếp thị liên kết

- Mã tiếp thị nằm trong mọi link đã phát cho khách, nên tránh đổi mã sau khi cộng tác viên đã chia sẻ link.
- Mỗi cộng tác viên nên có một mã riêng để lịch sử sử dụng và hoa hồng tách bạch.
- Đặt **Các tham số theo dõi** khác nhau cho từng mã để so sánh hiệu quả các nguồn giới thiệu trong công cụ phân tích.
- Muốn cộng tác viên được hưởng hoa hồng, hãy thêm họ làm nhà bán hàng của cửa hàng trước khi phát mã.
