<!--
Mirrored from official marketplace documentation.
Source: https://ezyplatform.com/market/items/ezysupport/docs/huong-dan-su-dung-tinh-nang-cai-dat-ten-mien-voi-ezysupport
API: https://ezyplatform.com/api/v1/projects/ezysupport/docs/huong-dan-su-dung-tinh-nang-cai-dat-ten-mien-voi-ezysupport/markdown?lang=vi
Plugin: ezysupport | Fetched: 2026-11-30 | Lang: vi
Do not edit by hand — rerun target/mirror_official_docs.py to refresh.
-->

# Hướng dẫn sử dụng tính năng cài đặt tên miền với EzySupport

Sau khi website đã được cài đặt và chạy trên EzyPlatform, việc tiếp theo là kết nối website với tên miền riêng. Thay vì truy cập bằng địa chỉ IP máy chủ, khách hàng sẽ vào website qua tên miền chính như `example.com`, còn bạn vào trang quản trị qua một tên miền phụ như `admin.example.com`, tất cả đều chạy an toàn qua HTTPS.

Với EzySupport, bạn làm toàn bộ việc này ngay trong trang quản trị: khai báo đường dẫn website và trang quản trị, lưu cấu hình Nginx cho từng tên miền, kiểm tra và tải lại Nginx, rồi cài chứng chỉ SSL. Bài viết này hướng dẫn lần lượt từng bước.

#Chuẩn bị

Trước khi bắt đầu, bạn cần có:

- Một tên miền và một máy chủ (VPS) đang chạy EzyPlatform. Nếu chưa có, bạn có thể tham khảo [Hướng dẫn mua tên miền và đăng ký tên miền trên InterData dành cho người mới](https://ezyplatform.com/blog/huong-dan-mua-ten-mien-va-dang-ki-ten-mien-tren-interdata-danh-cho-nguoi-moi) và [Hướng dẫn mua dịch vụ và đăng ký dịch vụ trên InterData dành cho người mới](https://ezyplatform.com/blog/huong-dan-mua-dich-vu-va-dang-ki-dich-vu-tren-interdata-danh-cho-nguoi-moi).
- Plugin EzySupport đã được cài đặt và kích hoạt.
- Nginx và Certbot đã được cài trên máy chủ. Nếu chưa, bạn có thể cài ngay từ trang quản trị như mô tả trong [Hướng dẫn sử dụng tính năng cân bằng tải với EzySupport](/market/items/ezysupport/docs/huong-dan-su-dung-tinh-nang-can-bang-tai-voi-ezysupport).

#Trỏ tên miền về máy chủ

Tại trang quản lý tên miền của nhà cung cấp, tạo hai bản ghi DNS loại **A** trỏ về địa chỉ IP của máy chủ:

- Bản ghi `@` cho tên miền chính, ví dụ `example.com`.
- Bản ghi `admin` cho tên miền trang quản trị, ví dụ `admin.example.com`.

Bạn có thể xem cách làm chi tiết trong [Hướng dẫn trỏ tên miền về máy chủ với InterData](https://ezyplatform.com/blog/huong-dan-tro-ten-mien-ve-may-chu-voi-interdata). Sau khi tạo bản ghi, hãy đợi khoảng 5 phút để DNS được cập nhật.

#Khai báo đường dẫn website và trang quản trị

EzySupport dùng đường dẫn website và đường dẫn admin để biết tên miền nào cần cấu hình. Bạn khai báo hai đường dẫn này trong các trang **Bảng điều khiển** của EzyPlatform.

##Đường dẫn website

Trong trang quản trị, chọn **Bảng điều khiển → Web**. Ở khung **Cài đặt** bên phải:

![Khai báo đường dẫn website](/api/v1/media/aa175693db987b266dc653c6b9aa61a9cae0b61675b3b621e6d7e3d5d376ea0b.png)

1. Nhập **Đường dẫn website**, ví dụ `https://example.com`.
2. Nhấn **Gửi đi** để lưu.

##Đường dẫn admin

Chọn **Bảng điều khiển → Admin** và làm tương tự:

![Khai báo đường dẫn admin](/api/v1/media/e6f484a733c817e59b556ed01a9654d812084b5ce966f968627a7149d195c0d1.png)

1. Nhập **Đường dẫn Admin**, ví dụ `https://admin.example.com`.
2. Nhấn **Gửi đi** để lưu.

#Cấu hình Nginx cho tên miền

Bây giờ bạn cấu hình Nginx để chuyển truy cập từ tên miền tới EzyPlatform. Chọn **EzySupport → Cân bằng tải → Nginx**, rồi kéo xuống phần **Cấu hình miền chính**. Tên miền trong ngoặc ở mỗi mục được lấy từ đường dẫn bạn vừa khai báo.

![Cấu hình miền chính](/api/v1/media/cb2cb0d8ec8c45b8f27fbbe3f4591bc8e681b41d52fb9bef17a330eba9f16204.png)

1. Cấu hình Nginx của tên miền trang quản trị. Nếu tên miền chưa có cấu hình, EzySupport tạo sẵn nội dung từ **Mẫu cấu hình Nginx**, bạn thường không cần sửa gì. Nếu tên miền đã có cấu hình, hãy nhấn **Thay đổi** để mở ô chỉnh sửa.
2. **Lưu**: ghi cấu hình vào Nginx sau khi bạn xác nhận.
3. **Cài đặt SSL**: cài chứng chỉ HTTPS cho tên miền (làm ở bước sau, khi đã tải lại Nginx).
4. **Thêm trang bảo trì**: gắn màn hình thông báo bảo trì cho tên miền, xem [Hướng dẫn cấu hình màn hình thông báo bảo trì EzyPlatform với EzySupport](/market/items/ezysupport/docs/huong-dan-cau-hinh-man-hinh-thong-bao-bao-tri-ezyplatform-voi-ezysupport).
5. Cấu hình Nginx của tên miền website, với các nút **Lưu**, **Cài đặt SSL** và **Thêm trang bảo trì** tương tự.

Nhấn **Lưu** cho cả hai tên miền.

#Kiểm tra và tải lại Nginx

Cấu hình mới chỉ có hiệu lực sau khi Nginx được tải lại. Kéo lên đầu trang Nginx:

![Kiểm tra và tải lại Nginx](/api/v1/media/44d2155fead86c2937b9522ab213b747f32f1c6cbe469bcbab0cb5674e81a37f.png)

1. **Cài đặt Nginx**: cho biết Nginx đã được cài trên máy chủ hay chưa.
2. **Kiểm tra**: kiểm tra toàn bộ cấu hình Nginx. Hãy luôn nhấn nút này trước và chỉ tiếp tục khi không có lỗi.
3. **Tải lại**: tải lại Nginx để áp dụng cấu hình mới.

Lúc này bạn đã có thể mở `http://example.com` và `http://admin.example.com` trên trình duyệt.

#Cài đặt SSL (HTTPS)

EzySupport dùng Certbot để xin chứng chỉ SSL miễn phí. Trước khi cài SSL lần đầu, chọn **EzySupport → Cân bằng tải → Certbot** và khai báo email liên hệ:

![Cài đặt Certbot](/api/v1/media/3633d4719c28fddc22c7fe07951e9fa5b0fa86fe0bdc33b9a56e3090ce2c4975.png)

1. **Cài đặt Certbot**: cho biết Certbot đã được cài hay chưa. Nhấn **Cài đặt** nếu chưa có.
2. **Email liên hệ**: email nhận thông báo từ nhà cấp chứng chỉ, ví dụ khi chứng chỉ sắp hết hạn.
3. **Lưu** để lưu email.

Sau đó quay lại trang Nginx, nhấn **Cài đặt SSL** ở từng tên miền trong **Cấu hình miền chính** và xác nhận. EzySupport sẽ xin chứng chỉ cho tên miền và tự động chuyển mọi truy cập HTTP sang HTTPS. Khi hoàn tất, website của bạn chạy tại `https://example.com` và trang quản trị tại `https://admin.example.com`.

#Thêm tên miền phụ

Nếu website có thêm tên miền khác (ví dụ `shop.example.com`), bạn quản lý chúng trong phần **Cấu hình miền phụ** ở cuối trang Nginx.

![Cấu hình miền phụ](/api/v1/media/f1df20e366a3e1678d5de0e2e3a36bf59e83e55ad58f7b165233493f2ba07282.png)

1. **Thêm**: thêm một tên miền phụ mới trong **Cài đặt tên miền**. Sau khi lưu, bạn được đưa trở lại trang Nginx.
2. Biểu tượng bánh răng: mở hộp thoại cấu hình Nginx của tên miền đó.
3. Biểu tượng thùng rác: xoá tên miền phụ sau khi xác nhận.

Hộp thoại cấu hình của một tên miền phụ hoạt động giống phần cấu hình miền chính:

![Cấu hình Nginx của một tên miền phụ](/api/v1/media/e8360e7d56c1681a020b50da23ce5952e393aa2de410b3cb5fc1b54c99db60a2.png)

1. Nội dung cấu hình Nginx của tên miền, được tạo sẵn từ **Mẫu cấu hình miền phụ**.
2. **Lưu** cấu hình.
3. **Cài đặt SSL** cho tên miền sau khi đã kiểm tra và tải lại Nginx.

#Một số lưu ý

- Sau khi trỏ tên miền, hãy đợi DNS cập nhật (thường khoảng 5 phút) trước khi cài SSL, nếu không Certbot sẽ không xác minh được tên miền.
- Luôn nhấn **Kiểm tra** trước khi **Tải lại** Nginx. Nếu cấu hình có lỗi, hãy sửa trước khi tải lại để website không bị gián đoạn.
- Chỉ cài SSL sau khi đã tải lại Nginx với cấu hình mới của tên miền.

Nếu gặp khó khăn trong quá trình cài đặt, bạn có thể nhắn tin cho [Fanpage](https://www.facebook.com/youngmonkeys.org/) chính thức của Young Monkeys để được hỗ trợ.
