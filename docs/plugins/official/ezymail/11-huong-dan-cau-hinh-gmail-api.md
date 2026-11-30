<!--
Mirrored from official marketplace documentation.
Source: https://ezyplatform.com/market/items/ezymail/docs/huong-dan-cau-hinh-gmail-api
API: https://ezyplatform.com/api/v1/projects/ezymail/docs/huong-dan-cau-hinh-gmail-api/markdown?lang=vi
Plugin: ezymail | Fetched: 2026-11-30 | Lang: vi
Do not edit by hand — rerun target/mirror_official_docs.py to refresh.
-->

#Giới thiệu
**Gmail API** là dịch vụ do Google cung cấp, cho phép ***ứng dụng kết nối với tài khoản Gmail để thực hiện các chức năng như đọc email, gửi email, quản lý nhãn, kiểm tra hộp thư, hoặc đồng bộ dữ liệu email vào hệ thống riêng***. Gmail API là một RESTful API và là lựa chọn phù hợp cho nhiều ứng dụng web cần truy cập dữ liệu Gmail của người dùng theo cơ chế được cấp quyền.

Việc cấu hình Gmail API đúng cách là bước rất quan trọng nếu bạn muốn tích hợp tính năng email vào website, hệ thống CRM, phần mềm quản trị, hoặc các module tự động hóa. Khi cấu hình hoàn chỉnh, hệ thống có thể kết nối an toàn với Gmail thông qua OAuth 2.0 thay vì đăng nhập trực tiếp bằng mật khẩu.

Trong bài viết này, bạn sẽ được hướng dẫn đầy đủ các bước để:

- Tạo project trên Google Cloud
- Truy cập Google Auth Platform
- Cấu hình màn hình xác thực OAuth
- Khai báo Authorized URIs
-  Kết nối tài khoản Google
- Bật Gmail API trong Google Cloud
- Kiểm tra trạng thái OAuth App
- Kiểm tra gửi email thành công
- Kiểm tra lịch sử gửi mail
#Tạo project trên Google Cloud
![8.png](/api/v1/media/5e71c5b0f510291f1afb556e64035a60d1f61b09b14aa005dd31a3589a08c9ea.png)
![9.png](/api/v1/media/81b90c1fd15b915ee843bd7f175af62a99a5b88b8467980afe82807bbc798adb.png)
![10.png](/api/v1/media/2beaa987d0f1f523f11313d4b6855c089e60767d8036ded8bc0892949bafa4b4.png)
Bước đầu tiên là tạo một project để quản lý toàn bộ cấu hình Gmail API.

##Cách thực hiện
Truy cập [Google Cloud Console](https://console.cloud.google.com/welcome?project=fashion-ezyplatform&supportedpurview=project)
##Chọn Project Selector
- Nhấn New Project
- Nhập tên project
- Chọn tổ chức hoặc thư mục nếu có
- Nhấn Create

👉 Sau khi tạo xong, hãy đảm bảo bạn đang đứng đúng project trước khi cấu hình tiếp các bước sau.

Project này sẽ là nơi chứa:

- Gmail API
- OAuth Consent Screen
- OAuth Client ID
- Thông tin xác thực liên quan
#Truy cập Google Auth Platform
![11.png](/api/v1/media/798b9b50726d3985c66b4af899e6a77dfffe9efb60eb797c96924d9d814a5944.png)
![12.png](/api/v1/media/95ed747be99bd55d8cd39c9802c073ca4f3d2587bc0913924cf25c82742da749.png)

Sau khi có project, bạn cần:

- Vào menu: Google Auth Platform
- Nhấn Get started

#Cấu hình OAuth consent screen

OAuth consent screen là màn hình mà Google hiển thị cho người dùng khi ứng dụng của bạn yêu cầu quyền truy cập Gmail. Tại đây, bạn sẽ khai báo tên ứng dụng, email hỗ trợ, logo, domain, chính sách bảo mật và các scope truy cập.
![13.png](/api/v1/media/0408e1a34ed225b10e9d89c2749cb4850fbf6e3a6038a38e54cbf8e6960bfb9b.png)
![14.png](/api/v1/media/eb9127a16d79785ad7c22ee530ba8751a4c510f73b6758e27b31d45bbf8b0dd6.png)
![15.png](/api/v1/media/f966e06fc3bbc40baa230d3b72938ac22b9b849dc7ce62c5f3ba326cc5e5577a.png)
![16.png](/api/v1/media/c8adeaece05d575cb20448d985d8e7727bccf17cc92b14bc4c6b700a671c93aa.png)
![17.png](/api/v1/media/b555c592f186b7654e506f0e23f8b652176da3b6d51ac93dd577e07fba311d8c.png)
##Bước 1: App Information

- App name: (ví dụ: fashion ezyplatform 1)
- User support email: email của bạn → Nhấn Next

##Bước 2: Audience

- Chọn: External → Nhấn Next

👉 Vì website cần dùng cho người dùng bên ngoài

##Bước 3: Contact Information

- Nhập email liên hệ → Nhấn Next

##Bước 4: Finish

- Tick đồng ý điều khoản
- Nhấn Create
#Khai báo Authorized URIs
![19.png](/api/v1/media/59bec012e16ea7448b1cbd9bec804c42c8b4e761158e9156f2a4cf0faf5dde75.png)
![20.png](/api/v1/media/82a150a7f27263fdfecd65e2aba08a5d78f628fe75e1f87126d572f9b1e08eb0.png)
![21.png](/api/v1/media/80012bd4bd5596ab04c613d73286d370289d81fe2f2b8fe5e1745dbadd4b69b0.png)
![22.png](/api/v1/media/26e53558dc6493ac08a06fec784fc70f50e218274ea75bfe725e7603a61742af.png)
![23.png](/api/v1/media/41bc9d2062e3bca3f17364b6c557b2e20fbfc469cf739070fad1ab9be29581f9.png)
##Authorized JavaScript origins

Nhập domain website:Ví dụ:`"https://fashion.ezyplatform.com"`

##Authorized redirect URIs



👉 Dán OAuth Callback URL đã copy ở trong hệ thống Admin như ảnh trên
⚠️ Lưu ý cực kỳ quan trọng:

- Phải giống 100%
- Không sai dấu /
- Không khác http/https
#Kết nối tài khoản Google

![24.png](/api/v1/media/1cd0fd43a2fef6f20696f17b54b59b73bb8e49c72adcf27e92ce08ada95a7e58.png)
![25.png](/api/v1/media/f1450708066e76a9c94139a2b4c96b1242c298510004d462e646333464eeee9e.png)
![26.png](/api/v1/media/cee35dfb5836b10e7d07d785c48686a228979acbdf6b2aa0432180651a605dbd.png)
![27.png](/api/v1/media/a7b77ec5cdf5a40e63d2fdd9f137f466c578929a32da66cad9a0d50766120b4d.png)
![28.png](/api/v1/media/76f99026ba5fcbe6771047974a520a6b66da0ca1c753e2934bbfaac065fefa07.png)
Quay lại màn hình:

***EzyMail → Gmail API***
Thực hiện:

- Nhấn Kết nối tài khoản Google
- Đăng nhập Gmail
- Nhấn Allow / Cho phép

👉 Sau khi thành công: Hệ thống sẽ tự tạo **Refresh Token**
#Bật Gmail API trong Google Cloud
![29.png](/api/v1/media/6ca8040428c172ac4205406108317c1acb56995bcf42c552b9029dba312d016d.png)
![30.png](/api/v1/media/ea4bea6bcc251c8398e12f6d88874b59eb4127ded82718ba8115955b846a3c7b.png)
![31.png](/api/v1/media/2a7aaaa72c467dc927d61776c51416f029f3968b441d382af82fd8bf90989e86.png)
![32.png](/api/v1/media/bba4457eac3ec7fea7b93355b5af0f0f2a22119baf6a90fc02718a68eee50cda.png)
![33.png](/api/v1/media/5666475718cd854b213afe3bbed2dabfa27a0e5850387c67e09d25f4f6e2fb43.png)
![34.png](/api/v1/media/7d6d0db1a19c9467722f2e1b59c960769995aa48479740ef8018a7b4552a68dd.png)

Thực hiện:
- Vào menu: ***APIs & Services → Library/Enabled APIs & services***
- Tìm kiếm: Gmail API
- Chọn đúng dịch vụ Gmail API
- Nhấn Enable
Đảm bảo thấy:
Gmail API → trạng thái Enabled
👉 Nếu chưa bật → sẽ không connect được Gmail ở bước sau

#Kiểm tra trạng thái OAuth App
![36.png](/api/v1/media/07d278af223191d9cb3b9fc4dcfa3beebd15aa9de2141c68b20105261b5969dc.png)\
![37.png](/api/v1/media/e3a9c405c726c4b746fa4314fa440d28410d380900971f482e766fd75afcfe9b.png)
![38.png](/api/v1/media/743debfafe94255c13f60bcbf511ab941f36d90ad0b6bc8f732b50ffd7127fbe.png)
Truy cập:
***Google Auth Platform → Audience→ Publishing app (Testing)***
Có 2 trạng thái:
***1. Testing (mặc định)***
- Chỉ test được với user được thêm vào
- Giới hạn ~100 user
***2. In Production***
- Dùng cho tất cả người dùng
- Không cần add test user
#Kiểm tra gửi email thành công
![35.png](/api/v1/media/648ee01630120682a32b97a0eff6b2ba4d11f7ce79f892b2ba7a0e8b19775fdc.png)
![40.png](/api/v1/media/ff486e9ee95facdf6c6946866ef622a5bef6a7ed259ab8366249649eed27198e.png)
Test trong hệ thống
Vào: EzyMail → Soạn
Nhập:

- Người gửi
- Email nhận
- Tiêu đề
- Nội dung → Nhấn Gửi
👉Email xuất hiện trong Gmail inbox tới người nhận
#Kiểm tra lịch sử gửi mail
![39.png](/api/v1/media/17b44cb25a991ae2081164dce771ca2c734ca490b6d935ffece9b1e2366ffcce.png)
Truy cập:
**EzyMail → Thư đã gửi**
Kiểm tra:
Trạng thái:
✅ Đã gửi
❌ Gửi lỗi

👉 Nếu gửi lỗi:

Kiểm tra lại:

- Client ID / Secret
- Redirect URI
- Gmail API đã enable chưa

#Lưu ý

✅ Không chia sẻ Client ID / Secret. Luôn dùng HTTPS và đảm bảo Redirect URI khớp 100%.
✅ Sai Redirect URI, chưa bật Gmail API hoặc chưa connect Google là nguyên nhân phổ biến khiến hệ thống không gửi được mail.
✅ Khi test sẽ có cảnh báo từ Google. Có thể bỏ qua bằng “Nâng cao → Tiếp tục”, nhưng khi chạy thật cần xác minh app.
✅ Kiểm tra OAuth, token, Gmail API và xem trạng thái trong mục “Thư đã gửi”.
✅ Luôn test trước khi dùng thật và ưu tiên dùng email domain riêng để tăng độ tin cậy.
✅ Chuyển app sang Production, bổ sung Privacy Policy và verify domain để tránh bị Google chặn.