<!--
Mirrored from official marketplace documentation.
Source: https://ezyplatform.com/market/items/ezylogin/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-cai-dat-thuong
API: https://ezyplatform.com/api/v1/projects/ezylogin/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-cai-dat-thuong/markdown?lang=vi
Plugin: ezylogin | Fetched: 2026-11-30 | Lang: vi
Do not edit by hand — rerun target/mirror_official_docs.py to refresh.
-->

# Mô tả chi tiết tính năng quản lý Cài đặt thường

Trang **Cài đặt thường** là nơi quản trị viên cấu hình các hành vi cơ bản của EzyLogin: các đường dẫn đăng nhập, ai được đăng ký và đăng nhập, đăng nhập trên nhiều thiết bị, chống dò mật khẩu, xác thực hai lớp (2FA), đăng nhập từ dòng lệnh (CLI), thông tin bắt buộc khi đăng ký, thông tin dùng để đăng nhập và khoá ký JWT cho SSO. Tài liệu này đi lần lượt từ trên xuống dưới theo đúng bố cục của trang và giải thích ý nghĩa của từng trường.

#Truy cập trang Cài đặt thường
Trong trang quản trị, mở nhóm **EzyLogin** ở thanh menu bên trái và chọn **Cài đặt thường**.

![Menu Cài đặt thường của EzyLogin](/api/v1/media/229d36032f539911669563d34c2f934aae5ff8729c1e142f3085d20d58b733cf.png)

1. **Cài đặt thường**: mục menu mở trang cấu hình được mô tả trong tài liệu này.

Trang gồm nhiều phần, mỗi phần có nút **Lưu** riêng, nên thay đổi ở phần nào thì nhấn **Lưu** của phần đó. Riêng phần **Cài đặt thường** (phần lớn nhất) còn có thể lưu nhanh bằng tổ hợp phím **Ctrl + S** (Windows/Linux) hoặc **Command + S** (macOS), hoặc nhấn **Enter** khi đang nhập ở một ô của phần này.

#Các tác vụ chạy nền
Đầu trang là các tác vụ chạy nền mà EzyLogin dùng để giữ dữ liệu luôn chính xác. Mỗi tác vụ có nút **Dừng** để tạm dừng và **Khởi động lại** để chạy lại từ đầu, thường chỉ cần dùng khi xử lý sự cố.

![Các tác vụ chạy nền](/api/v1/media/93b301d9a452a536a75b60d3af755f00284d2893fe9644c6a62b1548b59ca247.png)

1. **Trình thu hồi phiên đăng nhập người dùng hết hạn**: tìm các access token người dùng đã hết hạn, xoá chúng và thu hồi các phiên đăng nhập tương ứng, giúp danh sách phiên đăng nhập và việc đếm số thiết bị luôn đúng.
2. **Trình đánh chỉ mục OAuth2.0 Client ID**: đánh chỉ mục từ khoá (ID, tên, client ID, mã ứng dụng) của các OAuth2.0 client ID để tìm kiếm được trong trang **Các OAuth2.0 Client ID**. Hãy khởi động lại khi kết quả tìm kiếm bị thiếu.
3. **Trình làm mới admin access token**: tự động gia hạn các admin access token đã bật tự động gia hạn và sắp hết hạn (trong vòng 15 phút), thêm đúng thời hạn admin access token đã cấu hình. Xem thêm [Mô tả chi tiết tính năng tự động gia hạn token cho admin](/market/items/ezylogin/docs/mo-ta-chi-tiet-tinh-nang-tu-dong-gia-han-token-cho-admin).

#Phần Cài đặt thường
Đây là phần chính của trang, chứa các thiết lập về quản trị viên, đường dẫn, đăng ký, đăng nhập, phiên đăng nhập và bảo mật. Tất cả các trường bên dưới được lưu cùng lúc bằng một nút **Lưu** ở cuối phần.

##Đăng nhập dành cho quản trị viên
Hai thiết lập đầu tiên áp dụng cho tài khoản quản trị viên.

![Thiết lập đăng nhập cho quản trị viên](/api/v1/media/e6937290819408606555b1c7bbe96712ef5c92ddba0c6309a4325259d6ba548b.png)

1. **Cho phép quản trị viên bật xác thực hai lớp (2FA)**: khi bật, quản trị viên có thể tự bật xác thực hai lớp cho tài khoản của mình ở trang hồ sơ. Xem [Hướng dẫn sử dụng đăng nhập 2FA cho admin](/market/items/ezylogin/docs/huong-dan-su-dung-dang-nhap-2fa-cho-admin-voi-ezylogin).
2. **Cho phép quản trị viên đăng nhập từ dòng lệnh (CLI)**: khi bật, quản trị viên có thể đăng nhập từ một công cụ dòng lệnh sau khi phê duyệt yêu cầu trên trình duyệt. Xem [Cách thức hoạt động của CLI login trong EzyLogin](/market/items/ezylogin/docs/cach-thuc-hoat-dong-cua-cli-login-trong-ezylogin).

##Các đường dẫn
Bốn đường dẫn bắt buộc (đánh dấu `*`) quyết định người dùng được chuyển tới đâu trong quá trình đăng nhập và kích hoạt tài khoản. Để trống một trường sẽ không lưu được.

![Các đường dẫn](/api/v1/media/e18e9b7a2203f13051abbbea2e86c0667673cbbd8d948fcb724d0e1302129414.png)

1. **Đường dẫn trang chủ**: trang người dùng được chuyển tới sau khi đăng nhập thành công, hoặc khi mở trang đăng ký trong lúc đã đăng nhập, ví dụ `/`.
2. **Đường dẫn đăng nhập**: trang đăng nhập người dùng được chuyển tới khi cần đăng nhập lại, ví dụ sau khi phiên đăng nhập bị đăng xuất, ví dụ `/login`.
3. **Đường dẫn đăng nhập lỗi**: trang người dùng được chuyển tới khi đăng nhập bằng nhà cung cấp OAuth2.0 (Google, Facebook, OAuth2.0 khác) hoặc SSO thất bại, ví dụ `/login-error`.
4. **Đường dẫn trang kích hoạt**: trang kích hoạt tài khoản, dùng để tạo đường dẫn kích hoạt trong email gửi cho người dùng mới đăng ký, ví dụ `account/activate`.

##Đăng ký và đăng nhập của người dùng
Nhóm thiết lập tiếp theo quyết định khách truy cập có được tạo tài khoản hay không, tài khoản mới có cần kích hoạt không và người dùng có được đăng nhập trên website hay không.

![Thiết lập đăng ký và đăng nhập](/api/v1/media/3066ada09cdbbc4c3e31a5e693c6ccf2985580e6d402fbd62dbbf78990faefc0.png)

1. **Yêu cầu kích hoạt**: khi bật, tài khoản tạo bằng form đăng ký ở trạng thái chưa kích hoạt cho đến khi người dùng mở đường dẫn kích hoạt được gửi tới email (đường dẫn này được tạo từ **Đường dẫn trang kích hoạt** ở trên). Nên bật để hạn chế tài khoản rác.
2. **Cho phép người dùng ẩn danh**: khi bật, website có thể tự động tạo tài khoản ẩn danh cho khách truy cập chưa đăng ký.
3. **Cho phép người dùng đăng ký**: khi bật, khách truy cập có thể tạo tài khoản bằng form đăng ký. Tắt đi nếu chỉ quản trị viên được tạo tài khoản.
4. **Cho phép người dùng đăng ký mở**: khi bật, khách truy cập có thể đăng ký mở: tài khoản được kích hoạt ngay, tên đăng nhập, email hoặc số điện thoại bị thiếu hoặc đã được dùng sẽ được thay bằng giá trị tự sinh.
5. **Cho phép người dùng đăng nhập**: khi tắt, người dùng không thể đăng nhập trên website và sẽ nhận lỗi không được phép. Hữu ích khi cần tạm khoá đăng nhập để bảo trì.
6. **Bắt buộc người dùng đăng nhập bằng số điện thoại**: khi bật, người dùng phải cung cấp thêm số điện thoại chính hoặc phụ khi đăng nhập, đăng nhập sẽ thất bại nếu số điện thoại không khớp với tài khoản.

##Đăng nhập đồng thời trên nhiều thiết bị
Nhóm này giới hạn số thiết bị một người dùng được đăng nhập cùng lúc. Các trường hiển thị thay đổi theo chính sách được chọn ở ô đầu tiên. Khi chọn một chính sách có giới hạn, ví dụ **chặn đăng nhập trên thiết bị mới**, trang hiển thị như sau:

![Đăng nhập đồng thời với chính sách chặn đăng nhập trên thiết bị mới](/api/v1/media/caafb1212bfc7bac5a15dc460f6b541c47b56fc219034ab2f17a1e0da7482246.png)

1. **Đăng nhập đồng thời trên nhiều thiết bị**: chọn một trong ba chính sách:
    - **Tắt**: người dùng có thể đăng nhập trên không giới hạn thiết bị.
    - **Khi đạt số thiết bị tối đa, đăng nhập trên thiết bị mới sẽ đăng xuất thiết bị đăng nhập sớm nhất**.
    - **Khi đạt số thiết bị tối đa, chặn đăng nhập trên thiết bị mới cho đến khi người dùng đăng xuất khỏi thiết bị khác**.
2. **Số thiết bị đăng nhập đồng thời tối đa**: số thiết bị một người dùng được đăng nhập cùng lúc, phải lớn hơn 0, nhập `1` để chỉ cho phép một thiết bị. Chỉ hiển thị và bắt buộc khi chính sách khác **Tắt**.
3. **Đăng xuất thiết bị khác khi đăng nhập trên thiết bị mới**: chỉ hiển thị với chính sách chặn đăng nhập trên thiết bị mới. **Cho phép** nghĩa là người dùng có thể đăng xuất các thiết bị khác ngay từ thiết bị mới để tiếp tục đăng nhập; **Không cho phép** nghĩa là người dùng phải đăng xuất trực tiếp trên thiết bị đang đăng nhập hoặc nhờ quản trị viên.
4. **Cho phép người dùng lấy socket access token**: khi bật, người dùng đã đăng nhập có thể lấy access token để kết nối tới máy chủ socket (thời gian thực). Thiết lập này luôn hiển thị, không phụ thuộc chính sách đăng nhập đồng thời.

Khi chính sách là **Tắt**, hai trường số thiết bị và đăng xuất thiết bị khác được ẩn, thay vào đó là một tuỳ chọn lưu phiên:

![Đăng nhập đồng thời khi tắt giới hạn](/api/v1/media/78161d5982481a0f9aa6d86a42cb2dba72088389f82b9de501ab89b9f825769c.png)

1. **Đăng nhập đồng thời trên nhiều thiết bị**: đang chọn **Tắt**.
2. **Luôn lưu phiên người dùng (kể cả khi tắt giới hạn đăng nhập đồng thời)**: khi bật, mọi lần đăng nhập đều được lưu vào danh sách phiên đăng nhập dù không giới hạn thiết bị, giúp người dùng và quản trị viên (ở trang **EzyLogin > Các phiên người dùng**) xem và đăng xuất các phiên này.

Chi tiết cách đếm thiết bị và trải nghiệm của người dùng với từng chính sách được mô tả trong [Hướng dẫn áp dụng các chính sách đăng nhập của EzyLogin](/market/items/ezylogin/docs/huong-dan-ap-dung-cac-chinh-sach-dang-nhap-cua-ezylogin).

##Bảo mật tài khoản người dùng
Nhóm cuối của phần này giúp chống dò mật khẩu, chặn các tên đăng nhập nhạy cảm và bật các phương thức đăng nhập an toàn hơn cho người dùng.

![Thiết lập bảo mật tài khoản người dùng](/api/v1/media/cea111cc891265185cf6d05ef0fe9562cd05bf28fbcaa51ae71e0b76228364a0.png)

1. **Các tên đăng nhập không hợp lệ**: các tên đăng nhập không được phép dùng khi đăng ký, phân tách bằng dấu phẩy, ví dụ `admin, root, support`. Dùng để tránh người dùng đặt tên dễ gây nhầm lẫn với quản trị viên hoặc trùng với tên hệ thống.
2. **Số lần đăng nhập sai tối đa**: số lần nhập sai mật khẩu cho phép trước khi tài khoản bị tạm chặn đăng nhập. Để trống hoặc nhập `0` thì không giới hạn. Khi đã nhập trường này thì bắt buộc nhập cả **Thời gian chặn đăng nhập**.
3. **Thời gian chặn đăng nhập**: thời gian (tính bằng phút) tài khoản bị chặn đăng nhập sau khi đạt số lần đăng nhập sai tối đa. Ví dụ trong ảnh: sai 5 lần thì bị chặn 15 phút, hết thời gian chặn người dùng có thể thử lại.
4. **Cho phép người dùng bật xác thực hai lớp (2FA)**: khi bật, người dùng có thể tự bật xác thực hai lớp cho tài khoản của mình. Xem [Hướng dẫn sử dụng đăng nhập 2FA cho người dùng](/market/items/ezylogin/docs/huong-dan-su-dung-dang-nhap-2fa-cho-nguoi-dung-voi-ezylogin).
5. **Cho phép người dùng đăng nhập từ dòng lệnh (CLI)**: khi bật, người dùng có thể đăng nhập từ công cụ dòng lệnh sau khi phê duyệt yêu cầu trên trình duyệt. Xem [Hướng dẫn truy cập EzyPlatform qua CLI](/market/items/ezylogin/docs/huong-dan-truy-cap-ezyplatform-qua-cli).
6. **Lưu**: lưu toàn bộ phần **Cài đặt thường**. Nếu có trường không hợp lệ, trang báo lỗi ngay bên cạnh trường đó và không lưu.

#Cài đặt OAuth2.0
Phần này cấu hình danh sách phạm vi (scope) dùng cho tính năng OAuth2.0 Client ID, khi EzyPlatform đóng vai trò máy chủ OAuth2.0 cho các ứng dụng khác.

![Cài đặt OAuth2.0](/api/v1/media/9221305f227c64bb2a2d4fa3e4eb0af53f53d7bd8effe0126244db787feb3ca5.png)

1. **Các phạm vi**: các phạm vi có thể chọn khi tạo hoặc sửa OAuth2.0 client ID, phân tách bằng dấu phẩy, ví dụ `phone, openid, profile, roles, email, username`. Xem [Mô tả chi tiết tính năng quản lý các OAuth2.0 Client ID](/market/items/ezylogin/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-cac-oauth20-client-id).

#Thông tin đăng ký
Phần này chọn các thông tin người dùng bắt buộc phải nhập trên form đăng ký. Mật khẩu luôn bắt buộc nên không có trong danh sách.

![Thông tin đăng ký](/api/v1/media/cc32ca23e44ba115dca8b934a58e69381d8bd7e38f0d86bc3d1aef1dbee1e5b1.png)

1. Tick chọn các thông tin bắt buộc: **Tên đăng nhập**, **Email**, **Số điện thoại**, **Tên hiển thị**, rồi nhấn **Lưu** của phần này. Ví dụ, nếu bật **Yêu cầu kích hoạt** thì nên bắt buộc **Email** để người dùng nhận được đường dẫn kích hoạt.

#Cho phép đăng nhập bằng
Phần này chọn các thông tin người dùng có thể dùng làm tên đăng nhập cùng với mật khẩu.

![Cho phép đăng nhập bằng](/api/v1/media/222f540cfab048a507943672d8717be753878c6ff7c550cd33e934cf87b43757.png)

1. Tick chọn các thông tin được phép: **Tên đăng nhập**, **Email**, **Số điện thoại**, rồi nhấn **Lưu** của phần này. Ví dụ trong ảnh, người dùng đăng nhập được bằng tên đăng nhập hoặc email nhưng không đăng nhập được bằng số điện thoại. Nên đồng bộ với phần **Thông tin đăng ký**: chỉ cho phép đăng nhập bằng những thông tin mà người dùng chắc chắn đã nhập khi đăng ký.

#JWT
Phần cuối cấu hình khoá dùng để ký token khi EzyPlatform đóng vai trò nhà cung cấp SSO (OpenID Connect).

![Cài đặt JWT](/api/v1/media/b05cbb86f20411eeb52c298f5bc4b7e6569d06dc70285ea3b55f2f2463ab1e80.png)

1. **JWT Private Key**: khoá bí mật RSA dùng để ký ID token của SSO. Khoá đã lưu được hiển thị dạng `************` để không lộ ra ngoài. Xem [Cách thức hoạt động của SSO trong EzyLogin](/market/items/ezylogin/docs/cach-thuc-hoat-dong-cua-sso-trong-ezylogin).
2. **Ngẫu nhiên**: tạo một khoá mới và điền vào ô **JWT Private Key**, cần nhấn **Lưu** để áp dụng. Sau khi lưu khoá mới, các ID token đã ký bằng khoá cũ sẽ không còn hợp lệ, nên chỉ đổi khoá khi thật sự cần (ví dụ khi nghi ngờ khoá bị lộ).

#Gợi ý cấu hình
Một vài cấu hình thường gặp, kết hợp các thiết lập ở trên:

- **Website cộng đồng, nội dung miễn phí**: bật **Cho phép người dùng đăng ký** và **Yêu cầu kích hoạt**, bắt buộc **Email** trong **Thông tin đăng ký**, cho phép đăng nhập bằng **Tên đăng nhập** và **Email**, đặt **Số lần đăng nhập sai tối đa** khoảng 5 và **Thời gian chặn đăng nhập** khoảng 15 phút.
- **Khoá học trả phí, nội dung bản quyền**: như trên, thêm chính sách chặn đăng nhập trên thiết bị mới với **Số thiết bị đăng nhập đồng thời tối đa** là 1 hoặc 2 để hạn chế chia sẻ tài khoản.
- **Hệ thống nội bộ**: tắt **Cho phép người dùng đăng ký** để chỉ quản trị viên tạo tài khoản, bật **Cho phép người dùng bật xác thực hai lớp (2FA)** và **Cho phép quản trị viên bật xác thực hai lớp (2FA)**.
- **Bảo trì hệ thống**: tạm tắt **Cho phép người dùng đăng nhập**, bật lại sau khi bảo trì xong.
