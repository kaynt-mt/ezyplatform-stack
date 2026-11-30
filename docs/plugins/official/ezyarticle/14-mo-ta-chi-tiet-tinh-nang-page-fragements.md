<!--
Mirrored from official marketplace documentation.
Source: https://ezyplatform.com/market/items/ezyarticle/docs/mo-ta-chi-tiet-tinh-nang-page-fragements
API: https://ezyplatform.com/api/v1/projects/ezyarticle/docs/mo-ta-chi-tiet-tinh-nang-page-fragements/markdown?lang=vi
Plugin: ezyarticle | Fetched: 2026-11-30 | Lang: vi
Do not edit by hand — rerun target/mirror_official_docs.py to refresh.
-->

# Mô tả chi tiết tính năng Page Fragements

**Page Fragment** là tính năng cho phép chia giao diện website thành các thành phần nhỏ có thể quản lý độc lập. Thay vì phải chỉnh sửa toàn bộ template hoặc trang web, người dùng có thể thay đổi từng phần giao diện riêng lẻ như header, banner, sidebar, footer hoặc các khối nội dung khác.
Thông qua Page Fragment, EzyPlatform hỗ trợ xây dựng giao diện linh hoạt hơn, cho phép tái sử dụng các thành phần giao diện ở nhiều trang khác nhau, đồng thời giảm đáng kể chi phí tùy biến và bảo trì website.
Để truy cập tính năng này, vào menu Pages → Page Fragments.
![Screenshot 2026-06-02 162435.png](/api/v1/media/c16dd42bf4681c21acbd2787b9400cf7beb5c6c05d1287610c97ed74f0770281.png)
#Page Fragment là gì?
Page Fragment là một phần giao diện độc lập có thể được nhúng vào các trang hoặc template khác.
Ví dụ:
- Header website
- Footer website
- Banner trang chủ
- Khối giới thiệu doanh nghiệp
- Sidebar bài viết
- Form đăng ký nhận tin
- Khối quảng cáo
Một Page Fragment có thể được sử dụng ở nhiều vị trí khác nhau trên website. Khi chỉnh sửa Fragment, tất cả các nơi đang sử dụng Fragment đó sẽ được cập nhật theo.

#Lợi ích của Page Fragment
- Tái sử dụng giao diện: Cho phép sử dụng cùng một thành phần giao diện trên nhiều trang khác nhau mà không cần sao chép mã nguồn.
- Quản lý tập trung: Chỉ cần chỉnh sửa một lần để cập nhật cho toàn bộ website.
- Tùy biến nhanh: Người quản trị có thể thay đổi giao diện mà không cần chỉnh sửa trực tiếp vào Theme hoặc Plugin.
- Hỗ trợ phát triển giao diện linh hoạt: Cho phép xây dựng website theo mô hình các khối thành phần (component-based design), giúp dễ dàng mở rộng và bảo trì.

#Cấu trúc của một Page Fragment
Mỗi Page Fragment thường bao gồm các thành phần sau:

<table>
    <thead>
        <tr>
            <th>Thành phần</th>
            <th>Chức năng</th>
        </tr>
    </thead>
    <tbody>
        <tr>
            <td>content.html</td>
            <td>Nội dung HTML chính của Fragment.</td>
        </tr>
        <tr>
            <td>head.html</td>
            <td>CSS, meta tag hoặc tài nguyên cần đưa vào phần &lt;head&gt;.</td>
        </tr>
        <tr>
            <td>foot.html</td>
            <td>JavaScript hoặc mã cần tải cuối trang.</td>
        </tr>
        <tr>
            <td>meta.json</td>
            <td>Thông tin cấu hình của Fragment.</td>
        </tr>
    </tbody>
</table>

Ví dụ:
```text
page-fragments/
└── common/
    └── header/
        ├── content.html
        ├── head.html
        ├── foot.html
        └── meta.json
```
Trong đó:
```json
{
  "title": "Common Header",
  "contentType": "HTML",
  "status": "DRAFT"
}
```
là thông tin mô tả Fragment.

#Quản lý Page Fragment
Tại màn hình Page Fragments, người dùng có thể:

- Tạo Fragment mới.

- Chỉnh sửa Fragment hiện có.
![Screenshot 2026-06-02 163625.png](/api/v1/media/9e66665d58be3150c1c56bd4e4066972b7c062e2ec221fffd8af7704eed907e4.png)
- Xem lịch sử thay đổi.
![Screenshot 2026-06-02 163731.png](/api/v1/media/6a5dc9c693851b71c93c10c8033064fe4a04efd535a6bf9c5b568fa8aa501fd6.png)
- Xuất bản (Publish) Fragment.
- Đồng bộ Fragment với Visual Studio Code Extension.
- Tổ chức Fragment theo nhóm hoặc thư mục chức năng.

#Sử dụng Page Fragment trong giao diện

Sau khi được đăng ký trong hệ thống, Fragment có thể được gọi từ Theme hoặc Template để hiển thị trên website. Ví dụ một website có thể chia thành các Fragment:
```text
Trang chủ
├── Header
├── Hero Banner
├── Giới thiệu
├── Sản phẩm nổi bật
├── Tin tức mới nhất
└── Footer
```

Mỗi phần trên là một Fragment độc lập và có thể được chỉnh sửa riêng mà không ảnh hưởng đến các phần khác.

# Một số trường hợp sử dụng phổ biến
- Header dùng chung: Sử dụng cho toàn bộ website.
- Footer dùng chung: Hiển thị thông tin liên hệ, bản quyền và liên kết nhanh.
- Banner theo chiến dịch: Cho phép thay đổi banner theo từng chương trình marketing mà không cần chỉnh sửa Theme.
- Khối CTA (Call To Action): Tạo các nút đăng ký, liên hệ hoặc mua hàng có thể tái sử dụng trên nhiều trang.
- Sidebar bài viết: Hiển thị danh mục, bài viết liên quan hoặc quảng cáo.

#Vai trò của Page Fragment trong quản lý giao diện

Page Fragment là nền tảng giúp EzyPlatform triển khai mô hình giao diện linh hoạt và có khả năng tái sử dụng cao. Thông qua việc phân tách giao diện thành các thành phần nhỏ:

- Giảm sự phụ thuộc vào mã nguồn Theme.
- Dễ dàng tùy biến giao diện theo từng khách hàng.
- Tăng khả năng tái sử dụng các thành phần giao diện.
- Giảm thời gian phát triển website mới.
- Hỗ trợ quản lý giao diện tập trung từ trang quản trị.

Nhờ đó, quản trị viên có thể xây dựng và duy trì giao diện website nhanh chóng mà không cần thay đổi trực tiếp cấu trúc Theme hoặc Plugin.

#Lưu ý
- Nên đặt tên Fragment theo nhóm chức năng để dễ quản lý.
- Hạn chế tạo Fragment quá lớn hoặc chứa quá nhiều chức năng khác nhau.
- Các Fragment dùng chung như Header hoặc Footer cần được kiểm tra kỹ trước khi Publish vì sẽ ảnh hưởng đến toàn bộ website.
- Nên sử dụng kết hợp với Template Explorer để theo dõi mối liên hệ giữa Fragment và Theme.