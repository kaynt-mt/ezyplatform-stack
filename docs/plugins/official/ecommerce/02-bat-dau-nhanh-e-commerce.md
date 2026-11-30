<!--
Mirrored from official marketplace documentation.
Source: https://ezyplatform.com/market/items/ecommerce/docs/bat-dau-nhanh-e-commerce
API: https://ezyplatform.com/api/v1/projects/ecommerce/docs/bat-dau-nhanh-e-commerce/markdown?lang=vi
Plugin: ecommerce | Fetched: 2026-11-30 | Lang: vi
Do not edit by hand — rerun target/mirror_official_docs.py to refresh.
-->

# Bắt đầu nhanh E-Commerce

Cài xong E-Commerce, website của bạn đã có đủ các tính năng bán hàng, nhưng để khách thực sự mua được hàng thì cần thiết lập dữ liệu nền (loại tiền, địa chỉ, cửa hàng), đưa sản phẩm lên bán, rồi cài thêm các plugin cho đăng nhập, thanh toán và vận chuyển. Bài viết này liệt kê các bước theo đúng thứ tự thiết lập, mỗi bước dẫn sang bài hướng dẫn chi tiết tương ứng.

# Kích hoạt loại tiền bán hàng

Mọi số tiền trong E-Commerce (giá sản phẩm, đơn hàng, phí vận chuyển, voucher) đều gắn với một loại tiền. Các loại tiền được tạo sẵn đều ở trạng thái **Chưa kích hoạt**, và chừng nào chưa có loại tiền nào được kích hoạt thì các form sản phẩm, đơn hàng, dịch vụ thanh toán chưa dùng được. Vào **E-Commerce > Các loại tiền**, kích hoạt loại tiền bạn bán hàng và đặt làm mặc định theo bài [Mô tả chi tiết tính năng quản lý các loại tiền tệ và tỉ giá](/market/items/ecommerce/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-cac-loai-tien-te-va-ti-gia).

# Nạp dữ liệu quốc gia và địa chỉ

Khách chọn **quốc gia > tỉnh/thành phố > quận/huyện > phường/xã** khi nhập địa chỉ nhận hàng, và cửa hàng, chi nhánh, kho cũng dùng chung dữ liệu này. Vào **E-Commerce > Các quốc gia**, tải dữ liệu đơn vị hành chính và đặt quốc gia mặc định theo bài [Mô tả chi tiết tính năng quản lý các quốc gia](/market/items/ecommerce/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-cac-quoc-gia).

# Tạo cửa hàng và tài khoản nhận tiền

Sản phẩm, kho, chi nhánh và tài khoản nhận tiền đều thuộc về một cửa hàng, và cửa hàng mặc định được dùng để tạo mã QR chuyển khoản ở trang thanh toán. Bước này gồm ba việc nhỏ:

1. Tải và kích hoạt ngân hàng bạn có tài khoản theo bài [Mô tả chi tiết tính năng quản lý các ngân hàng](/market/items/ecommerce/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-cac-ngan-hang).
2. Tạo cửa hàng, đặt làm **Mặc định** và thêm chi nhánh theo bài [Mô tả chi tiết tính năng quản lý các cửa hàng](/market/items/ecommerce/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-cac-cua-hang).
3. Thêm tài khoản ngân hàng nhận tiền cho cửa hàng mặc định theo bài [Mô tả tính năng cài đặt tài khoản ngân hàng cho cửa hàng](/market/items/ecommerce/docs/mo-ta-tinh-nang-cai-dat-tai-khoan-ngan-hang-cho-cua-hang).

# Đưa sản phẩm lên bán

Khi đã có loại tiền và cửa hàng, bạn có thể tạo danh mục để nhóm hàng hoá theo bài [Mô tả chi tiết tính năng quản lý các danh mục sản phẩm](/market/items/ecommerce/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-cac-danh-muc-san-pham), rồi tạo ít nhất một sản phẩm theo bài [Hướng dẫn tạo mới sản phẩm trong Admin](/market/items/ecommerce/docs/huong-dan-tao-moi-san-pham-trong-admin) để thử toàn bộ luồng mua hàng.

# Cho phép người dùng đăng nhập hoặc mua hàng ẩn danh

Giỏ hàng và đơn hàng gắn với tài khoản người dùng, vì vậy website cần plugin [EzyLogin](https://ezyplatform.com/market/items/ezylogin) để khách đăng ký, đăng nhập, hoặc mua hàng ẩn danh mà không cần tạo tài khoản. Cài EzyLogin rồi bật các tuỳ chọn phù hợp theo bài [Mô tả chi tiết tính năng quản lý cài đặt của EzyLogin](https://ezyplatform.com/market/items/ezylogin/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-cai-dat-thuong).

# Cài đặt dịch vụ thanh toán

E-Commerce không tự kết nối với nhà cung cấp thanh toán nào, các dịch vụ thanh toán do plugin khác cung cấp. Cài plugin [EzyPayment](https://ezyplatform.com/market/items/ezypayment) để có các dịch vụ như VNPAY, PAYPAL, PAYFS, PAY2S, sau đó chọn và cấu hình dịch vụ phù hợp với cửa hàng theo bài [Hướng dẫn thiết lập dịch vụ thanh toán cho website](/market/items/ecommerce/docs/huong-dan-thiet-lap-dich-vu-thanh-toan-cho-website). Khi dịch vụ được kích hoạt, trang giỏ hàng sẽ hiển thị nút thanh toán tương ứng.

Các quy tắc ở trang giỏ hàng và thanh toán (bắt buộc email, địa chỉ, thời hạn thanh toán, thông báo đơn hàng, công thức phí vận chuyển...) nằm ở phần **Cài đặt thanh toán** trong **E-Commerce > Cài đặt**, xem bài [Mô tả chi tiết tính năng quản lý cài đặt](/market/items/ecommerce/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-cai-dat).

# Cài đặt dịch vụ vận chuyển

Bước này chỉ cần khi bạn kinh doanh hàng hoá phải giao tận tay khách; nếu bán sản phẩm số hoặc dịch vụ, bạn có thể bỏ qua. Cài plugin [EzyDelivery](https://ezyplatform.com/market/items/ezydelivery) để có các dịch vụ như GHTK, VIETTEL_POST, SPX, 247_EXPRESS, sau đó kích hoạt và cấu hình dịch vụ vận chuyển phù hợp theo bài [Hướng dẫn thiết lập dịch vụ vận chuyển](/market/items/ecommerce/docs/huong-dan-thiet-lap-dich-vu-van-chuyen).

Vận đơn lấy hàng từ kho của cửa hàng, vì vậy hãy khai báo kho chứa và số lượng sản phẩm trong kho theo bài [Mô tả chi tiết tính năng quản lý kho](/market/items/ecommerce/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-kho).

# Thử mua hàng

Khi đã hoàn tất các bước trên, mở website, thêm sản phẩm vào giỏ hàng và thanh toán thử một đơn. Đơn hàng mới sẽ xuất hiện trong trang quản trị tại menu **E-Commerce**, bạn cũng có thể tự tạo đơn cho khách theo bài [Hướng dẫn tạo đơn hàng mới trong Admin](/market/items/ecommerce/docs/huong-dan-tao-don-hang-moi-trong-admin).
