<!--
Mirrored from official marketplace documentation.
Source: https://ezyplatform.com/market/items/ezysupport/docs/huong-dan-su-dung-tinh-nang-tu-dong-khoi-dong-lai-ezyplatform-trong-ezysupport
API: https://ezyplatform.com/api/v1/projects/ezysupport/docs/huong-dan-su-dung-tinh-nang-tu-dong-khoi-dong-lai-ezyplatform-trong-ezysupport/markdown?lang=vi
Plugin: ezysupport | Fetched: 2026-11-30 | Lang: vi
Do not edit by hand — rerun target/mirror_official_docs.py to refresh.
-->

# Hướng Dẫn Sử Dụng Tính Năng Tự Động Khởi Động Lại EzyPlatform Trong EzySupport

Trong quá trình vận hành, website hoặc trang quản trị đôi khi có thể dừng hoạt động ngoài ý muốn, ví dụ do hết bộ nhớ hoặc tiến trình bị tắt. Nếu không ai phát hiện kịp, website sẽ không truy cập được cho tới khi có người khởi động lại bằng tay.

Tính năng **Tự động khởi động lại EzyPlatform** của EzySupport giải quyết việc này: một dịch vụ chạy nền trên máy chủ cứ 2 phút lại kiểm tra website và trang quản trị một lần, và tự khởi động lại phần nào đang không phản hồi. Nhờ vậy:

- Thời gian website bị gián đoạn được rút ngắn.
- Bạn không phải theo dõi máy chủ liên tục hay khởi động lại thủ công.
- Website và trang quản trị luôn sẵn sàng phục vụ người dùng.

Để giảm ảnh hưởng tới khách truy cập trong lúc khởi động lại, bạn có thể bật thêm [màn hình thông báo bảo trì](/market/items/ezysupport/docs/huong-dan-cau-hinh-man-hinh-thong-bao-bao-tri-ezyplatform-voi-ezysupport).

#Yêu cầu

Tính năng này cài một dịch vụ hệ thống (systemd) trên máy chủ, vì vậy máy chủ cần chạy Linux có lệnh `systemctl` (ví dụ Ubuntu, Debian, CentOS) và EzyPlatform cần có quyền quản lý dịch vụ hệ thống.

#Mở tính năng tự động khởi động lại

Trong trang quản trị, chọn **EzySupport → Crontab**.

![Menu Crontab trong EzySupport](/api/v1/media/08ffcab3c04508ca9577d3601124f0b83131975b77331199b090e1ad598c7755.png)

Trang **Crontab** liệt kê các tác vụ tự động của EzySupport:

![Danh sách tác vụ tự động](/api/v1/media/dc8a49d0606014b1e3564c6cbcfadb0fb1624df205cf610b87424f6e5c7a34dd.png)

1. Nhấn **Tự động khởi động lại EzyPlatform** để mở trang cài đặt.

#Bật tự động khởi động lại

Trang **Chi tiết Crontab** có hai mục riêng: **Quản trị viên** cho trang quản trị và **Web** cho website. Bạn có thể bật cho một hoặc cả hai.

![Trạng thái chưa cài đặt](/api/v1/media/bbeee324b0af971f303e35c87e610bba8d0830b0f933edf09b953f0b37c80a36.png)

1. **Cài đặt** ở mục **Quản trị viên**: bật tự động khởi động lại cho trang quản trị.
2. **Cài đặt** ở mục **Web**: bật tự động khởi động lại cho website.

Khi bạn nhấn **Cài đặt**, hộp thoại xác nhận hiện ra:

![Xác nhận cài đặt](/api/v1/media/f0b27bbc46b1c882e7000bf34aac3862b0985e2736d627f0f56d8b4142198e24.png)

1. Nhấn **Xác nhận** để EzySupport tạo và khởi chạy dịch vụ kiểm tra trên máy chủ. Hộp thoại kết quả sẽ cho biết dịch vụ đã được cài đặt và đang hoạt động.

#Dừng hoặc chạy lại

Sau khi cài đặt, mỗi mục hiển thị **Đã cài đặt** kèm trạng thái **Đang chạy** hoặc **Đã dừng**.

![Trạng thái đã cài đặt](/api/v1/media/c1e81b1af8149be60c17c56def72c952eb4e4230e1d104df1f84a2e0cd654755.png)

1. **Dừng**: tạm ngừng việc tự động kiểm tra và khởi động lại, ví dụ khi bạn cần bảo trì máy chủ và không muốn website tự bật lại.
2. **Bắt đầu**: chạy lại việc tự động kiểm tra cho mục đang ở trạng thái **Đã dừng**.

Mỗi thao tác đều cần bạn nhấn **Xác nhận** trong hộp thoại.

#Một số lưu ý

- Dịch vụ chỉ khởi động lại khi website hoặc trang quản trị không phản hồi, nên không ảnh hưởng gì khi chúng đang hoạt động bình thường.
- Mỗi lần tự khởi động lại đều được ghi vào tệp nhật ký `/var/log/check-ezyplatform-status.log` trên máy chủ. Nếu website bị khởi động lại thường xuyên, hãy xem tệp này và kiểm tra nguyên nhân (ví dụ máy chủ thiếu bộ nhớ).
- Khi bạn chủ động tắt website để bảo trì, hãy nhấn **Dừng** trước, nếu không dịch vụ sẽ tự bật website lên lại sau vài phút.

Nếu gặp khó khăn, bạn có thể nhắn tin cho [Fanpage](https://www.facebook.com/youngmonkeys.org/) chính thức của Young Monkeys để được hỗ trợ.
