<!--
Mirrored from official marketplace documentation.
Source: https://ezyplatform.com/market/items/ezysupport/docs/huong-dan-su-dung-tinh-nang-can-bang-tai-voi-ezysupport
API: https://ezyplatform.com/api/v1/projects/ezysupport/docs/huong-dan-su-dung-tinh-nang-can-bang-tai-voi-ezysupport/markdown?lang=vi
Plugin: ezysupport | Fetched: 2026-11-30 | Lang: vi
Do not edit by hand — rerun target/mirror_official_docs.py to refresh.
-->

# Hướng dẫn sử dụng tính năng cân bằng tải với EzySupport

Tính năng Cân bằng tải của EzySupport giúp bạn quản lý Nginx (máy chủ web đứng trước EzyPlatform, nhận truy cập từ tên miền và chuyển tới ứng dụng) và Certbot (công cụ cấp chứng chỉ SSL miễn phí) ngay trong trang quản trị, không cần đăng nhập vào máy chủ để gõ lệnh. Bài viết này giới thiệu từng phần của tính năng. Nếu bạn đang cần gắn tên miền cho website, hãy làm theo [Hướng dẫn sử dụng tính năng cài đặt tên miền với EzySupport](/market/items/ezysupport/docs/huong-dan-su-dung-tinh-nang-cai-dat-ten-mien-voi-ezysupport).

#Mở tính năng cân bằng tải

Trong trang quản trị, chọn **EzySupport → Cân bằng tải**. Trang này có hai mục: **Nginx** và **Certbot**.

![Menu Cân bằng tải trong EzySupport](/api/v1/media/02ea8f36b941977b978a33b56f3538158bf653f625e050ed07d4c0c57a881589.png)

#Trang Nginx

Trang **Nginx** gồm các phần: trạng thái và thao tác nhanh, các cấu hình chung, trang bảo trì, cấu hình miền chính và cấu hình miền phụ.

##Cài đặt, kiểm tra và tải lại Nginx

Phần đầu trang cho biết trạng thái Nginx và các thao tác bạn dùng thường xuyên nhất.

![Trạng thái và thao tác nhanh](/api/v1/media/245918ad149d078d9a6dd90a72718efc3bf4dee06e4767e2fb92f0d2f716ad00.png)

1. **Cài đặt Nginx**: cho biết Nginx đã được cài trên máy chủ hay chưa. Nếu chưa, nhấn **Cài đặt** để EzySupport cài Nginx giúp bạn.
2. **Kiểm tra**: kiểm tra toàn bộ cấu hình Nginx và hiển thị kết quả. Hãy nhấn nút này mỗi khi bạn thay đổi cấu hình.
3. **Tải lại**: tải lại Nginx để áp dụng cấu hình mới mà không làm gián đoạn website. Chỉ tải lại khi bước kiểm tra không báo lỗi.

##Các cấu hình chung

Phần **Các cấu hình chung** quyết định nơi lưu cấu hình và nội dung mặc định cho các tên miền mới.

![Các cấu hình chung](/api/v1/media/8fd2374f4285ce1e68ae8accd48675845fbab4db9f776e7ee7f643e01b8253f2.png)

1. **Đường dẫn thư mục Nginx**: thư mục cài đặt Nginx trên máy chủ, mặc định là `/etc/nginx`.
2. **Mẫu cấu hình Nginx**: nội dung mặc định cho cấu hình của tên miền website và trang quản trị. `${domain}` được thay bằng tên miền, `${serverPort}` được thay bằng cổng của ứng dụng.
3. **Mẫu cấu hình miền phụ**: nội dung mặc định cho cấu hình của các tên miền phụ.
4. **Lưu** để áp dụng.

##Trang bảo trì

Phần **Trang bảo trì** cho phép thay trang lỗi 502 của Nginx bằng một màn hình thông báo bảo trì thân thiện khi EzyPlatform đang khởi động lại. Xem hướng dẫn chi tiết tại [Hướng dẫn cấu hình màn hình thông báo bảo trì EzyPlatform với EzySupport](/market/items/ezysupport/docs/huong-dan-cau-hinh-man-hinh-thong-bao-bao-tri-ezyplatform-voi-ezysupport).

##Cấu hình miền chính

Phần **Cấu hình miền chính** chứa cấu hình Nginx của tên miền trang quản trị và tên miền website. Hai tên miền này được lấy từ **Đường dẫn Admin** và **Đường dẫn website** mà bạn khai báo trong **Bảng điều khiển**.

![Cấu hình miền chính](/api/v1/media/481709a0d056722ca61884bbc2d2a5adb1dd5bf9acdac4df0dd4a4d3f007668c.png)

1. Cấu hình Nginx của tên miền trang quản trị. Nếu tên miền đã có cấu hình, nhấn **Thay đổi** để mở ô chỉnh sửa.
2. **Lưu**: ghi cấu hình vào Nginx sau khi bạn xác nhận.
3. **Cài đặt SSL**: dùng Certbot để cài chứng chỉ HTTPS cho tên miền và tự động chuyển HTTP sang HTTPS.
4. **Thêm trang bảo trì**: gắn màn hình bảo trì vào cấu hình của tên miền.
5. Cấu hình Nginx của tên miền website, với các nút tương tự.

##Cấu hình miền phụ

Phần **Cấu hình miền phụ** liệt kê các tên miền khác của website, được quản lý trong **Cài đặt tên miền**.

![Cấu hình miền phụ](/api/v1/media/267280f8f53cc73f348bafb8ec502801cbe1f9a77553f2c6c85cf2081f13c847.png)

1. **Thêm**: thêm một tên miền phụ.
2. Biểu tượng bánh răng: mở hộp thoại cấu hình Nginx của tên miền, với các nút **Lưu**, **Cài đặt SSL** và **Thêm trang bảo trì** như ở cấu hình miền chính.
3. Biểu tượng thùng rác: xoá tên miền phụ sau khi xác nhận.

Biểu tượng con mắt và biểu tượng bút ở giữa dùng để xem và sửa thông tin của tên miền trong **Cài đặt tên miền**.

#Trang Certbot

Trang **Certbot** quản lý công cụ cấp chứng chỉ SSL.

![Trang Certbot](/api/v1/media/77254e99312f99c0a9c3013dcd935889913ce2e44a45e74bdd7b1cc8c9252aa4.png)

1. **Cài đặt Certbot**: cho biết Certbot đã được cài hay chưa. Nếu chưa, nhấn **Cài đặt**.
2. **Email liên hệ**: email nhận thông báo từ nhà cấp chứng chỉ, ví dụ khi chứng chỉ sắp hết hạn. Bạn cần khai báo email này trước khi cài SSL cho tên miền.
3. **Lưu** để lưu email.

#Một số lưu ý

- Luôn nhấn **Kiểm tra** trước khi **Tải lại** Nginx.
- Chỉ nhấn **Cài đặt SSL** sau khi tên miền đã trỏ về máy chủ và Nginx đã được tải lại với cấu hình của tên miền đó.
- Nếu website không truy cập được, hãy kiểm tra lần lượt: bản ghi DNS của tên miền, kết quả **Kiểm tra** Nginx, chứng chỉ SSL và trạng thái của EzyPlatform.
