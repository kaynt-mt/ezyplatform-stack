<!--
Mirrored from official marketplace documentation.
Source: https://ezyplatform.com/market/items/ezypayment/docs/tich-hop-payfs
API: https://ezyplatform.com/api/v1/projects/ezypayment/docs/tich-hop-payfs/markdown?lang=vi
Plugin: ezypayment | Fetched: 2026-11-30 | Lang: vi
Do not edit by hand — rerun target/mirror_official_docs.py to refresh.
-->

# Giới thiệu

[PayFS](https://payfs.vn/) là một nền tảng cho phép lắng nghe biến động số dư trên tài khoản ngân hàng của bạn. Bạn có thể tích hợp webhook với PayFS để tự động xác nhận đơn hàng hay gửi thông báo số dư cho các phòng ban liên quan.

![Screenshot 2026-04-07 at 21.14.47.png](/api/v1/media/18e1490bd7150a0449bf898b4b026e2cbf745c8792a943dad6a2bb6094da60af.png)

Bài viết này sẽ giúp bạn hiểu rõ:

- Nguyên lý hoạt động của PayFS.
- Cách tạo và sử dụng khóa đúng cách.
- Cách khởi tạo PayFS workspace.
- Liên kết tài khoản ngân hàng.
- Tạo webhook.
- Tích hợp PayFS và EzyPayment.

# Nguyên lý hoạt động

PayFS hoạt động dựa trên 3 yếu tố chính:

**1. Kết nối ngân hàng (Open Banking)**
- Bạn đăng nhập PayFS
- Kết nối tài khoản ngân hàng
- PayFS sẽ theo dõi biến động số dư

**2. Nội dung chuyển khoản**

Ví dụ: "YMS12345"

👉 Hệ thống sẽ:

- Đọc mã đơn hàng (12345)
- Mapping với đơn trong website

**3. Callback về website**

👉 Khi có giao dịch:

- PayFS gửi dữ liệu về URL này
- Website xử lý và cập nhật trạng thái đơn hàng

# Tạo Workspace PayFS

![20.png](/api/v1/media/5d6a68b7e20abd09c9566158bce18fb2071443521913e0fa02b3710d3cb14639.png)
![21.png](/api/v1/media/51f2a0beb9d5df370bf3ee80dcedf1b0f445cdf85773a28c56449ea7568ec62d.png)
![24.png](/api/v1/media/83bea5bc5a3876ebdd140a950bfcd4824338e5ebddb426f5269b31cb470eaf74.png)
Khi truy cập PayFS lần đầu, bạn cần:

- Chọn loại workspace (Cá nhân / Doanh nghiệp)
- Nhập tên workspace (ví dụ: Fashion EzyPlatform)
- Chọn dịch vụ: OpenBanking
- Nhấn Tạo để khởi tạo

👉 Đây là bước bắt buộc để sử dụng các tính năng thanh toán qua ngân hàng.
#Xác thực tài khoản
![22.png](/api/v1/media/a9ceacbf183cab79d1db498d77d8c75ec4d5f3bae69c84bf0fdee4baeed773d5.png)
Sau khi đăng ký:

Hệ thống sẽ gửi mã xác thực về email
Nhập mã → Nhấn Verify

👉 Giúp kích hoạt tài khoản và đảm bảo bảo mật.
#Thêm tài khoản ngân hàng
![23.png](/api/v1/media/5a3c8219020c90cac1fb4142ae4dbbd2ea381ef9e81b9235185887f2d4ede017.png)
![25.png](/api/v1/media/7146c081fa8bbc0f5bc6b27b17aadebc7f32ad403377d95cc68a835bf3863c31.png)
![26.png](/api/v1/media/454de108d38d707b95764327f20cba83e4d55bb4b4e3ebc6f6f4c63000303799.png)
Tại màn hình Tài khoản ngân hàng:

- Nhấn Thêm tài khoản ngân hàng
- Chọn ngân hàng (ACB, MB, KLB, OCB,…)
- Tiến hành kết nối

👉 Sau khi kết nối thành công, hệ thống sẽ:

- Đồng bộ giao dịch
- Hỗ trợ nhận diện thanh toán tự động
- Phục vụ đối soát đơn hàng
# Xác thực tài khoản
![27.png](/api/v1/media/270f044b2f6e7151703c5f6518f52a3c9a8b65f11a3eba61aa915e2884d7e0c7.png)
Hệ thống sẽ gửi mã xác thực về email/sms
- Nhập mã OTP
- Nhấn Verify

👉 Sau bước này, tài khoản sẽ được kích hoạt.
#Kiểm tra trạng thái kết nối
![28.png](/api/v1/media/5b317e212780dfb52ef540adcc0c313eec6752d172f1d11fe850e3684017d664.png)
Sau khi kết nối thành công, hệ thống sẽ hiển thị:

- Số tài khoản
- Chủ tài khoản
- Ngân hàng
- Trạng thái kết nối

👉 Bạn có thể quản lý nhiều tài khoản trong cùng một workspace.

#Theo dõi giao dịch và dòng tiền
![31.png](/api/v1/media/c1e10d65e19b950294517a1235a5ccc34ead182b436c0a537bba179362aa3815.png)
Tại Dashboard PayFS, bạn có thể theo dõi:

Tổng số giao dịch
Tiền vào / tiền ra
Biểu đồ biến động dòng tiền
Danh sách giao dịch gần nhất

👉 Giúp bạn:

- Kiểm soát tài chính
- Đối soát đơn hàng nhanh
- Phát hiện giao dịch bất thường
#Kết nối PayFS với website
![30.png](/api/v1/media/b70233d14e49586247549904837570063c4febc65c9824f659c4fd4b509cabf3.png)
![29.png](/api/v1/media/bdbc0b6c466e09b630f5fa12b593983d56a1566747516302ecb182c1793c8531.png)
Sau khi đã cấu hình PAYFS xong, bước tiếp theo cực kỳ quan trọng là liên kết PayFS với website thông qua Webhook để hệ thống có thể:

- Nhận dữ liệu giao dịch theo thời gian thực
- Tự động cập nhật trạng thái đơn hàng
- Đồng bộ thanh toán chính xác
##Lấy Callback URL từ website
![34.png](/api/v1/media/7373795a14e2c140de8af9c391263d7b21541520e5e3e7e83493764cca84f734.png)
![35.png](/api/v1/media/b6d16dbed6bb57c2518263274706586b8dd18f4e8451a47372f82cf97f5fcaad.png)

Tại màn hình cấu hình PAYFS trong Admin:
👉 ***Admin website → cấu hình dịch vụ PAYFS***
👉 Bạn sẽ thấy trường:

Đường dẫn gọi lại (Callback URL)

Ví dụ: `"https://fashion.ezyplatform.com/payment/verify/PAYFS"`
📌 Đây là URL quan trọng dùng để:

- Nhận dữ liệu thanh toán từ PayFS
- Xác nhận giao dịch thành công

👉 Copy URL này để dùng ở bước tiếp theo
##Truy cập cấu hình Webhook trên PayFS
![32.png](/api/v1/media/db44019ea3f668d66a02306c56028d8fefe5e7dbb2f0e032377e7306c16bbbc9.png)
![33.png](/api/v1/media/6bff7560e683dd98fdd228765e474b995e7308ffc0f07c8a442d306603781b7b.png)
![36.png](/api/v1/media/6e9b211cdcffffea39079c01e480b10e815af1ccdb7fd2cb1645a9e7bc99ac92.png)
Trong giao diện PayFS:

👉 Chọn menu: **Cấu hình webhook**

👉 Nhấn nút: **+ Tạo webhook**
Tại popup tạo webhook, bạn nhập thông tin:

- Dán Callback URL đã copy: `"https://yourdomain.com/payment/verify/PAYFS"`
- Nhập tên mô tả hoặc tên website của bạn: **fashion.ezyplatform**
- Danh sách event bạn chọn: **Nhận tiền**
📌 Đây là event quan trọng để:

  - Khi có tiền vào tài khoản
  - PayFS sẽ gửi dữ liệu về website
- Ngân hàng liên kết: Chọn tài khoản ngân hàng đã kết nối trước đó

Ví dụ: "0703946393 - NGUYEN THI THANH TUYEN - MB"
👉 Nhấn **Tạo** để hoàn tất
#Lấy API Key và Secret từ PayFS
![37.png](/api/v1/media/3eddfbed29ebac8e9dfa60c4171affe7dfcb5a2ac05afe878d1f8e904be2ee1c.png)
Sau khi tạo webhook thành công, ngay lập tức sẽ hiển thị cho bạn pop up:

- API Key
- Khóa bí mật

Ví dụ:

  - API Key: pk_xxxxxxxxx
  - Secret: whsec_xxxxxxxx
📌 Lưu ý:

- Key chỉ hiển thị 1 lần
- Nên copy và lưu lại ngay

#Cấu hình Key vào website

![38.png](/api/v1/media/89ba865d05270df5494d9048d9e52ef02fe6abbaa8c68bfcee2c4a386be26392.png)
Quay lại Admin website: **E-Commerce → Các dịch vụ thanh toán → PAYFS**

Nhập thông tin:
- Khóa máy khách (Client Key) → dán API Key
- Khóa bí mật (Secret Key) → dán Secret từ PayFS
👉 Nhấn Lưu
#Kích hoạt dịch vụ thanh toán

👉 Tại trường Trạng thái

Chọn: **Đã kích hoạt**

👉 Nhấn Lưu
# Test hoạt động thực tế

![Screenshot 2026-04-07 at 21.26.56.png](/api/v1/media/aff08cb979ac172e1b8e0aac2b03f792cdfec20bb40a86d6e83a9c241e8231bd.png)

👉 Thực hiện test:

- Tạo đơn hàng trên website
- Chọn thanh toán Pay with bank transfer
- Bạn có thể quét QR code và chuyển khoản (lưu ý không thay đổi số tiền, nội dung chuyển khoản).
- Sau đó bạn sẽ thấy đơn hàng được tự động xác nhận, màn hình được tự động chuyển sang chi tiết đơn hàng, đồng thời biến động số dư cũng xuất hiện trên PayFS.

![40.png](/api/v1/media/a6eca0e738876433f42994ce50d06e7a38100e0af346cf4ed7a87bfa10072389.png)

# Điều kiện để PayFS hoạt động

Để hệ thống chạy đúng, bạn cần đảm bảo:

✅ Workspace đã tạo
✅ Đã kết nối ngân hàng
✅ Tài khoản ở trạng thái Đã kết nối
✅ Callback URL đúng
✅ Nội dung chuyển khoản đúng format