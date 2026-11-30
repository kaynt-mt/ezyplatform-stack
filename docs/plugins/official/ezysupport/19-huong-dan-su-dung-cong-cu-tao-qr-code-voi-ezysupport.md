<!--
Mirrored from official marketplace documentation.
Source: https://ezyplatform.com/market/items/ezysupport/docs/huong-dan-su-dung-cong-cu-tao-qr-code-voi-ezysupport
API: https://ezyplatform.com/api/v1/projects/ezysupport/docs/huong-dan-su-dung-cong-cu-tao-qr-code-voi-ezysupport/markdown?lang=vi
Plugin: ezysupport | Fetched: 2026-11-30 | Lang: vi
Do not edit by hand — rerun target/mirror_official_docs.py to refresh.
-->

# Hướng dẫn sử dụng công cụ tạo QR code với EzySupport

Mã QR là cách nhanh nhất để chia sẻ một đường dẫn: khách hàng chỉ cần quét bằng điện thoại là mở được website, trang khuyến mãi, form đăng ký hay trang mạng xã hội của bạn mà không phải gõ địa chỉ. Công cụ **Tạo mã QR** của EzySupport giúp bạn tạo mã QR ngay trong trang quản trị, gắn logo thương hiệu, chọn màu, chọn kiểu thiết kế và tải ảnh về để in ấn hoặc đăng lên mạng.

#Mở công cụ tạo mã QR

Trong trang quản trị, chọn **EzySupport → Tạo mã QR**.

![Menu Tạo mã QR trong EzySupport](/api/v1/media/6a9b46f9ce6535bebb902b850a9469d2f379304d6a8dc51927352058009de20f.png)

#Tạo mã QR

Mã QR được tạo và cập nhật ngay ở khung xem trước mỗi khi bạn thay đổi một tuỳ chọn.

![Công cụ tạo mã QR](/api/v1/media/59c0cda9707f4ecc2144bb5934dd4ef526e7034e0f539095566a13afd1f9ecf6.png)

1. **Nội dung**: đường dẫn hoặc đoạn chữ cần mã hoá, ví dụ `https://example.com/khuyen-mai`. Với đường dẫn, bạn nên ghi đầy đủ cả `https://`.
2. **Logo (Tùy chọn)**: nhấn vào khung để chọn ảnh logo từ máy, logo sẽ được đặt vào giữa mã QR. Nhấn dấu **×** để bỏ logo. Tích **Bo tròn góc logo** nếu muốn logo có góc bo tròn. Nếu bạn chưa chọn logo, công cụ dùng **Logo trong mã QR** đã đặt trong [Các cài đặt web](/market/items/ezysupport/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-cac-cai-dat-web) (nếu có).
3. **Màu sắc**: **Màu chấm** là màu của các điểm trong mã QR, **Màu nền** là màu phía sau. Bạn có thể chọn bằng bảng màu hoặc nhập mã màu, ví dụ `#111111`.
4. **Mẫu thiết kế**: chọn một trong sáu kiểu (xem phần bên dưới).
5. Khung xem trước mã QR.
6. **Download Qr Code**: tải mã QR về máy dưới dạng ảnh.

Công cụ nhớ nội dung và logo bạn dùng gần nhất trên trình duyệt, nên lần sau mở lại bạn không phải nhập lại từ đầu.

#Các mẫu thiết kế

Mỗi mẫu thiết kế có hình dạng điểm và bộ màu riêng:

![Sáu mẫu thiết kế mã QR](/api/v1/media/e1c75162f9b3d37e4f8bb05eb8cabaf6c3c9f85f947b16e3c516f320afa8602b.png)

- **Cổ điển**: điểm vuông truyền thống, dễ quét nhất, hợp với tài liệu và website doanh nghiệp.
- **Bo góc**: điểm bo tròn mềm mại, hợp với thương hiệu hiện đại, blog, landing page.
- **Chấm tròn**: điểm hình tròn, mang cảm giác thân thiện, trẻ trung.
- **Sang trọng**: nền và màu điểm hài hoà, hợp với sự kiện, danh thiếp, brochure.
- **Tối**: nền tối với điểm sáng màu, hợp với các website công nghệ.
- **Đa sắc**: màu nổi bật, hợp với các chiến dịch marketing và quảng bá.

Khi chọn một mẫu, màu chấm và màu nền được đổi theo bộ màu của mẫu đó, và các màu bạn chỉnh trước đó sẽ không được giữ lại. Nếu đã có một thiết kế ưng ý, hãy tải về trước khi thử mẫu khác.

#Mở công cụ với nội dung có sẵn

Bạn có thể mở công cụ với nội dung điền sẵn bằng cách thêm tham số `qrContent` (đã mã hoá URL) vào đường dẫn, ví dụ để tạo nhanh mã QR cho một trang của website:

```
/ezysupport/tools/generate-qr-code?qrContent=https%3A%2F%2Fexample.com%2Fkhuyen-mai
```

Tương tự, tham số `qrLogoUrl` cho phép chỉ định sẵn đường dẫn ảnh logo. Cách này hữu ích khi bạn muốn đặt nút "Tạo mã QR" ở các trang quản trị khác.

#Lưu ý

- Sau khi tải mã QR về, hãy dùng điện thoại quét thử ít nhất một lần trước khi in hoặc chia sẻ.
- Mã QR không thể thay đổi nội dung sau khi đã phát hành, vì vậy nên dùng những đường dẫn ổn định, không bị đổi hoặc xoá về sau.
- Logo quá lớn hoặc màu chấm quá nhạt so với màu nền có thể làm mã khó quét. Nếu quét không được, hãy chọn màu tương phản hơn hoặc bỏ logo.
- Khi gửi mã QR qua ứng dụng chat hoặc đăng lên website, hãy dùng ảnh gốc đã tải về để giữ chất lượng.

Nếu gặp khó khăn, bạn có thể nhắn tin cho [Fanpage](https://www.facebook.com/youngmonkeys.org/) chính thức của Young Monkeys để được hỗ trợ.
