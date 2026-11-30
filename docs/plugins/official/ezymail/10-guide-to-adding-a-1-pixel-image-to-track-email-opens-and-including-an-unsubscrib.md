<!--
Mirrored from official marketplace documentation.
Source: https://ezyplatform.com/market/items/ezymail/docs/	guide-to-adding-a-1-pixel-image-to-track-email-opens-and-including-an-unsubscribe-option-for-users
API: https://ezyplatform.com/api/v1/projects/ezymail/docs/%09guide-to-adding-a-1-pixel-image-to-track-email-opens-and-including-an-unsubscribe-option-for-users/markdown?lang=vi
Plugin: ezymail | Fetched: 2026-11-30 | Lang: vi
Do not edit by hand — rerun target/mirror_official_docs.py to refresh.
-->

# Hướng dẫn thêm ảnh 1 pixel để xác nhận người dùng đã đọc mail và bổ sung đoạn mã cho phép người dùng bỏ đăng ký mail

Thêm ảnh 1 pixel để xác nhận người dùng đã đọc mail và bổ sung đoạn mã cho phép người dùng hủy đăng ký nhận mail là hai việc rất nên có trong email marketing. Ảnh 1 pixel giúp hệ thống ghi nhận rằng email đã được mở, còn link unsubscribe giúp người nhận chủ động dừng nhận các email cùng loại trong tương lai. Với hệ thống hiện tại, phần lớn công việc chỉ là chèn đúng HTML vào template mail.

# Vì sao cần 2 thành phần này

Ảnh 1 pixel là một ảnh cực nhỏ, gần như không nhìn thấy. Khi ứng dụng email tải ảnh này, hệ thống có thể ghi nhận rằng email đã được mở. Đây là cách phổ biến để theo dõi tỷ lệ mở mail.

Link unsubscribe giúp người nhận bấm vào để hủy nhận email. Khi người dùng thực hiện thao tác này, hệ thống sẽ lưu thông tin unsubscribe và bỏ qua địa chỉ đó ở các lần gửi sau đối với đúng nhóm mail tương ứng.

# Hệ thống hiện hỗ trợ sẵn gì

Hiện tại hệ thống đã có sẵn 2 URL để dùng trong nội dung email:

- URL ghi nhận mở mail: `/ezymail/api/v1/mail/read?contentId=...`
- URL hủy đăng ký: `/ezymail/api/v1/mail/unsubscribe?contentId=...`

Trong đó `contentId` là mã định danh của từng email. Khi email được gửi theo luồng template, hệ thống sẽ tự sinh biến này để bạn chèn vào HTML.

# Cách thêm ảnh 1 pixel để xác nhận đã đọc mail

Bạn chèn đoạn mã sau gần cuối phần nội dung email, thường là trước thẻ đóng `</body>`:

```html
<img
  src="https://your-domain.com/ezymail/api/v1/mail/read?contentId=\${contentId}"
  width="1"
  height="1"
  alt=""
  style="display:block;width:1px;height:1px;border:0;opacity:0;"
/>
```

Ý nghĩa của đoạn này rất đơn giản:

- `src` là đường dẫn để hệ thống ghi nhận mở mail.
- `\${contentId}` là biến hệ thống dùng để xác định đúng email nào đã được mở.
- `width="1"` và `height="1"` giúp ảnh chỉ có kích thước 1 pixel.
- `opacity:0` khiến ảnh gần như không nhìn thấy.

# Cách thêm link unsubscribe

Bạn nên đặt link unsubscribe ở phần chân mail để người nhận dễ tìm thấy. Có thể dùng đoạn sau:

```html
<p style="font-size:12px;line-height:18px;color:#666;">
  Nếu bạn không muốn nhận email này nữa,
  <a href="https://your-domain.com/ezymail/api/v1/mail/unsubscribe?contentId=\${contentId}">
    bấm vào đây để hủy đăng ký
  </a>.
</p>
```

Khi người nhận bấm vào link này, hệ thống sẽ ghi nhận email đó đã unsubscribe. Những lần gửi sau, hệ thống sẽ kiểm tra danh sách này trước khi gửi.

# Ví dụ mail HTML hoàn chỉnh

Dưới đây là một mẫu email hoàn chỉnh bằng tiếng Việt có dấu, đã bao gồm cả ảnh 1 pixel và link hủy đăng ký:

```html
<!doctype html>
<html lang="vi">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Khuyến mãi đặc biệt</title>
</head>
<body style="margin:0;padding:0;background-color:#f4f6f8;font-family:Arial,sans-serif;color:#222222;">
  <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="background-color:#f4f6f8;margin:0;padding:0;">
    <tr>
      <td align="center" style="padding:32px 16px;">
        <table role="presentation" width="600" cellpadding="0" cellspacing="0" border="0" style="width:600px;max-width:100%;background-color:#ffffff;border-radius:8px;overflow:hidden;">

          <tr>
            <td style="background-color:#0b57d0;padding:24px 32px;text-align:center;">
              <h1 style="margin:0;font-size:28px;line-height:36px;color:#ffffff;">
                Ưu đãi dành riêng cho bạn
              </h1>
            </td>
          </tr>

          <tr>
            <td style="padding:32px;">
              <p style="margin:0 0 16px 0;font-size:16px;line-height:24px;">
                Xin chào,
              </p>

              <p style="margin:0 0 16px 0;font-size:16px;line-height:24px;">
                Cảm ơn bạn đã quan tâm đến sản phẩm của chúng tôi. Trong tuần này, bạn sẽ nhận được
                ưu đãi giảm <strong>20%</strong> cho gói dịch vụ đăng ký mới.
              </p>

              <p style="margin:0 0 24px 0;font-size:16px;line-height:24px;">
                Ưu đãi có hiệu lực đến hết <strong>31/12/2026</strong>. Bấm nút bên dưới để xem chi tiết.
              </p>

              <table role="presentation" cellpadding="0" cellspacing="0" border="0" style="margin:0 0 24px 0;">
                <tr>
                  <td align="center" style="background-color:#0b57d0;border-radius:4px;">
                    <a
                      href="https://your-domain.com/khuyen-mai"
                      style="display:inline-block;padding:14px 24px;font-size:16px;line-height:20px;color:#ffffff;text-decoration:none;font-weight:bold;"
                    >
                      Xem ưu đãi ngay
                    </a>
                  </td>
                </tr>
              </table>

              <p style="margin:0 0 16px 0;font-size:14px;line-height:22px;color:#555555;">
                Nếu bạn cần hỗ trợ, chỉ cần trả lời email này hoặc liên hệ đội ngũ chăm sóc khách hàng.
              </p>
            </td>
          </tr>

          <tr>
            <td style="padding:24px 32px;background-color:#f8f9fb;border-top:1px solid #e5e7eb;">
              <p style="margin:0 0 8px 0;font-size:12px;line-height:18px;color:#666666;text-align:center;">
                Bạn nhận email này vì đã đăng ký nhận thông tin từ chúng tôi.
              </p>
              <p style="margin:0;font-size:12px;line-height:18px;color:#666666;text-align:center;">
                Nếu không muốn nhận email nữa,
                <a
                  href="https://your-domain.com/ezymail/api/v1/mail/unsubscribe?contentId=\${contentId}"
                  style="color:#0b57d0;text-decoration:underline;"
                >
                  bấm vào đây để hủy đăng ký
                </a>.
              </p>
            </td>
          </tr>

        </table>

        <img
          src="https://your-domain.com/ezymail/api/v1/mail/read?contentId=\${contentId}"
          width="1"
          height="1"
          alt=""
          style="display:block;width:1px;height:1px;border:0;opacity:0;"
        />
      </td>
    </tr>
  </table>
</body>
</html>
```

# Những chỗ cần thay trước khi sử dụng

Khi áp dụng vào chiến dịch thực tế, bạn chỉ cần chỉnh lại các phần sau:

- `https://your-domain.com` thành domain thật của hệ thống gửi mail
- tiêu đề email
- nội dung khuyến mãi hoặc nội dung chăm sóc khách hàng
- link nút CTA như `https://your-domain.com/khuyen-mai`

Riêng `\${contentId}` thì phải giữ nguyên ở cả 2 chỗ:

- trong ảnh 1 pixel để tracking mở mail
- trong link unsubscribe để hệ thống biết đúng email nào đang yêu cầu hủy đăng ký

# Các biến có thể dùng trong template

Theo cách hệ thống hiện hoạt động, khi email được gửi theo luồng template, sẽ có ít nhất các biến hữu ích sau:

- `\${contentId}`: mã định danh email để tracking và unsubscribe
- `\${toEmail}`: email người nhận

Trong bài toán này, biến quan trọng nhất là `\${contentId}`.

# Một số lưu ý khi dùng trong thực tế

Tracking mở mail không phải lúc nào cũng chính xác tuyệt đối. Nếu người nhận chặn tải ảnh, hệ thống có thể không ghi nhận được dù họ đã đọc mail. Vì vậy số liệu open rate nên được hiểu là số liệu tham khảo gần đúng.

Với unsubscribe, hệ thống hiện xử lý tốt nhất khi một email chỉ gửi cho một người nhận. Nếu gửi chung nhiều người trong cùng một email, việc unsubscribe sẽ không còn đáng tin cậy cho từng cá nhân. Vì vậy, với email marketing, nên gửi mỗi người một email riêng.

Ngoài ra, nếu bạn đang dùng đúng luồng template thì `\${contentId}` đã được hệ thống chuẩn bị sẵn. Còn nếu đội marketing soạn HTML thủ công ở một luồng không dùng template, có thể cần đội kỹ thuật hỗ trợ thêm để biến này xuất hiện trong nội dung mail.

# Checklist trước khi bấm gửi

- Dùng URL đầy đủ với đúng domain thật
- Giữ nguyên `\${contentId}` trong ảnh 1 pixel và link unsubscribe
- Đặt link hủy đăng ký ở cuối email
- Đặt ảnh 1 pixel ở cuối nội dung
- Ưu tiên gửi mỗi email cho một người nhận
- Test trước bằng cách gửi thử cho email nội bộ