<!--
Mirrored from official marketplace documentation.
Source: https://ezyplatform.com/market/items/ezysupport/docs/mo-ta-tinh-nang-cai-dat-captcha-voi-ezysupport
API: https://ezyplatform.com/api/v1/projects/ezysupport/docs/mo-ta-tinh-nang-cai-dat-captcha-voi-ezysupport/markdown?lang=vi
Plugin: ezysupport | Fetched: 2026-11-30 | Lang: vi
Do not edit by hand — rerun target/mirror_official_docs.py to refresh.
-->

# Mô tả tính năng cài đặt captcha với EzySupport

Các form trên website như form liên hệ hay form ứng tuyển mở cho mọi khách truy cập, nên rất dễ bị bot gửi spam hàng loạt. Tính năng **Cài đặt captcha** của EzySupport giúp bạn chặn việc này: bạn chọn những API cần bảo vệ, và mỗi request gửi tới các API đó phải kèm một mã captcha hợp lệ, nếu không sẽ bị từ chối. Khách thật không phải gõ chữ hay chọn hình, việc xác minh diễn ra tự động trên trình duyệt.

#Mở trang cài đặt captcha

Trong trang quản trị, chọn **EzySupport → Cài đặt captcha**.

![Menu Cài đặt captcha trong EzySupport](/api/v1/media/098ee2ab602752a7b906374570a0e559c4564216a093ad1f5222fb498a9bf0b8.png)

![Trang cài đặt captcha](/api/v1/media/0044ea78506f806bb8f9088aed67b42ae5ab93650f21b207752bb94801e38b68.png)

1. **Dịch vụ captcha mặc định**: dịch vụ captcha đang được dùng trên website. Nếu chưa bật, ô này hiện **Captcha đã bị vô hiệu hoá**. Nút **Tắt captcha** tắt captcha cho toàn bộ các API.
2. **Dịch vụ captcha**: chọn dịch vụ để cấu hình, và nút **Đặt làm mặc định** để bắt đầu dùng dịch vụ đó trên website.
3. **Khóa site captcha** và **Khóa bí mật captcha**: khóa của dịch vụ đang chọn.
4. Cấu hình riêng của dịch vụ đang chọn, ở ảnh trên là của **Bằng chứng công việc**.
5. **Đoạn mã nhúng captcha**: đoạn mã cần thêm vào các trang có form gọi API cần captcha, kèm nút **Sao chép**.
6. **Các API cần captcha**: danh sách các API của website để bạn chọn API nào phải kèm captcha.
7. **Lưu**: lưu cấu hình của dịch vụ đang chọn và danh sách API cần captcha.

#Chọn dịch vụ captcha

EzySupport có hai dịch vụ captcha. Bạn có thể cấu hình cả hai, nhưng tại một thời điểm website chỉ dùng dịch vụ mặc định.

##Bằng chứng công việc

Với **Bằng chứng công việc**, trước khi gửi form, trình duyệt của khách tự giải một bài toán nhỏ do máy chủ đưa ra (mất khoảng vài phần giây đến vài giây). Bot muốn gửi hàng loạt request sẽ phải giải hàng loạt bài toán, nên tốn tài nguyên và chậm đi nhiều. Đây là lựa chọn đơn giản nhất vì không cần đăng ký tài khoản bên ngoài và không gửi dữ liệu của khách cho bên thứ ba.

Cách cấu hình:

1. Ở ô **Dịch vụ captcha**, chọn **Bằng chứng công việc**.
2. Để trống **Khóa site captcha** và **Khóa bí mật captcha**: khóa bí mật được tự động tạo khi bạn lưu hoặc đặt dịch vụ này làm mặc định.
3. Điều chỉnh hai ô cấu hình nếu cần:
    - **Độ khó (số lớn nhất)**: từ 1000 đến 10000000, mặc định 100000. Giá trị càng lớn thì trình duyệt giải càng lâu, bot càng tốn công, nhưng khách dùng máy yếu cũng phải chờ lâu hơn.
    - **Thời gian hiệu lực của thử thách (giây)**: từ 30 đến 3600, mặc định 300. Sau thời gian này bài toán hết hạn và trình duyệt phải lấy bài toán mới.
4. Nhấn **Lưu**, rồi nhấn **Đặt làm mặc định**.

Mỗi lời giải chỉ dùng được một lần, nên bot không thể giải một lần rồi gửi lại cùng mã nhiều lần.

##reCAPTCHA

**reCAPTCHA** dùng Google reCAPTCHA v3. Google chấm điểm mỗi lượt truy cập từ 0 (gần như chắc chắn là bot) đến 1 (gần như chắc chắn là người thật) dựa trên hành vi trên trang, khách không phải làm gì. Bạn cần có tài khoản Google và tạo khóa reCAPTCHA v3 cho tên miền website trong trang quản trị Google reCAPTCHA.

![Cấu hình reCAPTCHA](/api/v1/media/1c8e4689f61c47c3062f6fa5d24e27d58f0730c3ce96ea9b788699b20ad719b4.png)

1. Ở ô **Dịch vụ captcha**, chọn **reCAPTCHA**.
2. Nhập site key vào **Khóa site captcha** và secret key vào **Khóa bí mật captcha**, lấy từ khóa reCAPTCHA v3 bạn đã tạo. Sau khi lưu, khóa bí mật được ẩn thành `************`, giữ nguyên ô này nếu không muốn đổi khóa.
3. **Điểm tối thiểu**: từ 0 đến 1, mặc định 0.5. Request có điểm thấp hơn sẽ bị từ chối. Giảm xuống nếu khách thật bị chặn, tăng lên nếu vẫn còn spam.

Nhấn **Lưu**, rồi nhấn **Đặt làm mặc định**. Nếu bạn đặt reCAPTCHA làm mặc định khi chưa lưu đủ hai khóa, trang báo **Dịch vụ captcha này chưa được cấu hình, vui lòng lưu khóa site và khóa bí mật trước**.

#Chọn các API cần captcha

Bật dịch vụ mặc định thôi chưa đủ: captcha chỉ được kiểm tra ở những API bạn chọn trong bảng **Các API cần captcha**. Bảng liệt kê các API của website (của EzySupport và các plugin khác), nhóm theo tính năng. Các API chưa thuộc tính năng nào nằm trong nhóm **Mặc định**.

- Tích ô ở cột **Phương thức** để chọn từng API. Tích ô ở cột **Tính năng** hoặc **URI** để chọn tất cả API bên trong.
- **Chọn tất cả** và **Bỏ chọn tất cả** để chọn hoặc bỏ chọn toàn bộ bảng.
- Mặc định bảng chỉ hiện các API gửi dữ liệu (`POST`, `PUT`, `PATCH`, `DELETE`). Tích **Hiện các API GET** nếu muốn bảo vệ cả API đọc dữ liệu.

Các API của EzySupport nên bật captcha:

| API | Phương thức | Form trên website |
|---|---|---|
| `/api/v1/contact-us` | `POST` | Form liên hệ |
| `/api/v1/recruitments/{id}/apply` | `POST` | Form ứng tuyển |

Bạn chọn được tối đa 100 API. Nhấn **Lưu** sau khi chọn xong.

#Gắn captcha vào website

Trang **Liên hệ** (`/contact-us`) và trang ứng tuyển của EzySupport đã có sẵn đoạn mã captcha, bạn chỉ cần chọn API như ở phần trên. Nếu bạn tự làm form trên một trang khác, hoặc giao diện của bạn thay thế các trang có sẵn, hãy dán **Đoạn mã nhúng captcha** trước thẻ `</body>` của trang đó:

```html
<script src="/ezysupport/js/captcha.js"></script>
```

Đoạn mã này tự đọc cài đặt captcha của website, tải dịch vụ captcha đang dùng, rồi gắn mã captcha vào header `X-Captcha-Token` của mọi request `fetch` hoặc `XMLHttpRequest` (kể cả jQuery `$.ajax`) gửi tới các API đã chọn. Vì vậy bạn không phải sửa code gửi form. Khi bạn đổi dịch vụ mặc định hoặc danh sách API, các trang tự áp dụng cài đặt mới mà không cần sửa lại.

Khi mã captcha thiếu hoặc không hợp lệ, API trả về `400 Bad Request` với nội dung `{"captchaToken": "invalid"}`, và đoạn mã nhúng hiện thông báo **Xác minh chống spam thất bại, vui lòng thử lại.** để khách gửi lại. Cách gọi API và xử lý lỗi chi tiết có trong [Hướng dẫn tích hợp contact us API](/market/items/ezysupport/docs/huong-dan-tich-hop-contact-us-api).

#Tắt captcha

Nhấn **Tắt captcha** ở dòng **Dịch vụ captcha mặc định**. Website ngừng kiểm tra captcha ở mọi API ngay lập tức, nhưng cấu hình của các dịch vụ và danh sách API vẫn được giữ, nên khi cần bật lại bạn chỉ việc chọn dịch vụ và nhấn **Đặt làm mặc định**.

#Lưu ý

- Sau khi bật captcha cho một API, mọi nơi gọi API đó đều phải gửi mã captcha hợp lệ, kể cả ứng dụng di động hoặc máy chủ khác gọi trực tiếp. Nếu có client như vậy, đừng bật captcha cho API đó hoặc cập nhật client trước.
- Chỉ bật captcha cho các API mà khách gửi từ những trang đã có đoạn mã nhúng. Nếu bật cho một API được gọi từ trang chưa có đoạn mã, mọi request từ trang đó sẽ bị từ chối.
- Sau khi thay đổi cài đặt, hãy mở website ở cửa sổ ẩn danh và gửi thử form để chắc chắn khách vẫn gửi được.

Nếu gặp khó khăn, bạn có thể nhắn tin cho [Fanpage](https://www.facebook.com/youngmonkeys.org/) chính thức của Young Monkeys để được hỗ trợ.
