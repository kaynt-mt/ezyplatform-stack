<!--
Mirrored from official marketplace documentation.
Source: https://ezyplatform.com/market/items/ezymail/docs/-huong-dan-tich-hop-amazone-ses
API: https://ezyplatform.com/api/v1/projects/ezymail/docs/-huong-dan-tich-hop-amazone-ses/markdown?lang=vi
Plugin: ezymail | Fetched: 2026-11-30 | Lang: vi
Do not edit by hand — rerun target/mirror_official_docs.py to refresh.
-->

#Giới thiệu
Trước khi có thể sử dụng **[Amazon SES](https://aws.amazon.com/ses/)** để gửi email, bạn cần tạo tài khoản AWS. Đây là nền tảng cung cấp các dịch vụ điện toán đám mây của Amazon, trong đó có dịch vụ gửi email Amazon SES mà chúng ta sẽ sử dụng để tích hợp vào EzyMail.Trong bài viết này, bạn sẽ được hướng dẫn chi tiết từng bước để cấu hình Amazon SES và tích hợp vào website một cách hiệu quả.
![0.png](/api/v1/media/3fa1dcfe1c2c6222d6f6fea5f0b7f402443d7e6f085ae7cb04073723abe6c9c9.png)

#Tạo tài khoản AWS
Đầu tiên, truy cập trang đăng ký AWS và nhập địa chỉ email muốn sử dụng để quản lý hệ thống. Tiếp theo, nhập tên tài khoản AWS để dễ nhận biết và quản lý về sau. Sau khi hoàn tất, nhấn Verify email address để AWS gửi mã xác minh đến email vừa đăng ký.

![1.png](/api/v1/media/eacfe28c558a52b582ea4a439a0858742145fbc1df2d82d0900de783742dc3bf.png)

## Xác minh email AWS

Sau khi gửi yêu cầu xác minh, AWS sẽ gửi một email chứa mã xác thực đến địa chỉ email bạn vừa đăng ký.

![2.png](/api/v1/media/eec6603258e56c1ec70a1ec80066f1e29ca30a68b88a8a348c782cc1493c01ef.png)

👉  Lúc này, bạn hãy mở hộp thư, tìm email từ AWS và sao chép mã xác minh được gửi đến. Quay lại màn hình đăng ký AWS, nhập mã vào ô Verification code rồi nhấn Verify. 

## Tạo mật khẩu đăng nhập AWS

Sau khi xác minh email hoàn tất, AWS sẽ yêu cầu bạn tạo mật khẩu đăng nhập.

![3.png](/api/v1/media/ce990d09ca4b24cf4f72b205cc2f9cd38d6fb1872dd11c8734aa192c6fcad594.png)

👉  Bạn cần nhập mật khẩu đủ mạnh nhằm tăng tính bảo mật cho tài khoản, sau đó nhập lại mật khẩu một lần nữa để xác nhận chính xác thông tin.Sau khi hoàn tất, nhấn **Continue** để chuyển sang bước tiếp theo.

## Chọn loại tài khoản AWS

Tiếp theo, AWS sẽ hiển thị các gói tài khoản để bạn lựa chọn.Nếu mục đích hiện tại chỉ là thử nghiệm hoặc tích hợp SMTP cho website với số lượng email không quá lớn, bạn có thể chọn **Gói miễn phí**. Gói này phù hợp cho việc làm quen và thử nghiệm hệ thống.

![4.png](/api/v1/media/70b9bc95c11b2503477ab0fbfa1e591b7092cd3b1aba4f507f55aeb529f58776.png)

👉  Trong trường hợp website cần triển khai thực tế và gửi email với số lượng lớn, bạn có thể cân nhắc sử dụng Gói trả phí để có thêm tài nguyên và giới hạn sử dụng cao hơn.Với người mới bắt đầu, nên chọn **Chọn gói miễn phí.**

![5.png](/api/v1/media/803609bfc40cc539814a90141d6e03c41774cb4c5ef570be568e51232f2c6747.png)

## Nhập thông tin liên hệ

AWS yêu cầu cung cấp một số thông tin cá nhân để xác minh tài khoản và hỗ trợ quản lý dịch vụ.Tại đây bạn cần điền thông tin cụ thể như ảnh dưới đây.

![6.png](/api/v1/media/05a341fbd058484631b47d122b92c65033e709434a820a388956fff2a214d3b8.png)

Sau khi điền đầy đủ thông tin, tích chọn xác nhận đồng ý với điều khoản sử dụng của AWS và nhấn Đồng ý và tiếp tục.
![7.png](/api/v1/media/c7909bc0d8a1efa21d003d6aa6501fd442e105d6fe051da037d13a1524769126.png)

👉  Lưu ý: nên nhập thông tin chính xác để tránh gặp khó khăn trong quá trình xác minh tài khoản hoặc thanh toán về sau.

## Thêm phương thức thanh toán

Mặc dù có gói dùng thử miễn phí, AWS vẫn yêu cầu thêm thẻ thanh toán để xác minh danh tính và hạn chế việc tạo tài khoản giả mạo.Bạn cần nhập thông tin cụ thể như ảnh dưới đây.

![8.png](/api/v1/media/f2ab8f59e33c015fd5c58765c797c47568c0308e2d5e683e8639266ddeea7a26.png)

👉  AWS có thể tạm thời giữ khoảng 1 USD để xác minh thẻ. Khoản tiền này thường sẽ được hoàn lại sau vài ngày và không phải phí sử dụng dịch vụ.Sau khi hoàn tất, tiếp tục sang bước tiếp theo.

## Truy cập Amazon SES

Sau khi đăng nhập thành công vào AWS Console, bạn sẽ thấy giao diện quản lý dịch vụ.

![9.png](/api/v1/media/dc706a4f134c0da16ab36a7af9ede308883eee059210b1c74509a523e72299e5.png)

Tại thanh tìm kiếm phía trên màn hình, nhập từ khóa: **SES   → chọn Amazon Simple Email Service**. Đây là dịch vụ chuyên dùng để gửi và nhận email mà chúng ta sẽ cấu hình để kết nối với EzyMail.

![10.png](/api/v1/media/ae87f2e67a55497d2b66c7d41d9654729f9de6236a2c1e4e8cb56a3df1d8cc6c.png)

## Chọn Region phù hợp

Amazon SES hoạt động theo từng khu vực (Region). Việc lựa chọn Region phù hợp sẽ giúp cải thiện tốc độ xử lý và giảm độ trễ khi gửi email.Trong trường hợp này, ví dụ mình sẽ sử dụng **ap-southeast-1** . Bạn có thể thay đổi Region ở góc trên bên phải màn hình AWS.

![12.1.png](/api/v1/media/b969fbc0735a8e2a084365c59db069ac6f7814b9495dfc924d3ea3b146137e83.png)

#Truy cập Amazon SES và bắt đầu thiết lập Amazon SES Mail Sandbox bằng Gmail trên EzyPlatform

Sau khi truy cập giao diện Amazon SES, bạn sẽ thấy phần hướng dẫn khởi tạo ban đầu.Để bắt đầu thiết lập hệ thống gửi email, nhấn: **Get Started**. Hệ thống sẽ chuyển bạn sang quy trình cấu hình chi tiết.Giao diện đầu tiên sẽ hiển thị phần giới thiệu dịch vụ gửi email của Amazon SES. Đây là hệ thống hỗ trợ gửi email giao dịch và email marketing với khả năng mở rộng lớn, phù hợp để tích hợp với website.

![40.png](/api/v1/media/abaa4164e5ca07aa4c10ab529c36600d1f93c5515b40acc5ed710bf07be7887a.png)

Ở khung bên phải màn hình, nhấn nút: **Get started** để bắt đầu quá trình cấu hình.

![41.png](/api/v1/media/8d0a3fccddf73af554a8648112783cc33099c94ecd1e404f9510119d01e80d7b.png)

##Thêm địa chỉ Gmail xác minh

Tiếp theo hệ thống sẽ chuyển đến màn hình **Add your email address**.Tại ô Email address, nhập địa chỉ Gmail mà bạn muốn sử dụng để gửi thư trên hệ thống.Sau khi nhập xong, nhấn Next để tiếp tục.
![42.png](/api/v1/media/8a3905b6c4fb26c5a8d5c5ad573d1009fc13d8b504e8fb6e66945c4258e489fe.png)

##Thiết lập Deliverability enhancements

Tiếp theo hệ thống sẽ hiển thị phần** Deliverability enhancements – optional**.Đây là nhóm thiết lập bổ sung giúp cải thiện khả năng gửi thư và theo dõi hiệu quả email.Đối với nhu cầu thiết lập cơ bản bằng Gmail, bạn có thể cấu hình như sau:

![43.png](/api/v1/media/a74fd0c29124e911b2a076be51e2e838265eac708dcd11a3988f2337e5ee4a64.png)

##Bỏ qua Dedicated IP Pool
Tiếp theo hệ thống sẽ hiển thị phần: **Create your Dedicated IP pool**.Đây là tính năng sử dụng IP riêng cho email.Với tài khoản Gmail hoặc website mới, bạn chưa cần cấu hình phần này.

![44.png](/api/v1/media/8a883a0342e66008b907c4455e41264770d0a7759de7f2421e9cc223cd574fa8.png)

##Bỏ qua Tenant Management

Ở bước tiếp theo hệ thống hiển thị:**Add tenant management**. Tính năng này dùng để quản lý nhiều nhóm khách hàng hoặc nhiều hệ thống email khác nhau trong cùng tài khoản AWS.Nếu chỉ sử dụng cho một website hoặc một hệ thống EzyPlatform, bạn không cần thiết lập.

![45.png](/api/v1/media/665563b8393e7a9ec6fa290e53048d3a7f4abbcab2a83adacb6e747972e7813a.png)

##Kiểm tra toàn bộ thông tin trước khi khởi tạo

Amazon SES sẽ hiển thị màn hình tổng hợp toàn bộ cấu hình vừa thiết lập.Nếu mọi thông tin chính xác, bạn nhấn: **Get started** để hoàn tất quá trình khởi tạo.

![46.png](/api/v1/media/e5da7d403fab00c6ffaf8c6c8fe97c87af61312fa9b6e8aa34e9c7524298ff3b.png)

##Kiểm tra trạng thái Sandbox của Amazon SES

Sau khi hoàn tất, hệ thống sẽ chuyển về giao diện quản lý Amazon SES.Lúc này bạn sẽ thấy trạng thái: **You are in Sandbox**.Đây là trạng thái mặc định của tài khoản SES mới tạo.

![47.png](/api/v1/media/f537cde9023568f443a0d9d80067d033cf045e77ffca0fa3bedc8b2ccd880b9f.png)

##Gửi lại email xác minh nếu chưa nhận được

 Tại giao diện Account Dashboard, góc bên phải có hiển thị thông báo **View get set up page** bạn cần click chọn vào mục để kiểm tra xem email đã được verify chưa.

![48.png](/api/v1/media/d9766ce623abf6816512d9c8fac56b884ace89ac84c71001f4eef8f799c7961f.png)

Trong mục Open tasks, hệ thống sẽ hiển thị phần:**Verify email address**. Nếu chưa nhận được email xác minh từ AWS, bạn có thể nhấn: **Resend** để hệ thống gửi lại email xác minh.Sau đó mở Gmail để kiểm tra thư.
![49.png](/api/v1/media/028ff68efbecb3a40da35246de2a5beb6402157ffa923617b1bbdbc3f16edfe9.png)

##Mở Gmail và xác nhận email

Truy cập hộp thư Gmail vừa đăng ký.Lúc này bạn sẽ nhận được email với tiêu đề gần giống như giao diện dưới đây.
![50.png](/api/v1/media/e5511c7189f0408cc94a91b032b1fa80e6126f1713cdf3cdc908771c90668b12.png)

👉 Sau khi xác minh thành công, quay lại giao diện Amazon SES.Ở mục Verify email address, trạng thái chờ xác minh sẽ biến mất hoặc chuyển sang trạng thái đã xác minh.

##Lỗi Region khi đã xác minh email 
Nếu trong trường hợp đã xác minh, nhưng vẫn bị lỗi khi gửi email có thể region trang Admin của bạn chưa tương ứng với region của Amazone SES và bạn cần phải sao chép region trong đường dẫn như ví dụ dưới đây.

![51.png](/api/v1/media/736e6ef585aadea9306879e1dbb6a2a534a451f4063186571ab14d506630d239.png)

Sau đó, bạn có thể dán vào nơi cấu hình Admin của bạn như sau.

![52.png](/api/v1/media/9ee0da51761153e53b75d9f0c06c4ed13e02ecb94c282284d4b62592f730d8e4.png)
![53.png](/api/v1/media/84767389e12bc52fc06db33256754b38a0589203bdfd59b2df81aeb197d669cf.png)

#Sử dụng AI hỗ trợ thiết lập Amazon SES nhanh hơn
Tại giao diện AWS, ở khu vực bên trái màn hình sẽ xuất hiện khung Amazon Q – trợ lý AI của AWS. Bạn chỉ cần nhập câu hỏi bằng ngôn ngữ tự nhiên, hệ thống sẽ tự động gợi ý hướng dẫn, tài liệu và cách xử lý phù hợp.

![58.png](/api/v1/media/c02054ed12502ff07890e83509e3f19125657f2871c6e7cb855b541bfbe556e2.png)

👉Trong quá trình cấu hình Amazon SES, nếu bạn chưa quen với các thuật ngữ kỹ thuật như Sandbox, Verify Email, DNS Records, SMTP, Dedicated IP hoặc gặp lỗi trong quá trình xác minh, bạn có thể tận dụng Amazon Q AI được tích hợp sẵn ngay trong AWS để hỗ trợ.

#Gửi thử email kiểm tra

Sau khi cấu hình hoàn tất, bạn nên gửi thử một email để kiểm tra hệ thống hoạt động chính xác.

![54.png](/api/v1/media/15d69aaa2ec9c0d057c760ef6d93f1e614adfbc40f1e6303102df4a7248df30c.png)
![55.png](/api/v1/media/a52a36f6b7bc6e007bfc5152f2c75f63df70e0058fe89e5a6dd04a6f783d33a9.png)

Nếu hiển thị **Đã gửi**, điều này cho thấy hệ thống Amazon SES đã kết nối thành công với EzyMail và email đã được xử lý chính xác.
![56.png](/api/v1/media/6d47730ac3cf216331a3996d08830caf89d0e788e0f9ab9cc6feebac77e9452b.png)


# Kiểm tra email ngoài thực tế

Sau khi hoàn tất toàn bộ cấu hình, hệ thống EzyMail sẽ có thể tự động gửi email thông báo tới khách hàng thông qua Amazon SES.

![57.png](/api/v1/media/be436e5e544bcd1b8527b151b0d179620b187a9161afd6ae60362d870f8a9bc3.png)