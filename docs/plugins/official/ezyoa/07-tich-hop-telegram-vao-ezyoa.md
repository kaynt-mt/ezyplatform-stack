<!--
Mirrored from official marketplace documentation.
Source: https://ezyplatform.com/market/items/ezyoa/docs/tich-hop-telegram-vao-ezyoa
API: https://ezyplatform.com/api/v1/projects/ezyoa/docs/tich-hop-telegram-vao-ezyoa/markdown?lang=vi
Plugin: ezyoa | Fetched: 2026-11-30 | Lang: vi
Do not edit by hand — rerun target/mirror_official_docs.py to refresh.
-->

# Tích hợp Telegram vào EzyOA

Tài liệu dưới đây hướng dẫn tạo Telegram Bot, khai báo bot trong EzyOA, đăng ký webhook và kiểm tra luồng gửi/nhận tin nhắn.

# Tổng quan

Luồng tích hợp hoạt động như sau:

```text
Người dùng gửi tin nhắn
        |
        v
Telegram Bot API
        |
        | HTTPS POST webhook
        v
EzyOA
        |
        | Xử lý hội thoại / phản hồi
        v
Telegram Bot API
        |
        v
Người dùng nhận tin nhắn
```

EzyOA sử dụng:

- **Bot Token** để gửi tin nhắn và truy vấn thông tin chat qua Telegram Bot API.
- **Webhook Secret Token** để xác thực request webhook gửi từ Telegram.
- **Webhook URL** để nhận tin nhắn và sự kiện thay đổi trạng thái của bot.

Telegram chỉ cho phép một webhook hoạt động trên mỗi bot. Khi webhook đã được thiết lập, bot không thể đồng thời nhận update bằng `getUpdates`. Xem thêm tại [Telegram Bot API](https://core.telegram.org/bots/api).

# Chuẩn bị

Bạn cần có:

- Một hệ thống EzyOA đang hoạt động.
- Domain công khai có HTTPS hợp lệ.
- Quyền truy cập trang quản trị EzyOA.
- Tài khoản Telegram để tạo bot.
- `web url` của EzyOA đã được cấu hình đúng theo domain công khai.

Ví dụ:

```text
https://oa.example.com
```

Telegram Cloud Bot API yêu cầu webhook sử dụng HTTPS và hỗ trợ các cổng `443`, `80`, `88` hoặc `8443`. Không nên sử dụng `localhost` làm webhook.

# Tạo Telegram Bot

![tich-hop-telegram-vao-ezyoa-1.jpg](/api/v1/media/746bf568f989d918746e8f6e47afe396ee5c9672c02e3289d2a317361b6344f2.jpg)

Mở cuộc trò chuyện với [@BotFather](https://t.me/BotFather) trên Telegram.

Gửi lệnh:

```text
/newbot
```

BotFather sẽ yêu cầu:

1. Nhập tên hiển thị của bot.
2. Nhập username cho bot.
3. Username thường phải kết thúc bằng `bot`, ví dụ:

```text
ezyoa_support_bot
```

Sau khi tạo thành công, BotFather trả về Bot Token có dạng:

```text
123456789:AAExampleTelegramBotToken
```

Bot Token cho phép toàn quyền điều khiển bot. Không đăng token lên Git, log, ảnh chụp màn hình hoặc gửi qua kênh công khai. Telegram cũng khuyến nghị coi token như mật khẩu; nếu bị lộ, hãy tạo lại token bằng BotFather. Xem hướng dẫn chính thức tại [Telegram Bot Features](https://core.telegram.org/bots/features).

Có thể kiểm tra token bằng API `getMe`:

```bash
curl "https://api.telegram.org/bot<BOT_TOKEN>/getMe"
```

Kết quả thành công có dạng:

```json
{
  "ok": true,
  "result": {
    "id": 123456789,
    "is_bot": true,
    "first_name": "EzyOA Support",
    "username": "ezyoa_support_bot"
  }
}
```

# Khai báo dịch vụ Telegram trong EzyOA

Trong trang quản trị EzyOA, vào:

```text
OA Services → Thêm
```

Điền cấu hình như sau:

| Trường | Giá trị |
|---|---|
| `Mã` | `TELEGRAM_BOT` |
| `Tên` | Tên hiển thị, ví dụ `Telegram Support` |
| `Phiên bản` | Để trống |
| `Mã ứng dụng` | Để trống |
| `Mã UUID ứng dụng` | Để trống |
| `Đường dẫn dịch vụ` | Có thể nhập `https://t.me/<bot_username>` |
| `Đường dẫn API dịch vụ` | Để trống |
| `Khoá máy khách` | Để trống |
| `Khoá bí mật` | Bot Token nhận từ BotFather |
| `Khoá bí mật webhook` | Chuỗi bí mật dùng để xác thực webhook |
| `Code challenge` | Để trống |
| `Code verifier` | Để trống |
| `Dịch vụ xử lý` | `TELEGRAM_BOT` |
| `Trạng thái` | `ACTIVATED` |

Nếu tích hợp nhiều bot, mỗi bot cần một mã riêng, ví dụ:

```text
TELEGRAM_SUPPORT
TELEGRAM_SALES
```

Với các dịch vụ này, trường **Dịch vụ xử lý** vẫn chọn `TELEGRAM_BOT`.

Mã dịch vụ được sử dụng trong Webhook URL và không nên thay đổi sau khi đã đăng ký webhook.

## Tạo Webhook Secret Token

Webhook Secret Token nên là chuỗi ngẫu nhiên đủ dài, ví dụ:

```text
ezyoa_telegram_A7k9xP2mQ4vN8sR6
```

Token chỉ được chứa các ký tự:

```text
A-Z
a-z
0-9
_
-
```

Telegram cho phép `secret_token` dài từ 1 đến 256 ký tự. Khi gửi webhook, Telegram đặt giá trị này vào header:

```http
X-Telegram-Bot-Api-Secret-Token: <WEBHOOK_SECRET>
```

EzyOA sẽ so sánh header trên với trường **Khoá bí mật webhook**. Nếu giá trị không khớp, request bị từ chối.

Sau khi nhập đầy đủ thông tin, bấm **Lưu**.

# Lấy Webhook URL

Mở trang chi tiết dịch vụ vừa tạo. EzyOA hiển thị Webhook URL theo cấu trúc:

```text
https://<web-url>/api/v1/oa/<code>/webhook
```

Ví dụ:

```text
https://oa.example.com/api/v1/oa/TELEGRAM_BOT/webhook
```

Webhook URL phải:

- Truy cập được từ Internet.
- Sử dụng HTTPS.
- Không chuyển hướng sang URL khác.
- Trỏ đúng mã dịch vụ.
- Thuộc dịch vụ đang ở trạng thái `ACTIVATED`.

# Đăng ký webhook với Telegram

Gọi phương thức `setWebhook` bằng Bot Token, Webhook URL và Webhook Secret Token.

Thay các giá trị sau:

- `<BOT_TOKEN>`: Bot Token nhận từ BotFather.
- `<WEBHOOK_URL>`: URL hiển thị trong EzyOA.
- `<WEBHOOK_SECRET>`: giá trị đã nhập ở trường **Khoá bí mật webhook**.

```bash
curl --request POST \
  "https://api.telegram.org/bot<BOT_TOKEN>/setWebhook" \
  --header "Content-Type: application/json" \
  --data '{
    "url": "<WEBHOOK_URL>",
    "secret_token": "<WEBHOOK_SECRET>",
    "allowed_updates": [
      "message",
      "my_chat_member"
    ]
  }'
```

Ví dụ về cấu trúc request:

```json
{
  "url": "https://oa.example.com/api/v1/oa/TELEGRAM_BOT/webhook",
  "secret_token": "ezyoa_telegram_A7k9xP2mQ4vN8sR6",
  "allowed_updates": [
    "message",
    "my_chat_member"
  ]
}
```

Không sử dụng Bot Token hoặc Webhook Secret thật trong tài liệu, ticket hỗ trợ hay source code.

Hai loại update được đăng ký có ý nghĩa:

- `message`: nhận tin nhắn người dùng gửi cho bot.
- `my_chat_member`: nhận sự kiện bot được thêm, gỡ, chặn hoặc bỏ chặn trong chat.

Kết quả thành công:

```json
{
  "ok": true,
  "result": true,
  "description": "Webhook was set"
}
```

Tham số và giới hạn mới nhất được mô tả trong phần [`setWebhook` của Telegram Bot API](https://core.telegram.org/bots/api#setwebhook).

# Kiểm tra trạng thái webhook

Gọi API:

```bash
curl "https://api.telegram.org/bot<BOT_TOKEN>/getWebhookInfo"
```

Kết quả cần kiểm tra:

```json
{
  "ok": true,
  "result": {
    "url": "https://oa.example.com/api/v1/oa/TELEGRAM_BOT/webhook",
    "pending_update_count": 0,
    "allowed_updates": [
      "message",
      "my_chat_member"
    ]
  }
}
```

Các trường quan trọng:

| Trường | Ý nghĩa |
|---|---|
| `url` | Webhook URL hiện tại |
| `pending_update_count` | Số update Telegram đang chờ gửi |
| `last_error_date` | Thời điểm gần nhất webhook gặp lỗi |
| `last_error_message` | Mô tả lỗi gần nhất |
| `allowed_updates` | Danh sách loại update được gửi |

Nếu `url` rỗng, webhook chưa được đăng ký.

# Kiểm tra nhận và gửi tin nhắn

## Kiểm tra nhận tin

![tich-hop-telegram-vao-ezyoa-2.jpg](/api/v1/media/20c21dbac14bbe802d2130d677b3b39740fe8d5d64104dae4f659c18ba213cb6.jpg)

1. Mở bot trên Telegram.
2. Bấm **Start** hoặc gửi lệnh:

```text
/start
```

3. Gửi một tin nhắn văn bản.
4. Mở danh sách OA Users hoặc màn hình tin nhắn trong EzyOA.
5. Kiểm tra người dùng và nội dung tin nhắn đã xuất hiện.

Khi nhận tin nhắn lần đầu, EzyOA sử dụng Chat ID làm định danh người dùng và truy vấn thông tin chat để lấy tên hiển thị.

## Kiểm tra trả lời

Từ giao diện quản trị EzyOA:

1. Mở người dùng Telegram vừa gửi tin.
2. Nhập nội dung trả lời.
3. Bấm gửi.
4. Kiểm tra tin nhắn xuất hiện trong Telegram.

Tin nhắn văn bản gửi từ EzyOA sử dụng chế độ định dạng HTML. Vì vậy, nội dung chứa ký tự hoặc thẻ HTML không hợp lệ có thể bị Telegram từ chối.

## Kiểm tra trạng thái theo dõi

Trong cuộc trò chuyện riêng:

- Khi người dùng bắt đầu hoặc bỏ chặn bot, Telegram có thể gửi update `my_chat_member`.
- Khi người dùng chặn bot, Telegram gửi trạng thái tương ứng để EzyOA cập nhật người dùng sang trạng thái không còn theo dõi.

# Các loại nội dung được hỗ trợ

EzyOA hiện xử lý các nội dung Telegram sau:

| Hướng | Loại nội dung |
|---|---|
| Telegram → EzyOA | Văn bản |
| Telegram → EzyOA | Ảnh |
| Telegram → EzyOA | Tài liệu và tệp |
| Telegram → EzyOA | Video |
| Telegram → EzyOA | Voice message |
| Telegram → EzyOA | Audio |
| Telegram → EzyOA | Sticker |
| EzyOA → Telegram | Văn bản |
| EzyOA → Telegram | Ảnh |
| EzyOA → Telegram | Audio |
| EzyOA → Telegram | Tài liệu |
| EzyOA → Telegram | Video |
| EzyOA → Telegram | Animation |
| EzyOA → Telegram | Voice message |
| EzyOA → Telegram | Trạng thái đang nhập |

Khi gửi media:

- Nếu tệp có URL HTTPS công khai, EzyOA gửi URL cho Telegram tải về.
- Nếu URL không công khai, chẳng hạn hệ thống chạy bằng `localhost` hoặc HTTP, EzyOA tải trực tiếp tệp lên Telegram.
- Các tệp không thuộc loại được nhận diện sẽ được xử lý như tài liệu.

Một số giới hạn hiện tại:

- Caption của media không được xử lý như tin nhắn văn bản.
- EzyOA không đồng bộ toàn bộ danh sách người dùng Telegram theo yêu cầu.
- Không hỗ trợ Telegram notification template riêng.
- Các update như `callback_query`, `edited_message`, reaction, poll hoặc location chưa nằm trong luồng xử lý mặc định.

# Tích hợp bot vào nhóm

Nếu muốn sử dụng bot trong group:

1. Mở BotFather.
2. Chọn bot.
3. Kiểm tra cấu hình cho phép thêm bot vào group.
4. Thêm bot vào group cần sử dụng.
5. Cấp quyền phù hợp nếu bot cần đọc hoặc gửi tin nhắn.
6. Kiểm tra Privacy Mode.

Khi Privacy Mode được bật, bot trong group thường chỉ nhận:

- Command gửi cho bot.
- Tin nhắn trả lời trực tiếp bot.
- Tin nhắn có nhắc tới bot.
- Một số service message liên quan.

Nếu cần nhận nhiều tin nhắn hơn trong group, hãy cân nhắc thay đổi Privacy Mode trong BotFather. Chỉ tắt chế độ này khi nghiệp vụ thực sự cần, vì nó ảnh hưởng đến quyền riêng tư của thành viên.

# Cập nhật cấu hình webhook

Sau khi thay đổi Webhook URL hoặc Webhook Secret Token trong EzyOA, phải gọi lại `setWebhook` với giá trị mới:

```bash
curl --request POST \
  "https://api.telegram.org/bot<BOT_TOKEN>/setWebhook" \
  --header "Content-Type: application/json" \
  --data '{
    "url": "<NEW_WEBHOOK_URL>",
    "secret_token": "<NEW_WEBHOOK_SECRET>",
    "allowed_updates": ["message", "my_chat_member"]
  }'
```

Nếu chỉ sửa cấu hình trong EzyOA mà không đăng ký lại trên Telegram, Telegram vẫn gửi request với URL hoặc secret cũ.

# Xoá webhook

Để ngừng chuyển update về EzyOA:

```bash
curl --request POST \
  "https://api.telegram.org/bot<BOT_TOKEN>/deleteWebhook"
```

Nếu muốn xoá luôn các update đang chờ:

```bash
curl --request POST \
  "https://api.telegram.org/bot<BOT_TOKEN>/deleteWebhook" \
  --header "Content-Type: application/json" \
  --data '{
    "drop_pending_updates": true
  }'
```

Chỉ sử dụng `drop_pending_updates` khi chấp nhận mất các tin nhắn chưa được xử lý.

# Xử lý lỗi thường gặp

| Hiện tượng | Nguyên nhân thường gặp | Cách xử lý |
|---|---|---|
| `getMe` trả về `401 Unauthorized` | Bot Token sai hoặc đã bị thu hồi | Lấy hoặc tạo lại token trong BotFather |
| `setWebhook` trả lỗi URL | Domain không có HTTPS hợp lệ hoặc URL không công khai | Kiểm tra DNS, chứng chỉ SSL và firewall |
| Webhook trả `404` | Sai mã dịch vụ hoặc dịch vụ chưa kích hoạt | Kiểm tra `<code>`, `Dịch vụ xử lý` và trạng thái |
| Webhook trả lỗi secret token | Secret Telegram gửi không trùng cấu hình EzyOA | Gọi lại `setWebhook` với đúng `secret_token` |
| `pending_update_count` tăng liên tục | EzyOA không trả mã HTTP 2xx | Kiểm tra log ứng dụng và `last_error_message` |
| Gửi được nhưng không nhận được tin | Webhook chưa được đăng ký hoặc `allowed_updates` sai | Kiểm tra bằng `getWebhookInfo` |
| Không nhận sự kiện chặn/bỏ chặn | Thiếu `my_chat_member` | Gọi lại `setWebhook` với loại update này |
| Không nhận tin nhắn group | Privacy Mode hoặc quyền group | Kiểm tra cấu hình bot trong BotFather |
| Telegram không tải được media | URL media không công khai hoặc chứng chỉ không hợp lệ | Dùng HTTPS công khai hoặc để EzyOA upload file |
| Gửi tin văn bản thất bại | Nội dung HTML không hợp lệ | Kiểm tra và escape các ký tự HTML |
| Bot không chủ động gửi được cho người dùng | Người dùng chưa bắt đầu chat hoặc đã chặn bot | Yêu cầu người dùng mở bot và bấm **Start** |
| `getUpdates` không hoạt động | Bot đang sử dụng webhook | Xoá webhook trước khi dùng long polling |

# Bảo mật

- Không commit Bot Token hoặc Webhook Secret Token vào Git.
- Không đặt token trực tiếp trong mã nguồn frontend.
- Không ghi đầy đủ Bot Token vào log.
- Sử dụng Webhook Secret Token ở mọi môi trường production.
- Chỉ mở endpoint webhook qua HTTPS.
- Giới hạn quyền truy cập trang quản trị EzyOA.
- Khi nghi ngờ Bot Token bị lộ, tạo lại token trong BotFather và cập nhật ngay trường **Khoá bí mật**.
- Sau khi đổi Webhook Secret Token, gọi lại `setWebhook`.
- Tách bot development và production để tránh tin nhắn thử nghiệm đi vào dữ liệu thật.

Tài liệu này được viết theo hành vi tích hợp hiện có của EzyOA và đã tổng quát hóa tên lớp, package cùng các chi tiết triển khai nội bộ.