<!--
Mirrored from official marketplace documentation.
Source: https://ezyplatform.com/market/items/ezydefence/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-cai-dat-NDI0
API: https://ezyplatform.com/api/v1/projects/ezydefence/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-cai-dat-NDI0/markdown?lang=vi
Plugin: ezydefence | Fetched: 2026-11-30 | Lang: vi
Do not edit by hand — rerun target/mirror_official_docs.py to refresh.
-->

# Mô tả chi tiết tính năng quản lý Cài đặt

Tính năng Cài đặt trong EzyDefence cho phép bạn cấu hình các giới hạn truy cập và thiết lập token phòng thủ, giúp bảo vệ website khỏi các hành vi tấn công như DDoS hoặc brute force.

Tại đây, bạn có thể:

- Giới hạn số lượng yêu cầu từ một IP trong mỗi giây.

- Cấu hình thời gian tạm khoá khi vượt quá giới hạn.

- Tạo và quản lý token phòng thủ để xác thực các hành vi hợp lệ từ người dùng.

#Hướng dẫn sử dụng

##Truy cập tính năng Cài đặt

- Đăng nhập vào hệ thống quản trị EzyPlatform.
- Mở module EzyDefence từ thanh menu bên trái.
- Chọn Cài đặt trong danh mục hiển thị.
![Screenshot 2025-05-06 180610.png](/api/v1/media/a66dc8cb6c8bedbefb8149a96c195d91f6c3e540d120ed254583f4d07378ead1.png)

##  Cấu hình mục Web

Tại phần này, bạn có thể điều chỉnh các giới hạn bảo mật cơ bản:
![Screenshot 2025-05-06 181103.png](/api/v1/media/3f322bf0e650f5f9782f2c2343217f90c63993e5cb44b7fbf8692b21b910553a.png)
- Số yêu cầu tối đa của một IP mỗi giây: Giới hạn số lượng request được gửi từ một địa chỉ IP trong 1 giây.
- Thời gian khoá: Khoảng thời gian IP bị chặn nếu vượt quá giới hạn.

##Quản lý phần Admin – Token phòng thủ

Đây là token được sử dụng để:

- Bypass các kiểm soát khi cần truy cập khẩn cấp.

- Xác thực quyền truy cập của quản trị viên từ các IP không nằm trong whitelist.

Bạn có thể thực hiện:
![Screenshot 2025-05-06 181334.png](/api/v1/media/dc49fe878f24e60604a6cd1b08fe4e2bf48a3a638d3414ead5d0ca5c945ff2b7.png)
- Tạo token ngẫu nhiên: Nhấn nút "Ngẫu nhiên" để hệ thống sinh ra chuỗi token mới.
- Sao chép URL có token: Nhấn "Sao chép" để lấy đường dẫn chứa token nhằm truy cập dễ dàng.

Giả sử tạo ngẫu nhiên token cho trang blog [YNotes](https://trunganhnguyen.id.vn/)
![Screenshot 2025-05-06 181456.png](/api/v1/media/76e66b2c353621d859693dd3b809618d8b2815050c264c18b9e1bd20580389b7.png)

Khi truy cập sẽ cần có mã Token để truy cập như trong ảnh sau:
![Screenshot 2025-05-06 181714.png](/api/v1/media/453ce77a92ef57c9262e1a8a2408e24e838ad52a7a9177e0132e03c62c6c733f.png)

##Lưu ý khi sử dụng

- Token phòng thủ nên được chia sẻ nội bộ và tuyệt đối không công khai.

- Tránh đặt giá trị "Số yêu cầu tối đa" quá thấp gây ảnh hưởng tới trải nghiệm người dùng thật.

- Thời gian khoá nên phù hợp với mức độ nghiêm trọng: ngắn để chống spam, dài để phòng brute force.

- Sau khi cập nhật cài đặt, toàn bộ hệ thống sẽ áp dụng tức thì, không cần khởi động lại.