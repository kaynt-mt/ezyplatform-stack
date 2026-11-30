<!--
Mirrored from official marketplace documentation.
Source: https://ezyplatform.com/market/items/ezygame/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-achievement-conditions
API: https://ezyplatform.com/api/v1/projects/ezygame/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-achievement-conditions/markdown?lang=vi
Plugin: ezygame | Fetched: 2026-11-30 | Lang: vi
Do not edit by hand — rerun target/mirror_official_docs.py to refresh.
-->

#Mô tả chi tiết tính năng quản lý Achievement Conditions

Tính năng `Achievement Conditions` cho phép bạn thiết lập điều kiện mở khóa (unlock) cho từng achievement dựa trên giá trị metric. Khi metric (điểm, số lượt, số lượng item…) của người chơi chạm ngưỡng (threshold) đã thiết lập, hệ thống sẽ tự động cấp badge tương ứng. Tất cả cấu hình được quản lý tập trung trên dashboard EzyPlatform, không cần can thiệp code.

##Các trường thông tin chính
![Screenshot 2025-05-09 213524.png](/api/v1/media/6dc6c17e5fe0f3b4fb4ce0255841f229a61702e0dd2779d789aa246545e3bbe2.png)
- Id: Khóa chính tự tăng của bản ghi trong bảng achievement_conditions.
- Game Name: Mã game/slug (ví dụ ezysmashers), dùng để namespace khi vận hành song song nhiều game.
- Achievement: Mã hoặc tên hiển thị của achievement (ví dụ level_1, “First level up”) đã được cấu hình trước đó.
- Metric: Key của metric (ví dụ ezygame_experience_point, diamond_currency) dùng để so sánh giá trị.
- Threshold: Ngưỡng tối thiểu (số) mà metric phải ≥ (hoặc so sánh khác tuỳ thiết lập) để achievement được unlock.
- Created At: Thời điểm tạo điều kiện (timestamp).
- Updated At: Thời điểm chỉnh sửa gần nhất (timestamp).
- Actions: Nút ✏️ Edit để sửa, 🗑️ Delete để xoá vĩnh viễn (kèm dialog confirm).

#Tính năng thao tác

##Thêm mới điều kiện 

- Đăng nhập EzyPlatform → Chọn EzyGame → Achievement Conditions.
![Screenshot 2025-05-09 213537.png](/api/v1/media/6461c0243c7e13b0d8b6506062d2a2460883e6c551f14599ac59a8fc92c09815.png)
Bấm Add New.

Điền:

- Game Name: nhập chính xác gameName client gửi lên.

- Achievement: chọn badge từ dropdown (danh sách achievements đã tạo).

- Metric: chọn metric tương ứng (danh sách Metrics).

- Threshold: nhập ngưỡng giá trị (ví dụ: 500, 1100.00).

Bấm Submit → hệ thống kiểm tra liên kết hợp lệ và hiển thị lỗi nếu cần.

##Chỉnh sửa điều kiện
![Screenshot 2025-05-09 213553.png](/api/v1/media/467ef09ee25eba56b1271eff1e05d70bcb8ddf7a6e6b04610a01e58757b0d6c7.png)
- Tại dòng cần sửa, nhấn ✏️ → trang Edit tương tự form Add.

- Cập nhật các trường rồi bấm Submit.

##Xóa điều kiện

- Nhấp 🗑️ → hiện dialog confirm.

- Xác nhận → xóa bản ghi khỏi achievement_conditions.


#Lợi ích

- Tự động unlock: Achievement được cấp ngay khi metric thỏa ngưỡng, không cần gọi API bổ sung.

- Quản lý tập trung: Tất cả điều kiện unlock nằm trong một dashboard duy nhất, dễ audit và sửa đổi.

- Linh hoạt & mở rộng: Dễ dàng thêm/chỉnh sửa/xóa điều kiện khi có yêu cầu mới, không deploy lại server.

- Minh bạch: Lịch sử tạo – sửa rõ ràng, giúp team dev & marketing phối hợp nhanh chóng.

- Tối ưu trải nghiệm: Badge xuất hiện kịp thời, kích thích người chơi chinh phục thử thách và tăng tính gắn kết.