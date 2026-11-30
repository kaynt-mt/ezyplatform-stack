<!--
Mirrored from official marketplace documentation.
Source: https://ezyplatform.com/market/items/ezysupport/docs/huong-dan-tich-hop-contact-us-api
API: https://ezyplatform.com/api/v1/projects/ezysupport/docs/huong-dan-tich-hop-contact-us-api/markdown?lang=vi
Plugin: ezysupport | Fetched: 2026-11-30 | Lang: vi
Do not edit by hand — rerun target/mirror_official_docs.py to refresh.
-->

# Hướng dẫn tích hợp contact us API

Contact Us API cho phép website hoặc ứng dụng gửi thông tin liên hệ của khách hàng vào hệ thống hỗ trợ. Sau khi request hợp lệ, hệ thống lưu nội dung liên hệ như một tin nhắn nội bộ, lưu thêm các trường bổ sung được cho phép, rồi gửi email thông báo tới danh sách email hỗ trợ đã cấu hình. Bài viết này hướng dẫn cách bật API, gọi API, cho phép gửi thêm các trường bổ sung, bảo vệ API bằng captcha và tự động tạo người dùng từ các liên hệ để phục vụ chăm sóc khách hàng (CRM).

#Bật Contact Us API

API chỉ hoạt động khi tính năng liên hệ được bật. Trong trang quản trị, chọn **EzySupport → Cài đặt**.

![Menu Cài đặt trong EzySupport](/api/v1/media/bd59197e46cc7ef356a1a29ff6094c11fd7418faf92494c9544d34ef43b74b86.png)

Kéo xuống phần cài đặt liên hệ:

![Cài đặt liên hệ cho Contact Us API](/api/v1/media/6509862df479cea05e31c0c38bffe2a7fa6f8437114ce7a90db6d0d2bbba974b.png)

1. **Cho phép liên hệ**: tích để bật API. Khi bỏ tích, API trả về `404 Not Found`.
2. **Cho phép email phản hồi liên hệ**: tích nếu muốn tự động gửi email cảm ơn tới người gửi sau khi gửi liên hệ thành công.
3. **Các email hỗ trợ**: các email nhận thông báo khi có liên hệ mới, cách nhau bởi dấu phẩy. Nếu để trống, tin nhắn vẫn được lưu nhưng không có email thông báo nào được gửi đi.
4. **Các metadata key liên hệ được chấp thuận**: các trường bổ sung mà client được phép gửi kèm, xem phần **Gửi thêm các trường bổ sung** bên dưới.

Sau khi chỉnh, nhấn nút **Lưu** ở cuối form. Các mục khác trên trang được mô tả trong [Mô tả chi tiết tính năng quản lý cài đặt](/market/items/ezysupport/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-cai-dat-Mjk2).

Nội dung các email được lấy từ hai mẫu trong **EzySupport → Các mẫu**, bạn có thể sửa tiêu đề và nội dung theo ý muốn:

| Tên mẫu | Dùng cho | Tiêu đề mặc định |
|---|---|---|
| `contact_us_notification` | Email thông báo gửi tới các email hỗ trợ | `[Contact Us] ${subject}` |
| `thanks_for_contacting_us` | Email cảm ơn gửi tới người liên hệ | `Thank you for contacting us` |

#Gọi API

Phần này mô tả endpoint, dữ liệu cần gửi và các mã trả về để bạn tích hợp vào form liên hệ của website hoặc ứng dụng.

##Endpoint

```http
POST /api/v1/contact-us
```

| Mã trả về | Ý nghĩa |
|---|---|
| `204 No Content` | Gửi thành công |
| `400 Bad Request` | Dữ liệu không hợp lệ hoặc captcha không hợp lệ, kèm danh sách field lỗi |
| `404 Not Found` | Tính năng liên hệ đang bị tắt |

##Request Body

API nhận các field sau:

| Field | Bắt buộc | Mô tả |
|---|---:|---|
| `contactUsYourName` | Có | Tên người gửi, tối đa 120 ký tự |
| `contactUsYourEmail` | Có | Email người gửi, phải đúng định dạng email |
| `contactUsYourPhoneNumber` | Không | Số điện thoại, nếu truyền lên phải đúng định dạng số điện thoại |
| `contactUsSubject` | Có | Chủ đề liên hệ, tối đa 300 ký tự |
| `contactUsMessage` | Có | Nội dung liên hệ, tối đa 6000 ký tự |

Ví dụ request dạng JSON:

```bash
curl -X POST https://example.com/api/v1/contact-us \
  -H "Content-Type: application/json" \
  -d '{
    "contactUsYourName": "Nguyen Van A",
    "contactUsYourEmail": "a@example.com",
    "contactUsYourPhoneNumber": "+84901234567",
    "contactUsSubject": "Can tu van san pham",
    "contactUsMessage": "Toi muon duoc tu van them ve dich vu."
  }'
```

Ví dụ gửi từ một form HTML trên website:

```html
<form id="contactUsForm">
  <input name="contactUsYourName" />
  <input name="contactUsYourEmail" />
  <input name="contactUsYourPhoneNumber" />
  <input name="contactUsSubject" />
  <textarea name="contactUsMessage"></textarea>
  <button type="submit">Gửi</button>
</form>

<script>
  document.getElementById('contactUsForm').addEventListener('submit', function (e) {
    e.preventDefault();
    var data = Object.fromEntries(new FormData(e.target));
    fetch('/api/v1/contact-us', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data)
    }).then(function (response) {
      if (response.status === 204) {
        e.target.reset();
      }
    });
  });
</script>
```

##Validate dữ liệu

API kiểm tra các điều kiện sau:

| Field | Điều kiện lỗi |
|---|---|
| `contactUsYourName` | Rỗng hoặc dài hơn 120 ký tự |
| `contactUsYourEmail` | Rỗng hoặc không đúng định dạng email |
| `contactUsYourPhoneNumber` | Không rỗng nhưng không đúng định dạng số điện thoại |
| `contactUsSubject` | Rỗng, dài hơn 300 ký tự, hoặc chứa thẻ `<script>` |
| `contactUsMessage` | Rỗng, dài hơn 6000 ký tự, chứa thẻ `<script>` hoặc `<iframe>`, hoặc HTML không hợp lệ |

Ví dụ response lỗi:

```json
{
  "contactUsYourEmail": "invalid",
  "contactUsMessage": "required"
}
```

| Mã lỗi | Ý nghĩa |
|---|---|
| `required` | Field bắt buộc đang rỗng |
| `invalid` | Giá trị không hợp lệ |
| `overLength` | Giá trị vượt quá độ dài cho phép |

##Người dùng đã đăng nhập

Client không cần tự gửi `userId` trong body. Nếu request đến từ người dùng đã đăng nhập trên website, tin nhắn được gắn luôn với người dùng đó. Nếu không, tin nhắn được lưu theo email người gửi, và có thể được gắn với người dùng sau bằng **Trình tạo người dùng từ liên hệ** (xem phần **Tạo người dùng từ liên hệ để phục vụ CRM**).

#Gửi thêm các trường bổ sung

Ngoài các field mặc định, form liên hệ thường cần gửi thêm thông tin như nguồn truy cập, chiến dịch quảng cáo hay mã sản phẩm khách quan tâm. Để tránh việc client gửi dữ liệu tùy ý vào hệ thống, chỉ những trường bạn đã khai báo mới được lưu.

1. Vào **EzySupport → Cài đặt**, nhập tên các trường vào ô **Các metadata key liên hệ được chấp thuận** (mục 4 ở ảnh trong phần **Bật Contact Us API**), cách nhau bởi dấu phẩy, ví dụ `utmSource,campaign,productCode`.
2. Nhấn **Lưu**.
3. Gửi các trường này cùng cấp với các field mặc định trong body:

```json
{
  "contactUsYourName": "Nguyen Van A",
  "contactUsYourEmail": "a@example.com",
  "contactUsSubject": "Can tu van",
  "contactUsMessage": "Toi can tu van goi dich vu.",
  "utmSource": "google",
  "campaign": "black-friday",
  "productCode": "PRO-001"
}
```

Với form HTML, chỉ cần thêm input có `name` trùng tên trường, ví dụ một input ẩn `<input type="hidden" name="productCode" value="PRO-001" />`.

Tên trường phân biệt chữ hoa, chữ thường. Các trường không có trong danh sách sẽ bị bỏ qua mà không báo lỗi, vì vậy nếu không thấy dữ liệu được lưu, hãy kiểm tra lại tên trường trong cài đặt. Các trường hợp lệ được lưu kèm tin nhắn và cũng được truyền vào mẫu email `contact_us_notification` dưới tên `metadata`.

#Bảo vệ API bằng captcha

Contact Us API mở cho mọi khách truy cập nên dễ bị bot gửi spam. Bạn có thể yêu cầu mỗi request phải kèm một mã captcha hợp lệ, request không có mã hoặc mã sai sẽ bị từ chối. Phần dưới đây tóm tắt các bước dành cho Contact Us API, mô tả đầy đủ về các dịch vụ captcha và cách chọn API có trong [Mô tả tính năng cài đặt captcha với EzySupport](/market/items/ezysupport/docs/mo-ta-tinh-nang-cai-dat-captcha-voi-ezysupport).

##Cấu hình captcha

Trong trang quản trị, chọn **EzySupport → Cài đặt captcha**.

![Menu Cài đặt captcha trong EzySupport](/api/v1/media/098ee2ab602752a7b906374570a0e559c4564216a093ad1f5222fb498a9bf0b8.png)

![Trang cài đặt captcha](/api/v1/media/0044ea78506f806bb8f9088aed67b42ae5ab93650f21b207752bb94801e38b68.png)

1. **Dịch vụ captcha mặc định**: dịch vụ captcha đang được dùng trên website. Nhấn **Tắt captcha** để tắt captcha cho toàn bộ các API.
2. **Dịch vụ captcha**: chọn dịch vụ để cấu hình, rồi nhấn **Đặt làm mặc định** để bắt đầu dùng dịch vụ đó. Có hai dịch vụ:
    - **Bằng chứng công việc**: trình duyệt của khách phải giải một bài toán nhỏ trước khi gửi, khách không phải thao tác gì. Không cần đăng ký tài khoản bên ngoài, khóa bí mật được tự động tạo.
    - **reCAPTCHA**: dùng Google reCAPTCHA v3. Bạn cần tạo khóa reCAPTCHA v3 trong trang quản trị Google reCAPTCHA.
3. **Khóa site captcha** và **Khóa bí mật captcha**: với reCAPTCHA, nhập site key và secret key lấy từ Google. Với **Bằng chứng công việc**, có thể để trống. Giữ nguyên `************` nếu không muốn đổi khóa bí mật.
4. Cấu hình riêng của từng dịch vụ:
    - Với **Bằng chứng công việc**: **Độ khó (số lớn nhất)**, giá trị càng lớn thì trình duyệt giải càng lâu, mặc định 100000; **Thời gian hiệu lực của thử thách (giây)**, mặc định 300.
    - Với **reCAPTCHA**: **Điểm tối thiểu**, request có điểm thấp hơn sẽ bị từ chối, mặc định 0.5. Giảm xuống nếu khách thật bị chặn, tăng lên nếu vẫn còn spam.
5. **Đoạn mã nhúng captcha**: đoạn mã cần thêm vào các trang có form gọi API, nhấn **Sao chép** để sao chép.
6. **Các API cần captcha**: tích dòng `/api/v1/contact-us` với phương thức `POST`. Contact Us API nằm trong nhóm **Mặc định**.
7. **Lưu**: lưu cấu hình.

##Tích hợp captcha vào website

Trang liên hệ có sẵn của EzySupport đã tự gắn captcha. Nếu bạn tự làm form liên hệ trên một trang khác, hãy dán đoạn mã nhúng trước thẻ `</body>` của trang đó:

```html
<script src="/ezysupport/js/captcha.js"></script>
```

Đoạn mã này tự lấy mã captcha và gắn vào header `X-Captcha-Token` cho mọi request `fetch` hoặc `XMLHttpRequest` (bao gồm cả jQuery `$.ajax`) gửi tới các API đã chọn ở mục 6, vì vậy bạn không phải sửa code gọi API như ví dụ ở phần **Request Body**.

Khi captcha không hợp lệ hoặc thiếu, API trả về `400 Bad Request`:

```json
{
  "captchaToken": "invalid"
}
```

Đoạn mã nhúng sẽ tự hiện thông báo xác minh captcha thất bại để người dùng thử lại. Lưu ý: khi đã bật captcha cho Contact Us API, các client không chạy trên trình duyệt (ví dụ ứng dụng di động hoặc máy chủ gọi trực tiếp) cũng phải gửi header `X-Captcha-Token` hợp lệ, nếu không request sẽ bị từ chối.

#Tạo người dùng từ liên hệ để phục vụ CRM

Mỗi liên hệ gửi từ khách chưa đăng nhập chỉ được lưu theo email người gửi. Để quản lý những khách này như khách hàng trong danh sách người dùng và các công cụ CRM, EzySupport có tác vụ chạy nền **Trình tạo người dùng từ liên hệ**. Tác vụ này mặc định không chạy, bạn cần bật nó một lần.

![Trình tạo người dùng từ liên hệ](/api/v1/media/8fa3a7283b43c4fa8604b41a66d69bba1954f74e599e7de69cf30183f8c4a53b.png)

1. Trong **EzySupport → Cài đặt**, ở dòng **Trình tạo người dùng từ liên hệ**:
    - Nếu thấy nút **Bắt đầu**, nhấn để bật tác vụ rồi xác nhận.
    - Nếu thấy nút **Dừng** và **Khởi động lại** như trong ảnh, tác vụ đang chạy. Nhấn **Dừng** để tạm dừng, nhấn **Khởi động lại** nếu tác vụ có vẻ không xử lý các liên hệ mới.

Khi chạy, tác vụ lần lượt xử lý cả các liên hệ cũ lẫn liên hệ mới từ form liên hệ, form ứng tuyển và form đăng ký tư vấn được gửi khi khách chưa đăng nhập. Với mỗi liên hệ có email hợp lệ:

- Nếu đã có người dùng trùng email (hoặc trùng số điện thoại), tin nhắn được gắn với người dùng đó.
- Nếu chưa có, hệ thống tạo người dùng mới không có vai trò, với email, số điện thoại (nếu có) và tên hiển thị dạng `[Contact us]Tên người gửi`, rồi gắn tin nhắn với người dùng này.

Người dùng được tạo theo cách này không có vai trò nên không có quyền gì trong trang quản trị. Nếu hệ thống của bạn chạy nhiều máy chủ, tác vụ chỉ chạy trên máy chủ chính.

#Luồng xử lý

Sơ đồ dưới đây tóm tắt những gì xảy ra từ lúc client gửi request tới lúc supporter nhận được email.

```mermaid
sequenceDiagram
    participant Client as Website/App
    participant API as Contact Us API
    participant Config as Cấu hình hệ thống
    participant MailStore as Kho tin nhắn
    participant Email as Dịch vụ gửi email
    participant Supporter as Supporter
    participant Appender as Trình tạo người dùng từ liên hệ

    Client->>API: POST /api/v1/contact-us (kèm X-Captcha-Token nếu bật captcha)
    alt Captcha bật cho API và mã không hợp lệ
        API-->>Client: 400 {"captchaToken": "invalid"}
    else
        API->>Config: Kiểm tra Contact Us có bật không
        alt Tính năng bị tắt
            API-->>Client: 404 Not Found
        else Dữ liệu không hợp lệ
            API-->>Client: 400 Bad Request
        else Dữ liệu hợp lệ
            API->>Config: Lấy danh sách metadata key được chấp thuận
            API->>MailStore: Lưu tin nhắn, số điện thoại và metadata hợp lệ
            API->>Email: Gửi email thông báo và email cảm ơn (nếu bật)
            Email-->>Supporter: Email "[Contact Us] ..."
            API-->>Client: 204 No Content
        end
    end
    Appender->>MailStore: Định kỳ tìm liên hệ chưa gắn người dùng
    Appender->>MailStore: Tạo hoặc tìm người dùng theo email, gắn tin nhắn
```

#Kết quả sau khi gửi

Sau khi gửi thành công:

- Tin nhắn liên hệ được lưu vào hệ thống, với email và tên người gửi.
- Số điện thoại và các trường bổ sung hợp lệ được lưu kèm tin nhắn.
- Hệ thống gửi email thông báo tới các email hỗ trợ theo mẫu `contact_us_notification`.
- Nếu bật **Cho phép email phản hồi liên hệ**, hệ thống gửi thêm email cảm ơn tới người gửi theo mẫu `thanks_for_contacting_us`.
- Nếu **Trình tạo người dùng từ liên hệ** đang chạy, tin nhắn của khách chưa đăng nhập sẽ được gắn với một người dùng ở lượt chạy tiếp theo của tác vụ.
- Admin có thể xem, tìm kiếm, lọc, đánh dấu spam hoặc xóa tin nhắn trong **EzySupport → Liên hệ**, xem [Mô tả chi tiết tính năng quản lý liên hệ](/market/items/ezysupport/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-lien-he).

#Lưu ý tích hợp

- Không nên gửi dữ liệu nhạy cảm qua các trường bổ sung nếu không thật sự cần thiết.
- Hãy khai báo các trường bổ sung trong cài đặt trước, sau đó mới gửi từ client.
- Khi bật captcha cho API, nhớ thêm đoạn mã nhúng vào mọi trang có form gọi API, và thử gửi form ở cửa sổ ẩn danh để kiểm tra.

Client nên xử lý riêng các trạng thái:

- `204`: gửi thành công, reset form hoặc hiển thị thông báo thành công.
- `400` có `captchaToken`: xác minh captcha thất bại, cho phép người dùng gửi lại.
- `400` có các field khác: hiển thị lỗi theo từng field.
- `404`: tính năng liên hệ chưa bật hoặc không khả dụng.
- `5xx`: lỗi hệ thống, nên cho phép người dùng thử lại sau.
