<!--
Mirrored from official marketplace documentation.
Source: https://ezyplatform.com/market/items/ezydelivery/docs/cac-loai-giay-in-trong-ezydelivery-va-cach-tuỳ-chinh-kich-thuoc-cua-chung
API: https://ezyplatform.com/api/v1/projects/ezydelivery/docs/cac-loai-giay-in-trong-ezydelivery-va-cach-tu%E1%BB%B3-chinh-kich-thuoc-cua-chung/markdown?lang=vi
Plugin: ezydelivery | Fetched: 2026-11-30 | Lang: vi
Do not edit by hand — rerun target/mirror_official_docs.py to refresh.
-->

# Các loại giấy in trong EzyDelivery và cách tuỳ chỉnh kích thước của chúng

Bài viết này giới thiệu các loại giấy in có trong EzyDelivery, mỗi loại được in ở đâu, in ra nội dung gì và cách tùy chỉnh kích thước để khớp với máy in, cuộn tem hoặc khổ giấy bạn đang dùng.

EzyDelivery chia các giấy in thành **2 nhóm**, mỗi nhóm dùng chung một cấu hình kích thước:

| Nhóm | Cấu hình | Mặc định | Dùng cho |
|---|---|---|---|
| **Tem in** | *Kích thước tem in (cm)* | `10x15` | Tem dán lên từng mã vận đơn, bao hàng, vận đơn giao hàng. Thường in bằng máy in nhiệt. |
| **Giấy in** | *Kích thước giấy in (cm)* | `21x29.7` (A4) | Các danh sách: danh sách mã đơn, danh sách khách hàng. Thường in bằng máy in văn phòng. |

---

# Các loại tem in

Tất cả tem in đều dùng chung *Kích thước tem in (cm)*. Mỗi mã vận đơn, bao hàng hoặc vận đơn được in trên **một tem riêng**.

## Tem mã vận đơn

Vào **Quản lý vận chuyển → Khai báo mã đơn** (`/ezydelivery/delivery-order-codes`).

- Được in **tự động** ngay sau khi lưu một mã đơn mới.
- Có thể in lại bằng nút in ở từng dòng trong danh sách mã đơn, hoặc trong danh sách mã đơn của một bao hàng (**Các bao hàng → Chi tiết**).

Nội dung tem, từ trên xuống dưới:

1. Mã vạch của mã vận đơn.
2. Mã đại lý (nếu tài khoản đang khai báo thuộc một đại lý).
3. Người nhận và số điện thoại.
4. Địa chỉ người nhận.
5. Tên sản phẩm và trọng lượng.
6. Mã vạch mã định danh nội bộ của mã đơn.
7. Mã khách hàng in cỡ chữ rất lớn ở cuối tem, để nhân viên kho nhìn từ xa vẫn phân loại được.

## Tem bao hàng

Được in ở các nơi sau:

- **Khai báo mã đơn**: in **tự động** ngay sau khi tạo bao hàng từ các mã đơn đã chọn.
- **Các bao hàng** (`/ezydelivery/product-packages`): nút in ở từng dòng.
- **Các đại lý → Các bao hàng của đại lý**: nút in ở từng dòng.
- **Các phương tiện → Thêm các bao hàng vào phương tiện**: nút in ở từng bao hàng đã thêm.

Nội dung tem gồm mã vạch của bao hàng, số lượng sản phẩm trong bao và tổng trọng lượng.

## Tem vận đơn giao hàng

Đây là tem dán lên kiện hàng khi giao cho khách hàng ở quốc gia nhận. Tem được in **tự động** ngay sau khi tạo vận đơn ở:

- **Các phần hàng** (`/ezydelivery/delivery-order-items`): nút **Tạo vận đơn**.
- **Các yêu cầu giao hàng** (`/ezydelivery/shipping-requests`): tạo vận đơn từ danh sách, trang chi tiết hoặc trang *Tạo vận đơn theo yêu cầu giao hàng*.

Nội dung tem:

1. Mã vạch mã theo dõi của dịch vụ vận chuyển (nếu vận đơn được gửi qua dịch vụ vận chuyển bên ngoài).
2. Người nhận, số điện thoại (đã được che bớt) và địa chỉ.
3. Danh sách sản phẩm.
4. Số tiền thu hộ (COD).
5. Mã tham chiếu (mã vận đơn trong EzyDelivery).

# Các loại giấy in

Tất cả giấy in đều dùng chung *Kích thước giấy in (cm)*. Danh sách dài sẽ được tự động chia thành nhiều trang.

## Danh sách mã đơn của phần hàng

Được in ở:

- **Các phần hàng**: nút **In các mã đơn**, hoặc **In các mã đơn và tạo vận đơn** (sau khi đóng cửa sổ in, hệ thống mở ngay hộp thoại tạo vận đơn).
- **Các yêu cầu giao hàng**: biểu tượng máy in ở từng dòng, hoặc nút **In các mã đơn** ở trang chi tiết và trang tạo vận đơn theo yêu cầu.

Các mã đơn được nhóm theo từng phần hàng. Mỗi nhóm có thời gian tạo, trọng lượng, rồi đến bảng gồm số thứ tự, mã vận đơn và ghi chú. Mã đơn đã được gửi qua dịch vụ chuyển phát nhanh sẽ có thêm chú thích *(Đã chuyển phát nhanh)*.

## Danh sách khách hàng

Được in ở:

- **Các phần hàng**: nút **In các khách hàng**. In các khách hàng có hàng đang ở kho trong nước, theo mã khách hàng đang lọc (nếu có).
- **Phân chia mã đơn** (`/ezydelivery/allocate-delivery-order-codes`): nút **In** ở danh sách khách hàng được phân chia mã đơn.

Bảng gồm số thứ tự, mã khách hàng, số lượng mã vận đơn và tổng trọng lượng (kg).

---

# Tùy chỉnh kích thước

Vào **Quản lý vận chuyển → Cài đặt** (`/ezydelivery/settings`).

| Trường | Nằm ở phần | Áp dụng cho |
|---|---|---|
| Kích thước tem in (cm) | **Nhập mã vận đơn** | Tem mã vận đơn, tem bao hàng, tem vận đơn giao hàng |
| Kích thước giấy in (cm) | **Phân chia mã đơn** | Danh sách mã đơn, danh sách khách hàng |

![Screenshot 2026-10-09 at 09.59.32.png](/api/v1/media/d576c2c66fc434d2507b1892a309f62691b77ad5b9568cb61da489670fb0e204.png)

![Screenshot 2026-10-09 at 10.00.40.png](/api/v1/media/e6e194e3190eacfe57dcf1580c0db70dd58d0c1179fce492856cb39e23274934.png)

Cách nhập:

- Định dạng là `rộngxcao`, đơn vị **cm**, dùng chữ `x` thường để ngăn cách, không có khoảng trắng. Ví dụ: `10x15`, `21x29.7`.
- Dùng dấu chấm `.` cho số thập phân, không dùng dấu phẩy.
- Bấm **Lưu** ở đúng phần chứa trường đó. Hai phần được lưu riêng nên lưu phần này không làm thay đổi phần kia.
- Kích thước mới được áp dụng cho lần in tiếp theo sau khi **tải lại trang** đang in.

Nếu giá trị lưu vào không đúng định dạng (ví dụ chỉ có một số), hệ thống sẽ tự dùng lại kích thước mặc định: `10x15` cho tem in và `21x29.7` cho giấy in.

Một số kích thước thường dùng:

| Khổ | Giá trị | Ghi chú |
|---|---|---|
| Tem 100 x 150 mm | `10x15` | Khổ tem vận chuyển phổ biến của máy in nhiệt, khuyên dùng. |
| Tem 100 x 100 mm | `10x10` | Có thể thiếu chỗ cho tem mã vận đơn (xem lưu ý bên dưới). |
| A4 | `21x29.7` | Khuyên dùng cho giấy in. |
| A5 | `14.8x21` | |
| Letter | `21.59x27.94` | |

## Lưu ý khi chọn kích thước

- **Tem in không nên nhỏ hơn `10x15`.** Bố cục tem có lề trên và dưới cố định khoảng 1,5 cm, mã vạch và mã khách hàng in cỡ chữ lớn. Với tem nhỏ hơn, nội dung có thể bị tràn hoặc bị cắt, nhất là tem mã vận đơn khi địa chỉ dài.
- **Giấy in nên giữ khổ A4 hoặc lớn hơn.** Số dòng trên mỗi trang của các danh sách được tính sẵn cho khổ A4 (khoảng 40 dòng một trang). Nếu dùng khổ nhỏ hơn như A5, các dòng cuối trang sẽ bị tràn sang trang sau và làm lệch bố cục. Khổ lớn hơn A4 vẫn in đúng nhưng sẽ dư khoảng trống ở cuối trang.
- Kích thước khai báo phải **khớp với khổ giấy hoặc cuộn tem thực tế** trong máy in, nếu không máy in sẽ tự co giãn hoặc in lệch.

# Cấu hình máy in và trình duyệt

EzyDelivery in bằng chức năng in của trình duyệt. Khi bấm in, hệ thống mở một cửa sổ mới rồi hiển thị hộp thoại in. Để bản in đúng kích thước:

1. **Cho phép cửa sổ bật lên (pop-up)** cho trang quản trị. Nếu trình duyệt chặn, sẽ không có gì được in.
2. Trong hộp thoại in, chọn đúng **máy in**: máy in nhiệt cho tem, máy in văn phòng cho giấy.
3. **Khổ giấy**: chọn khổ khớp với cấu hình. Nếu máy in nhiệt chưa có khổ 100 x 150 mm, hãy thêm khổ giấy tùy chỉnh trong phần cài đặt driver của máy in.
4. **Lề (Margins)**: chọn **Không có (None)**. Tem và giấy đã tự có lề bên trong.
5. **Tỷ lệ (Scale)**: để **100%** hoặc **Mặc định**, không chọn *Vừa với trang (Fit to page)*.
6. **Đầu trang và chân trang (Headers and footers)**: tắt, để trình duyệt không in thêm đường dẫn và ngày giờ lên tem.

Khi in hàng loạt, nên chọn một máy in mặc định cho trình duyệt và lưu các thiết lập trên để không phải chỉnh lại sau mỗi lần in.

---

# Kiểm tra lại

- [ ] Đã khai báo *Kích thước tem in* khớp với cuộn tem trong máy in nhiệt (khuyên dùng `10x15`).
- [ ] Đã khai báo *Kích thước giấy in* khớp với khổ giấy máy in văn phòng (khuyên dùng `21x29.7`).
- [ ] Đã tải lại các trang đang mở sau khi đổi kích thước.
- [ ] Trình duyệt cho phép cửa sổ bật lên ở trang quản trị.
- [ ] Hộp thoại in đã chọn đúng khổ giấy, lề **Không có**, tỷ lệ **100%** và tắt đầu trang, chân trang.

Bạn có thể kiểm tra nhanh bằng cách in lại tem của một mã đơn có sẵn ở trang **Khai báo mã đơn** và in danh sách khách hàng ở trang **Phân chia mã đơn**.