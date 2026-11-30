<!--
Mirrored from official marketplace documentation.
Source: https://ezyplatform.com/market/items/ezymail/docs/-huong-dan-tich-hop-mailchimp-api-
API: https://ezyplatform.com/api/v1/projects/ezymail/docs/-huong-dan-tich-hop-mailchimp-api-/markdown?lang=vi
Plugin: ezymail | Fetched: 2026-11-30 | Lang: vi
Do not edit by hand — rerun target/mirror_official_docs.py to refresh.
-->

#Giới thiệu
**Mailchimp** là một nền tảng Email Marketing và Transactional Email phổ biến, hỗ trợ doanh nghiệp gửi email marketing, email tự động và email hệ thống như xác nhận đơn hàng, quên mật khẩu hoặc thông báo tài khoản. Đối với website bán hàng, việc tích hợp Mailchimp Transactional API (Mandrill) giúp hệ thống gửi email nhanh chóng, ổn định và tăng tỷ lệ vào Inbox.Trong bài viết này, bạn sẽ được hướng dẫn chi tiết cách tạo tài khoản và tích hợp Mailchimp API theo đúng quy trình.
![1.png](/api/v1/media/606ffff07c866e06c712b5874f823fc2509490d2dddf17c44c21923b00d70deb.png)
#Bước 1: Truy cập Mailchimp Developer

Đầu tiên bạn truy cập trang [Mailchimp Developer](https://mailchimp.com/) để bắt đầu thiết lập dịch vụ gửi mail.Tại giao diện Mailchimp Developer sẽ xuất hiện nhiều dịch vụ khác nhau như giao diện dưới đây.

![2.png](/api/v1/media/0b5ad45729820bfe9837525700cb6b12d1a5d52c1eac4605384d2d4314b90335.png)

Trong trường hợp cần cấu hình email hệ thống cho website, bạn chọn: Send transactional email and SMS. Đây là khu vực chuyên dùng để cấu hình Email Transactional thông qua API hoặc SMTP. Sau khi nhấn chọn, hệ thống sẽ chuyển sang trang hướng dẫn cấu hình Transactional Email.

#Bước 2: Mở Quick Start của Transactional API

Sau khi truy cập Mailchimp Transactional, hệ thống sẽ hiển thị giao diện Transactional API Quick Start.Tại đây Mailchimp sẽ giới thiệu quy trình thiết lập như giao diện dưới đây.

![3.png](/api/v1/media/c49dd19323bbf6f5c20eb4576163dbcd5921523c5fd811501d6b1d841393bcd1.png)

Ở mục Generate your API key, Mailchimp sẽ hướng dẫn vào Settings. Tuy nhiên trước khi tạo API Key, bạn cần hoàn thành việc đăng ký và kích hoạt tài khoản Mailchimp.
![4.png](/api/v1/media/dd493aa59f3b41ff3d2d98ea94e3c0186e4523197d53dd942b7050f0a5e5809f.png)
#Bước 3: Đăng nhập Mandrill

Tại giao diện Mandrill chọn: **Log in using Mailchimp**.Hệ thống sẽ tự động chuyển đến trang đăng nhập Mailchimp.
![5.png](/api/v1/media/bec9fb1ef362a005eb807408bb7755f1ba80a244c497260543683a0209e38508.png)
Lúc này bạn có thể nhập các thông tin cần thiết. 

![8.png](/api/v1/media/d57aa2b2f5e38ee6efe94334a95335b33741b985ff83fd6e71f1f14ef2ead92a.png)

Sau khi đăng nhập thành công, hệ thống sẽ gửi mã xác nhận qua email mà bạn đã đăng kí và bạn chỉ việc vào lấy mã xác nhận để dán vào popup xác nhận của Mailchimp.

![9.png](/api/v1/media/a85e727e8213e6af0db744d25766913dc27a4c0100470332b4d1682ba8ccb2c5.png)
#Bước 4 : Thiết lập thông tin doanh nghiệp ban đầu trong Mailchimp
Sau khi tạo tài khoản Mailchimp thành công và truy cập lần đầu vào hệ thống, Mailchimp sẽ yêu cầu bạn hoàn thành một số thông tin cơ bản về doanh nghiệp.Đây là bước khởi tạo hồ sơ giúp hệ thống hiểu lĩnh vực hoạt động, đề xuất tính năng phù hợp và hỗ trợ thiết lập các chiến dịch Email Marketing hoặc Transactional Email hiệu quả hơn.

##Điền thông tin cá nhân và thông tin doanh nghiệp

Khi truy cập lần đầu, Mailchimp sẽ hiển thị Welcome! Tell us a bit about you và bạn nhập các thông tin cần thiết như ảnh bên dưới.
![10.png](/api/v1/media/c14a31599f3b22ade0a72f5677ab0ac78f541aaff41f9b8496cbacdee4371dcc.png)
![11.png](/api/v1/media/c16efeee7c4498eeb3c7eb5833e3650c7d4986b9ae44d06a26a531c85bcb8e3d.png)
Nếu không có nhu cầu nhận thông báo quảng cáo hoặc cuộc gọi hỗ trợ từ Mailchimp, bạn có thể bỏ chọn mục này.

##Cấu hình địa chỉ doanh nghiệp

Sau khi nhập thông tin doanh nghiệp,Mailchimp yêu cầu địa chỉ doanh nghiệp vì theo chính sách chống spam (Anti-Spam Laws), địa chỉ này có thể xuất hiện ở cuối Email Marketing được gửi từ hệ thống và bạn tiến hành nhập các thông tin như ảnh bên dưới.
![12.png](/api/v1/media/a2e91b5e694fa440b216a3f29f5a571248449abeb427c973cf61462b8ec4a254.png)
##Chọn lĩnh vực hoạt động của doanh nghiệp
Tại đây hệ thống yêu cầu chọn lĩnh vực hoạt động, bạn có thể bỏ chọn mục này.
![13.png](/api/v1/media/1551377764ec34b2205b60f96e5d94afdb3f4063114672bb2341f997dabbc827.png)
##Chọn các kênh Marketing đang sử dụng

Tại đây chọn các kênh Marketing đang hoặc sẽ sử dụng hoặc bạn có thể bỏ chọn mục này.
![14.png](/api/v1/media/145a0e22e2beecc7aa27a6c9ee5541291de30f044f476e8da7c81a6f6b88be2c.png)

##Chọn công cụ đang sử dụng
Mục này giúp Mailchimp hỗ trợ chuyển dữ liệu từ nền tảng cũ sang,  bạn có thể bỏ chọn mục này.
![15.png](/api/v1/media/5039130835b589507c7e442ed04a82b4c5310989b3a79668f895809f93266498.png)
##Nhập Website để Mailchimp nhận diện thương hiệu
Bước cuối cùng của phần thiết lập ban đầu và bạn nhập các thông tin cần thiết như ảnh bên dưới.

![16.png](/api/v1/media/a8d09692ad4b01ffea8db3bb40813debf55b8844641add60f363047e763337ab.png)
![17.png](/api/v1/media/81c127d8f5677bec66e1c66d5caa3adaea69f1f659164c0ab7747c7c8b3a7a1b.png)

#Bước 5: Lựa chọn gói sử dụng Mailchimp Transactional
Nếu mới bắt đầu hoặc đang thử nghiệm, bạn có thể chọn: ***0–500 Contacts***.Sau đó nhấn: **Next**.
![18.png](/api/v1/media/9a19658fcfbbec15d7a5419b5b21f856ffa1c2b269ceadea51bc972fdc3d8813.png)
![17.1.png](/api/v1/media/3c538f5890837bc6318202ac328508fa4cf1b42b0a7fdaa4ad591846da2f8b67.png)
Hệ thống sẽ hiển thị danh sách các gói.Nếu đang thiết lập thử nghiệm hoặc cấu hình cho website mới, bạn có thể chọn như giao diện bên dưới.

![19.png](/api/v1/media/5c44eeb3eb1eed76bd543fbf080c9587d6e3d01a925e014acb3a5b3a91a1a0d9.png)
![20.png](/api/v1/media/5229cfdc76bc3f092ce81782d0d0c4361359c8250e2fb24f81916c21e37a59e0.png)
![21.png](/api/v1/media/e311c6a656fd7adf814d0c07f70cac4e5228fac193a9590665147da5a324c7d8.png)
#Bước 6: Truy cập Transactional Email (Mandrill)

Tại giao diện Dashboard của Mailchimp, hệ thống thường hiển thị nhiều chức năng liên quan đến Email Marketing.Thông thường Mandrill không hiển thị trực tiếp trong menu.Bạn tìm tại ô Search nhập: **Mandrill hoặc Transactional**.

![22.png](/api/v1/media/51dd796480c8e86dcec99df80aa48bcb205bbab2dcf00a68a02f1ad56980138b.png)

Hệ thống sẽ hiển thị: **Transactional Email**, bạn nhấn chọn để tiếp tục.

![25.png](/api/v1/media/76f0f6d58c28117fd9e1510a6ee01943e20bf9d909ca9e87917392cc61523265.png)

#Bước 7: Kích hoạt Mailchimp Transactional

Khi truy cập lần đầu vào Transactional Email, Mailchimp sẽ hiển thị màn hình giới thiệu và bạn nhấn vào **Try for free**.Hệ thống sẽ kích hoạt môi trường thử nghiệm.
![26.png](/api/v1/media/7a56b6fca5edebd17abfec45ab5865decd3da964137cdae40256d60fb05958ba.png)
Sau khi kích hoạt thành công sẽ xuất hiện:***Demo Usage*** và tại góc trên bên phải bạn click vào mục **Launch app**

![27.png](/api/v1/media/92c1d71d023eced39c5c728791bc638787d3cae0923e9e8eddc0180bc5c6951d.png)

#Bước 8: Thêm Sending Domain vào Mandrill

Sau khi kích hoạt Mailchimp Transactional thành công, bước tiếp theo là thêm domain dùng để gửi Email Transactional.Sending Domain là tên miền mà hệ thống sử dụng để gửi email thay mặt website. Việc khai báo domain giúp Mailchimp xác định email nào được phép gửi thông qua Mandrill và hỗ trợ xác thực bảo mật ở các bước sau.

Tại giao diện Dashboard của Mandrill, hệ thống sẽ hiển thị thông báo  và bạn thực hiện các như giao diện dưới đây


Tại Dashboard Mandrill, hệ thống sẽ hiển thị phần: **Set up sending domain** và bạn nhập tên miền website cần sử dụng gửi email, rồi nhấn **Add domain**.Ví dụ: ***thoitrangcu.io.vn***.Hệ thống sẽ tự động thêm domain vào danh sách quản lý.

#Bước 9: Kiểm tra trạng thái Domain sau khi thêm
Sau khi thêm thành công,bên dưới sẽ xuất hiện danh sách Sending Domains vừa tạo và bạn cần xác minh quyền sở hữu tên miền.

#Bước 10:Xác minh quyền sở hữu Domain bằng TXT Record
Việc xác minh này giúp Mailchimp đảm bảo rằng bạn thực sự có quyền sử dụng domain đó để gửi email, tránh trường hợp giả mạo domain gửi mail.

Tại danh sách Sending Domains chọn: **Verify Domain**.Hệ thống sẽ hiển thị cửa sổ xác minh.Mandrill sẽ cung cấp một đoạn TXT Verification tương tự và Bạn cần sao chép giá trị này để thêm vào DNS của domain như giao diện

#Bước 11:Thêm TXT Verification vào DNS

Truy cập trang quản lý DNS của domain (InterData hoặc nhà cung cấp tên miền đang sử dụng) và tiến hành tạo các record như giao diện bên dưới.

#Bước 12: Kiểm tra trạng thái xác minh

Sau khi DNS cập nhật hoàn tất, quay lại Mandrill và chọn: **Test DNS Settings**.Hệ thống sẽ tiến hành kiểm tra các bản ghi DNS vừa cấu hình.

Nếu cấu hình chính xác, trạng thái xác minh sẽ thay đổi từ: Requires verification Verified Domain

Sau khi hoàn tất xác minh Domain, bạn tiếp tục sang bước cấu hình DKIM và DMARC để tăng độ tin cậy khi gửi email.

#Bước 13: Xác minh quyền sở hữu Domain
Sau khi hoàn tất thêm TXT vào DNS bạn sẽ click vào **Verified Domain** bên góc phải như giao diện dưới đây