<!--
Mirrored from official marketplace documentation.
Source: https://ezyplatform.com/market/items/ezyarticle/docs/mo-ta-chi-tiet-tinh-nang-template-explorer
API: https://ezyplatform.com/api/v1/projects/ezyarticle/docs/mo-ta-chi-tiet-tinh-nang-template-explorer/markdown?lang=vi
Plugin: ezyarticle | Fetched: 2026-11-30 | Lang: vi
Do not edit by hand — rerun target/mirror_official_docs.py to refresh.
-->

# Mô tả chi tiết tính năng Template Explorer

**Template Explorer** là công cụ quản lý file template trực quan trong EzyPlatform, cho phép người dùng duyệt, tổ chức và quản lý toàn bộ các file template của hệ thống theo cấu trúc thư mục phân cấp (plugin → module → thư mục con → file).
Ngoài chức năng xem cấu trúc thư mục và nội dung file, Template Explorer còn giúp quản lý cấu trúc giao diện của website thông qua hệ thống template. Người dùng có thể nhanh chóng xác định các template đang được sử dụng, tùy chỉnh giao diện theo nhu cầu và tái sử dụng các mẫu template có sẵn để xây dựng trang web mới mà không cần thiết kế lại từ đầu.
Để truy cập Template Explorer, vào menu Pages ở thanh điều hướng bên trái, sau đó chọn Template Explorer.
![Screenshot 2026-06-01 141654.png](/api/v1/media/679588f02dcf8350ead3b79111cb435dae2180319da5232e1ef3e0e074c84501.png)
#Giao diện chính
Khi mở Template Explorer, màn hình hiển thị bảng Folder And File List — danh sách toàn bộ thư mục và file được tổ chức theo ba nhóm plugin chính:
<div class="table-responsive">
    <table class="table table-bordered table-striped">
        <thead>
            <tr>
                <th>Nhóm</th>
                <th>Mô tả</th>
            </tr>
        </thead>
        <tbody>
            <tr>
                <td><strong>Theme</strong></td>
                <td>Chứa các template giao diện (theme) của hệ thống.</td>
            </tr>
            <tr>
                <td><strong>Web Plugin</strong></td>
                <td>Chứa các template dùng cho phía người dùng cuối (frontend).</td>
            </tr>
            <tr>
                <td><strong>Admin Plugin</strong></td>
                <td>Chứa các template dùng cho trang quản trị (Backend/Admin).</td>
            </tr>
        </tbody>
    </table>
</div>
Mỗi nhóm được đánh dấu bằng nhãn **Plugin** ở cột bên phải, kèm theo số phiên bản của từng module.
![Screenshot 2026-06-01 144605.png](/api/v1/media/22aece3996338a876ac67f328c25a4dd3be87f3f81d2d3f050d902afb5f40475.png)

#Cấu trúc thư mục
Mỗi module có cấu trúc thư mục riêng biệt tùy theo chức năng — không phải module nào cũng có đủ ba thư mục `messages/`, `static/`, `templates/`. Hệ thống chỉ tạo những thư mục thực sự cần thiết cho module đó.
<div class="table-responsive">
    <table class="table table-bordered table-striped">
        <thead>
            <tr>
                <th>Thư mục</th>
                <th>Chức năng</th>
            </tr>
        </thead>
        <tbody>
            <tr>
                <td><strong>messages/</strong></td>
                <td>Chứa các file ngôn ngữ / i18n (<code>.properties</code>).</td>
            </tr>
            <tr>
                <td><strong>static/</strong></td>
                <td>Chứa các file tĩnh: CSS, JavaScript, hình ảnh.</td>
            </tr>
            <tr>
                <td><strong>templates/</strong></td>
                <td>Chứa các file template HTML/view để render giao diện.</td>
            </tr>
        </tbody>
    </table>
</div>
![Screenshot 2026-06-01 145913.png](/api/v1/media/25ccc9f00e2b2b071620872ad2a913f521262944e8c8ea6120c2e0d99d13f262.png)

## Theme
![Screenshot 2026-06-01 181657.png](/api/v1/media/4702f01eeac8273e64a04f5d91c45e2853642d5a4e557befaace1ef5cabe14d6.png)
Theme là nơi chứa toàn bộ giao diện của website. Trong ví dụ trên, theme Freestyle có cấu trúc như sau:
<table class="table table-bordered">
    <thead>
        <tr>
            <th>Thư mục/File</th>
            <th>Chức năng</th>
        </tr>
    </thead>
    <tbody>
        <tr>
            <td><code>messages/</code></td>
            <td>Chứa các file ngôn ngữ (i18n).</td>
        </tr>
        <tr>
            <td><code>messages.properties</code></td>
            <td>Ngôn ngữ mặc định của theme.</td>
        </tr>
        <tr>
            <td><code>messages_vi.properties</code></td>
            <td>Bản dịch tiếng Việt của theme.</td>
        </tr>
        <tr>
            <td><code>static/</code></td>
            <td>Chứa tài nguyên tĩnh.</td>
        </tr>
        <tr>
            <td><code>static/css/</code></td>
            <td>Các file CSS.</td>
        </tr>
        <tr>
            <td><code>static/images/</code></td>
            <td>Hình ảnh của giao diện.</td>
        </tr>
        <tr>
            <td><code>static/js/</code></td>
            <td>Các file JavaScript.</td>
        </tr>
        <tr>
            <td><code>templates/</code></td>
            <td>Chứa các template hiển thị giao diện.</td>
        </tr>
        <tr>
            <td><code>templates/account/</code></td>
            <td>Template liên quan đến tài khoản người dùng.</td>
        </tr>
        <tr>
            <td><code>templates/fragments/</code></td>
            <td>Các thành phần giao diện dùng chung (header, footer, menu...).</td>
        </tr>
        <tr>
            <td><code>templates/orders/</code></td>
            <td>Template liên quan đến đơn hàng.</td>
        </tr>
        <tr>
            <td><code>templates/pages/</code></td>
            <td>Template cho các trang nội dung.</td>
        </tr>
        <tr>
            <td><code>templates/posts/</code></td>
            <td>Template cho bài viết.</td>
        </tr>
        <tr>
            <td><code>page.html</code></td>
            <td>Template trang mặc định của theme.</td>
        </tr>
    </tbody>
</table>
**Vai trò của Theme**
Theme quyết định:
- Bố cục giao diện website.
- Màu sắc và phong cách hiển thị.
- Header, Footer, Menu.
- Trang bài viết, trang sản phẩm, trang nội dung.
- Các thành phần giao diện dùng chung.
- Tái sử dụng các template giao diện có sẵn để xây dựng nhanh các trang mới.
Mọi thay đổi trong Theme sẽ ảnh hưởng trực tiếp đến giao diện website.

##Web Plugin
![Screenshot 2026-06-01 182017.png](/api/v1/media/df9a5de4fcc2d7a9c562a854ece40d743447d0831d62abbb6d5d6fa42f33e957.png)
Web Plugin chứa các thành phần hoạt động ở phía người dùng cuối (Frontend). Ví dụ trong hệ thống:

<table>
    <thead>
        <tr>
            <th>Plugin</th>
            <th>Chức năng</th>
        </tr>
    </thead>
    <tbody>
        <tr>
            <td>ECommerce</td>
            <td>Chức năng thương mại điện tử.</td>
        </tr>
        <tr>
            <td>EzyArticle</td>
            <td>Quản lý bài viết và blog.</td>
        </tr>
        <tr>
            <td>EzyMail</td>
            <td>Chức năng email.</td>
        </tr>
        <tr>
            <td>EzySeo</td>
            <td>Hỗ trợ SEO.</td>
        </tr>
        <tr>
            <td>EzySupport</td>
            <td>Hệ thống hỗ trợ khách hàng.</td>
        </tr>
        <tr>
            <td>Graphql</td>
            <td>Cấu hình GraphQL API.</td>
        </tr>
    </tbody>
</table>

Mỗi plugin có thể chứa các thư mục:

<table>
    <thead>
        <tr>
            <th>Thư mục</th>
            <th>Chức năng</th>
        </tr>
    </thead>
    <tbody>
        <tr>
            <td>messages/</td>
            <td>File ngôn ngữ.</td>
        </tr>
        <tr>
            <td>static/</td>
            <td>CSS, JS, hình ảnh.</td>
        </tr>
        <tr>
            <td>templates/</td>
            <td>Template giao diện frontend.</td>
        </tr>
    </tbody>
</table>

**Một số trường hợp đặc biệt**
- EzyMail: Hiển thị `No Files Or Folders`
 - Điều này có nghĩa plugin hiện chưa có file tùy chỉnh nào trong Template Explorer và đang sử dụng giao diện mặc định được đóng gói bên trong plugin.
- EzySeo chỉ có: `static/`
 - Do plugin này chủ yếu cung cấp CSS và JavaScript phục vụ SEO nên không cần template giao diện riêng.
- Graphql có thêm thư mục: `graphql.properties`
 - Đây là thư mục cấu hình GraphQL đặc thù, không phải cấu trúc chuẩn của các plugin thông thường.\

**Vai trò của Web Plugin**
Web Plugin chịu trách nhiệm:
- Hiển thị dữ liệu cho người dùng.
- Render giao diện frontend.
- Cung cấp các chức năng như bài viết, sản phẩm, SEO, hỗ trợ khách hàng,...
- Mở rộng tính năng của website.
- **Tái sử dụng các template** chức năng đã được xây dựng sẵn.
- Tùy biến giao diện từng module mà không cần thay đổi mã nguồn của plugin.
Các thay đổi trong Web Plugin chỉ ảnh hưởng tới giao diện và trải nghiệm của người dùng cuối.

##Admin Plugin
![Screenshot 2026-06-01 182206.png](/api/v1/media/e8cb5612d2d8876722dbc600309cd7733aa693d3ec34bd90ee45882f3db6099d.png)
![Screenshot 2026-06-01 182224.png](/api/v1/media/ba230bab414e3539b553910cd52a74e13840e3832f936f528c51b93892f6b4dc.png)
Admin Plugin chứa các thành phần phục vụ cho trang quản trị hệ thống. Các plugin thường gặp:

<table>
    <thead>
        <tr>
            <th>Plugin</th>
            <th>Chức năng</th>
        </tr>
    </thead>
    <tbody>
        <tr>
            <td>ECommerce</td>
            <td>Quản trị thương mại điện tử.</td>
        </tr>
        <tr>
            <td>EzyArticle</td>
            <td>Quản lý nội dung và bài viết.</td>
        </tr>
        <tr>
            <td>EzyMail</td>
            <td>Quản lý email.</td>
        </tr>
        <tr>
            <td>EzySeo</td>
            <td>Cấu hình SEO.</td>
        </tr>
        <tr>
            <td>EzySupport</td>
            <td>Quản lý hỗ trợ khách hàng.</td>
        </tr>
        <tr>
            <td>Freestyle</td>
            <td>Quản lý theme Freestyle trong Admin.</td>
        </tr>
        <tr>
            <td>Graphql</td>
            <td>Quản lý cấu hình GraphQL.</td>
        </tr>
    </tbody>
</table>

Cấu trúc phổ biến:
<table>
    <thead>
        <tr>
            <th>Thư mục</th>
            <th>Chức năng</th>
        </tr>
    </thead>
    <tbody>
        <tr>
            <td>messages/</td>
            <td>File ngôn ngữ cho trang quản trị.</td>
        </tr>
        <tr>
            <td>static/</td>
            <td>CSS, JS và tài nguyên quản trị.</td>
        </tr>
        <tr>
            <td>templates/</td>
            <td>Template giao diện Admin.</td>
        </tr>
        <tr>
            <td>scripts/</td>
            <td>Các script xử lý dành cho Admin.</td>
        </tr>
    </tbody>
</table>

Một số plugin còn có thêm các thư mục riêng theo chức năng. Ví dụ:

```text
ECommerce/
├── ecommerce/
├── messages/
├── scripts/
├── static/
└── templates/
```

**Vai trò của Admin Plugin**

Admin Plugin chịu trách nhiệm:
- Hiển thị giao diện quản trị.
- Quản lý dữ liệu hệ thống.
- Cấu hình các plugin.
- Cung cấp các màn hình quản trị cho quản trị viên.
Các thay đổi trong Admin Plugin chỉ ảnh hưởng đến khu vực quản trị và không tác động trực tiếp tới giao diện người dùng.

##Vai trò của Template Explorer trong quản lý giao diện
![Screenshot 2026-06-02 160342.png](/api/v1/media/3729e3a9ec02c59aa87a279f56ed577bb075ef01c59ca4a1b2cdd7bccbe58697.png)
Template Explorer không chỉ là công cụ duyệt file mà còn là trung tâm quản lý cấu trúc giao diện của hệ thống. Thông qua Template Explorer, quản trị viên có thể:

- Xác định chính xác template đang được sử dụng cho từng chức năng.
- Theo dõi mối liên hệ giữa Theme và các Plugin.
- Tái sử dụng các template hiện có để xây dựng trang mới hoặc triển khai website mới nhanh hơn.
![Screenshot 2026-06-02 160428.png](/api/v1/media/6a8bbf8c96e263a85dac5e8f580156d9fcd0188a198c3009bc899c2bbdf1c60e.png)
- Chuẩn hóa cấu trúc giao diện giữa nhiều dự án khác nhau.
- Hỗ trợ bảo trì, nâng cấp và kiểm soát phiên bản template dễ dàng hơn.

Nhờ cơ chế tổ chức theo plugin và thư mục phân cấp, Template Explorer giúp việc quản lý giao diện trở nên trực quan, giảm thời gian phát triển và tăng khả năng tái sử dụng các thành phần giao diện trong toàn bộ hệ thống EzyPlatform.

#Thao tác trong Template Explorer
Mở rộng / Thu gọn thư mục

- Nhấn biểu tượng − bên trái tên nhóm/thư mục để thu gọn.
- Nhấn biểu tượng + để mở rộng và xem các thư mục con bên trong.
- Nút ^ (mũi tên lên) ở góc phải bảng Folder And File List dùng để thu gọn toàn bộ danh sách.

Xem nội dung file
- Nhấn trực tiếp vào tên file để mở popup hiển thị nội dung file ngay trong trình duyệt — không cần tải về hay dùng editor ngoài.

Tìm kiếm file
![Screenshot 2026-06-23 144041.png](/api/v1/media/2af84d759443b660fb7bae77a5300349c5c7448be66a7d573e9d6f8743bb17c3.png)
- Template Explorer hỗ trợ hai bộ lọc tìm kiếm nằm ngay trên bảng Folder And File List:
<table style="width:100%; border-collapse: collapse; font-family: Arial, sans-serif;">
  <thead>
    <tr style="background-color:#f5f5f5;">
      <th style="border:1px solid #ddd; padding:10px; text-align:left;">
        Ô tìm kiếm
      </th>
      <th style="border:1px solid #ddd; padding:10px; text-align:left;">
        Chức năng
      </th>
    </tr>
  </thead>

  <tbody>
    <tr>
      <td style="border:1px solid #ddd; padding:10px;">
        File Name
      </td>
      <td style="border:1px solid #ddd; padding:10px;">
        Lọc file theo tên — nhập từ khóa để thu hẹp danh sách, 
        chỉ hiển thị các file có tên khớp.
      </td>
    </tr>

    <tr>
      <td style="border:1px solid #ddd; padding:10px;">
        File Content
      </td>
      <td style="border:1px solid #ddd; padding:10px;">
        Lọc file theo nội dung bên trong — hệ thống sẽ tìm và trả về 
        các file chứa từ khóa nhập vào.
      </td>
    </tr>
  </tbody>
</table>
- Hai bộ lọc này hoạt động độc lập, giúp nhanh chóng định vị file cần chỉnh sửa mà không cần duyệt thủ công qua toàn bộ cây thư mục.

Số phiên bản (Version)
- Mỗi module hiển thị số phiên bản ở cột bên phải (ví dụ: 1.0.6 với EzyArticle). Đây là phiên bản của plugin tương ứng, giúp kiểm soát việc cập nhật template khi nâng cấp hệ thống.

#Lưu ý quan trọng

- Cấu trúc thư mục mỗi module là khác nhau — không nên giả định module nào cũng có đủ `messages/`, `static/`, `templates/`.
- Module hiển thị "No Files Or Folders" nghĩa là đang dùng template mặc định từ code; có thể thêm file tùy chỉnh vào nếu cần ghi đè.
- Không xóa hoặc đổi tên các thư mục chuẩn đang có — hệ thống phụ thuộc vào tên thư mục để load đúng file.
- Khi chỉnh sửa file trong templates/, nên sao lưu bản gốc trước để có thể khôi phục nếu cần.
- File messages.properties là file ngôn ngữ mặc định (tiếng Anh); luôn duy trì đủ các key trong file này trước khi thêm file ngôn ngữ khác.
- Khi dịch sang tiếng Việt (messages_vi.properties), chỉ cần khai báo các key cần ghi đè — key nào không có trong file ngôn ngữ phụ sẽ tự động fallback về file mặc định.
- Thay đổi trong Web Plugin chỉ ảnh hưởng đến giao diện người dùng; thay đổi trong Admin Plugin chỉ ảnh hưởng đến trang quản trị.
- Sau khi chỉnh sửa template, có thể cần xóa cache hoặc restart server để các thay đổi có hiệu lực.