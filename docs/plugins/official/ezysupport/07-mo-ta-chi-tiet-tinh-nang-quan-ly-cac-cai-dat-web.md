<!--
Mirrored from official marketplace documentation.
Source: https://ezyplatform.com/market/items/ezysupport/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-cac-cai-dat-web
API: https://ezyplatform.com/api/v1/projects/ezysupport/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-cac-cai-dat-web/markdown?lang=vi
Plugin: ezysupport | Fetched: 2026-11-30 | Lang: vi
Do not edit by hand — rerun target/mirror_official_docs.py to refresh.
-->

# Mô tả chi tiết tính năng quản lý các cài đặt web

Trang Các cài đặt web của EzySupport tập trung những thiết lập giúp website mang dấu ấn thương hiệu của bạn: biểu tượng, logo, ảnh chia sẻ, băng rôn, kiểu chân trang, nội dung tiêu đề và chân trang, màu sắc, video giới thiệu, thông báo cookie và mã nguồn bổ sung. Các thiết lập này được giao diện (theme) của website sử dụng, nên một số mục có thể không hiển thị nếu theme bạn đang dùng không hỗ trợ.

#Mở trang các cài đặt web

Trong trang quản trị, chọn **EzySupport → Các cài đặt web**.

![Menu Các cài đặt web trong EzySupport](/api/v1/media/4b71cb22c1d48735613d6ea2816aec51f76ebac06203ddf11af8001edf30a45f.png)

#Hình ảnh và kiểu chân trang

Phần đầu trang cho phép bạn thay các hình ảnh nhận diện của website.

![Hình ảnh và kiểu chân trang](/api/v1/media/df1cc4f5bff557cfce36381684d4381a4aa9a1491169f37ef45519a50cf0178f.png)

1. Mỗi hình ảnh có ảnh hiện tại, nút **Thay đổi** và nút **Mặc định**. Các hình ảnh gồm:
    - **Biểu tượng**: favicon hiển thị trên tab trình duyệt.
    - **Logo**: logo đầy đủ, thường hiển thị ở đầu trang.
    - **Logo không có chữ** và **Logo nhỏ**: các phiên bản logo gọn hơn cho những vị trí hẹp.
    - **Logo trong mã QR**: logo được đặt vào giữa mã QR khi bạn dùng [công cụ tạo QR code](/market/items/ezysupport/docs/huong-dan-su-dung-cong-cu-tao-qr-code-voi-ezysupport).
    - **Ảnh trang**: ảnh đại diện mặc định của các trang, ví dụ ảnh hiển thị khi chia sẻ liên kết lên mạng xã hội (nếu theme hỗ trợ).
    - **Băng rôn** và **Băng rôn trên điện thoại**: ảnh băng rôn cho máy tính và cho điện thoại.
2. **Thay đổi**: mở thư viện media để chọn hoặc tải lên ảnh mới. Ảnh được lưu ngay sau khi bạn chọn.
3. **Mặc định**: bỏ ảnh đã chọn và quay lại ảnh mặc định của website.
4. **Kiểu chân trang**: chọn kiểu bố cục chân trang. Thay đổi được lưu ngay khi bạn chọn.

#Văn bản

Phần **Văn bản** hiển thị các nội dung chữ chính của website và đường dẫn để sửa từng nội dung.

![Các nội dung văn bản](/api/v1/media/e6ca4aa85882f3fad0495957fa3919e77b4026a2b7832681125cfffedda4f233.png)

1. **Tiêu đề trang chính**: tiêu đề và mô tả ngắn hiển thị trên trang chủ.
2. **Chân website - Giới thiệu**: đoạn giới thiệu ngắn ở chân trang.
3. **Chân website - Bản quyền**: dòng thông tin bản quyền ở chân trang.
4. **Các cài đặt khác**: mở trang cài đặt website chung của EzyPlatform để sửa các thông tin khác như tên website.

Nhấn **Sửa** ở mục 1, 2 hoặc 3 để mở trình soạn thảo nội dung tương ứng. Sau khi lưu ở trình soạn thảo, bạn được đưa trở lại trang này.

#Màu sắc và đường dẫn

Hai phần **Màu sắc** và **Các đường dẫn** đều có nút **Lưu** riêng.

![Màu sắc và đường dẫn](/api/v1/media/94e93af09144f25c5ac2c4bc5164c25eb768754f5e7b17b9c4e92a6e40d1b4a8.png)

1. **Màu nền đầu trang**: mã màu hex của phần đầu trang, nhập không kèm dấu `#`, ví dụ `ffffff`.
2. **Màu nền chân trang**: mã màu hex của phần chân trang, ví dụ `1f2937`.
3. **Lưu** để áp dụng hai màu trên.
4. **Đường dẫn video giới thiệu**: dán đường dẫn video (ví dụ một video YouTube) mà theme hiển thị ở phần giới thiệu.
5. **Lưu** để lưu đường dẫn video.

#Thông báo cookie

Phần **Chấp thuận** giúp website hiển thị thông báo xin phép dùng cookie (cookie consent) với người truy cập.

![Cài đặt thông báo cookie](/api/v1/media/410092f3d26fae368f8aa4031176fbc78f600c9d233f5f39f6923c1cff359ee6.png)

1. **Cho phép hiển thị cookie consent trên web**: bật hoặc tắt thông báo cookie.
2. **Tệp JS cookie consent trên web**: đường dẫn tới tệp JavaScript của thông báo cookie bạn muốn dùng.
3. **Lưu** để áp dụng.

Bạn có thể xem cách thiết lập chi tiết trong [Hướng dẫn tích hợp cookie consent khi sử dụng dịch vụ bên thứ ba](/market/items/ezysupport/docs/huong-dan-tich-hop-cookie-consent-khi-su-dung-dich-vu-ben-thu-ba).

#Mã nguồn bổ sung

Phần **Mã nguồn** cho phép bạn chèn thêm mã vào mọi trang của website mà không cần sửa theme.

![Mã nguồn bổ sung](/api/v1/media/d79293becbd836f5c1b740852b68ed8272b34a4e46b7df88e6a4d8cf32070a38.png)

1. **CSS**: các quy tắc CSS để tinh chỉnh giao diện.
2. **Javascript**: đoạn JavaScript chạy trên các trang.
3. **Bổ sung đầu trang**: mã HTML được chèn vào phần đầu trang (thẻ `head`), ví dụ thẻ `meta` hoặc mã xác minh website.
4. **Bổ sung cuối trang**: mã HTML được chèn vào cuối trang, ví dụ mã nhúng khung chat.
5. **Lưu** để áp dụng tất cả mã ở trên.

Hãy kiểm tra kỹ mã trước khi lưu: mã sai có thể làm hỏng giao diện hoặc chức năng của toàn bộ website. Nếu muốn tích hợp Google Analytics hoặc Facebook Pixel, hãy xem [Hướng dẫn tích hợp Google Analytics và Facebook Pixel](/market/items/ezysupport/docs/huong-dan-tich-hop-google-analytics-va-facebook-pixel).
