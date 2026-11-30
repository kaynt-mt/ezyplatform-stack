<!--
Mirrored from official marketplace documentation.
Source: https://ezyplatform.com/market/items/ecommerce/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-cac-bo-suu-tap
API: https://ezyplatform.com/api/v1/projects/ecommerce/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-cac-bo-suu-tap/markdown?lang=vi
Plugin: ecommerce | Fetched: 2026-11-30 | Lang: vi
Do not edit by hand — rerun target/mirror_official_docs.py to refresh.
-->

# Mô tả chi tiết tính năng quản lý các bộ sưu tập

Bộ sưu tập (collection) là cách nhóm sản phẩm theo một chủ đề, một mùa hay một chiến dịch, ví dụ "HOBB PRE-FALL '26 COLLECTION | THE LIMINAL FIELD", thay vì theo chủng loại như danh mục (Áo, Váy, Phụ kiện...). Một bộ sưu tập có thể gom sản phẩm từ nhiều danh mục khác nhau, kèm ảnh bìa, đoạn giới thiệu và bộ ảnh lookbook riêng. Trong E-Commerce, bộ sưu tập chính là một danh mục sản phẩm có **Loại** là **Bộ sưu tập**, nên bạn quản lý nó ngay trong menu **E-Commerce** > **Các danh mục sản phẩm**.

Bài viết này dùng website thời trang [hobb.vn](https://hobb.vn) (chạy theme **Fashion**) làm ví dụ: trước hết là những nơi bộ sưu tập xuất hiện trên website, sau đó là cách tạo và cấu hình bộ sưu tập trong trang quản trị để có được kết quả đó. Các thao tác chung của danh mục (danh mục cha/con, thứ tự hiển thị, mở danh mục...) được mô tả kỹ ở bài [Mô tả chi tiết tính năng quản lý các danh mục sản phẩm](/market/items/ecommerce/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-cac-danh-muc-san-pham).

# Bộ sưu tập trên website

Theme Fashion đưa bộ sưu tập lên bốn vị trí: banner trang chủ, menu **Các bộ sưu tập**, trang danh sách bộ sưu tập và trang chi tiết của từng bộ sưu tập. Mỗi vị trí lấy dữ liệu từ một phần cấu hình khác nhau trong trang quản trị, được ghi chú ngay bên dưới từng ảnh.

## Banner trang chủ

![Banner trang chủ hobb.vn lấy từ bộ sưu tập nổi bật](/api/v1/media/3413400bddf4f4b82823e987173e8069baee988cd6c858cd22a71cc7af3f4d9d.png)

1. Slide banner: mỗi ảnh trong phần **Các đa phương tiện** của các bộ sưu tập (và danh mục) có trạng thái **Nổi bật** hoặc **Nổi bật và hiển thị** là một slide. Khi khách nhấn vào slide, website mở **Mở URL** nếu bạn đã nhập, nếu không thì mở danh mục ở trường **Mở danh mục**, còn để trống cả hai thì mở chính bộ sưu tập đó.

Khi bật cài đặt **Hiển thị tên bộ sưu tập chính**, slide còn hiện tiêu đề, phụ đề và nút "Khám phá". Tiêu đề và phụ đề được tách từ **Tên hiển thị** theo dấu `|`, ví dụ "VEIL OF STARDUST | Holiday '24 Collection" cho tiêu đề "VEIL OF STARDUST" và phụ đề "Holiday '24 Collection". Hobb.vn đang tắt cài đặt này vì chữ đã nằm sẵn trong ảnh.

## Menu các bộ sưu tập

![Menu Các bộ sưu tập trên hobb.vn](/api/v1/media/75c19637c4f98ed235442147cf6fb4da6afab746df9a937e5a9511c926413f70.png)

1. **Các bộ sưu tập**: mở trang danh sách tất cả bộ sưu tập (`/product-collections`).
2. Danh sách thả xuống: các bộ sưu tập không có danh mục cha và đang ở trạng thái **Hiển thị**, **Hiển thị trên menu** hoặc **Nổi bật và hiển thị**, mỗi dòng là **Tên hiển thị** và dẫn tới trang chi tiết của bộ sưu tập đó.

## Trang danh sách bộ sưu tập

![Trang Các bộ sưu tập trên hobb.vn](/api/v1/media/ca38007ec183e9f7c7678039fdd350bc361a991035574df4b500f35da9231bb6.png)

1. Mỗi ô là một bộ sưu tập (cùng điều kiện trạng thái như menu), hiển thị ảnh **Băng rôn** của bộ sưu tập; nhấn vào để mở trang chi tiết. Tên bộ sưu tập chỉ hiện dưới ảnh khi bật cài đặt **Hiển thị tên bộ sưu tập**. Trang tải thêm 12 bộ sưu tập mỗi lần khi khách cuộn xuống.

## Trang chi tiết bộ sưu tập

Trang chi tiết có địa chỉ `/product-collections/<Tên>`, trong đó `<Tên>` là trường **Tên** của bộ sưu tập (ví dụ `/product-collections/pre-fall-26-collection`).

![Trang chi tiết bộ sưu tập trên hobb.vn](/api/v1/media/c629e5b68116eee4462a81c1fa34f2df80ff77f7e1832764d02d642781c1e26c.png)

1. **Tên hiển thị** của bộ sưu tập.
2. **Mô tả ngắn**: đoạn giới thiệu câu chuyện của bộ sưu tập, hiển thị đúng định dạng bạn soạn (in đậm, xuống dòng...).
3. **Băng rôn**: ảnh bìa lớn bên phải, đồng thời là ảnh đại diện khi chia sẻ đường dẫn lên mạng xã hội.

Bên dưới phần này là lookbook: lần lượt các ảnh trong **Các đa phương tiện của sản phẩm** của bộ sưu tập (theo thứ tự bạn sắp xếp trong trang quản trị), chỉ lấy sản phẩm đang **Đã xuất bản**, **Sắp ra mắt** hoặc **Ngừng kinh doanh**. Nhấn vào một ảnh của sản phẩm đã xuất bản sẽ mở trang sản phẩm đó.

# Quản lý bộ sưu tập trong trang quản trị

Tất cả nội dung ở trên đều được cấu hình trong menu **E-Commerce** > **Các danh mục sản phẩm** và trang **Cài đặt** của E-Commerce. Phần này đi theo thứ tự bạn thường làm: lọc ra các bộ sưu tập, tạo mới, rồi vào trang chi tiết để thêm sản phẩm và ảnh.

## Danh sách bộ sưu tập

![Danh sách danh mục lọc theo loại Bộ sưu tập](/api/v1/media/a9bdad9fe435af7c32c7b754527a13ebf7643dd05cb5898a2a26edaa0cb2be7e.png)

1. **Thêm mới**: mở form thêm danh mục, dùng để tạo bộ sưu tập mới.
2. **Loại**: chọn **Bộ sưu tập** để chỉ xem các bộ sưu tập. Bạn có thể kết hợp với ô tìm kiếm, **Trạng thái**, **Thứ tự sắp xếp** và **Giới hạn**.
3. **Loại** và **Trạng thái** của từng dòng. Trạng thái quyết định bộ sưu tập xuất hiện ở đâu trên website (xem phần **Trạng thái và vị trí hiển thị** bên dưới).
4. **Các hành động**: xem chi tiết, kích hoạt (chỉ hiện khi đang **Chưa kích hoạt**), sửa và xoá.

## Thêm mới bộ sưu tập

Nhấn **Thêm mới** để mở form **Thêm danh mục sản phẩm**. Ảnh dưới đây điền sẵn ví dụ để minh hoạ, các trường có dấu (*) là bắt buộc.

![Form thêm bộ sưu tập](/api/v1/media/1c0d2f939b868d6fdc2392de96973ffe05b4a64e61ccdd95f1b85aa0483993f7.png)

1. **Tên** và **Tên hiển thị**: **Tên** dùng trên đường dẫn website (`/product-collections/summer-27-collection`), nên viết chữ thường không dấu, nối bằng dấu gạch ngang. **Tên hiển thị** là tên khách nhìn thấy trên menu và trang chi tiết; nếu dùng banner trang chủ có tiêu đề, hãy đặt theo dạng `Tiêu đề | Phụ đề`.
2. **Mô tả ngắn**: đoạn giới thiệu hiển thị trên trang chi tiết bộ sưu tập.
3. **Loại**: chọn **Bộ sưu tập**. Đây là trường quyết định danh mục này là bộ sưu tập.
4. **Biểu tượng** và **Băng rôn**: nhấn **Duyệt** để chọn ảnh trong thư viện. Theme Fashion dùng **Băng rôn** làm ảnh của bộ sưu tập trên trang danh sách và trang chi tiết, nên đừng bỏ trống trường này.
5. **Trạng thái**: chọn nơi bộ sưu tập được hiển thị, ví dụ **Nổi bật và hiển thị** để vừa có trong menu, trang danh sách, vừa đưa ảnh lên banner trang chủ.
6. **Gửi đi**: lưu bộ sưu tập và chuyển sang trang chi tiết.

Ngoài ra form còn có **Cửa hàng** (bắt buộc), **Thứ tự hiển thị**, **Mở danh mục** và **Mở URL**, dùng giống như với danh mục thường. **Mở danh mục** và **Mở URL** quyết định slide banner trang chủ dẫn tới đâu.

## Trang chi tiết bộ sưu tập

Nhấn vào tên hoặc biểu tượng con mắt của một bộ sưu tập để mở trang **Chi tiết danh mục sản phẩm**. Phần đầu trang là thông tin của bộ sưu tập, nút **Sửa** ở cạnh tiêu đề mở form sửa giống form thêm mới.

![Thông tin bộ sưu tập trong trang chi tiết](/api/v1/media/3b8dbb20f610590b14686343fd329addbb154c4cd84a01c07114292d6e1ab650.png)

1. **Tên** và **Tên hiển thị**. Ô chọn ngôn ngữ bên phải cho phép xem và nhập bản dịch tên hiển thị, mô tả cho từng ngôn ngữ của website.
2. **Mô tả ngắn** và **Mô tả nâng cao** (nút **Trình soạn thảo nâng cao** để soạn bài mô tả dài hơn).
3. **Loại**, **Biểu tượng** và **Băng rôn** đã chọn.
4. **Trạng thái** hiện tại của bộ sưu tập.

## Sản phẩm của bộ sưu tập

Phần **Các sản phẩm** liệt kê các sản phẩm thuộc bộ sưu tập. Đây cũng là nguồn ảnh cho lookbook ở bước sau.

![Các sản phẩm thuộc bộ sưu tập](/api/v1/media/5fd6bd0d8f2ec9575e5a170e75db7b6a2a8f14654d3da76ca11c98a2e71d1138.png)

1. **Thêm mới**: chuyển sang danh sách các sản phẩm chưa thuộc bộ sưu tập để chọn thêm, nhấn **Xong** khi thêm xong.
2. **Hành động hàng loạt**: tích chọn nhiều sản phẩm rồi chọn hành động (thêm vào hoặc loại bỏ khỏi bộ sưu tập, giảm giá, xuất bản, xuất file...) và nhấn **Thực thi**.
3. **Các hành động** trên từng sản phẩm: mở trang sản phẩm trên website, sửa sản phẩm và gỡ sản phẩm khỏi bộ sưu tập.

Bạn cũng có thể gắn sản phẩm vào bộ sưu tập từ trang chi tiết sản phẩm, ở dòng **Các danh mục**, bằng cách gõ vài chữ, chọn bộ sưu tập trong danh sách gợi ý rồi nhấn **Thêm**.

## Đa phương tiện của bộ sưu tập

Cuối trang chi tiết là hai nhóm ảnh, tương ứng với banner trang chủ và lookbook trên website.

![Các đa phương tiện và đa phương tiện của sản phẩm](/api/v1/media/70a4a03bc75f492fb7e20095d5d6dbe5f817ecf712ddcbeccfab5facc78461cc.png)

1. **Các đa phương tiện**: ảnh riêng của bộ sưu tập. Nhấn **Thêm mới** để chọn hoặc tải ảnh lên, nhấn dấu × để gỡ ảnh. Với theme Fashion, khi bộ sưu tập ở trạng thái **Nổi bật** hoặc **Nổi bật và hiển thị**, mỗi ảnh ở đây là một slide của banner trang chủ.
2. **Các đa phương tiện của sản phẩm**: ảnh lấy từ phần **Các đa phương tiện** của các sản phẩm trong bộ sưu tập, dùng làm lookbook trên trang chi tiết bộ sưu tập. Kéo thả để sắp xếp thứ tự hiển thị, thứ tự được lưu ngay. Sau khi đã có ảnh được chọn, ảnh đang dùng có dấu × để gỡ, ảnh chưa dùng có dấu + để thêm vào. Muốn có thêm ảnh ở đây, hãy thêm ảnh vào sản phẩm (trang chi tiết sản phẩm, phần **Các đa phương tiện**) hoặc thêm sản phẩm vào bộ sưu tập.

## Trạng thái và vị trí hiển thị

Với theme Fashion, trạng thái của bộ sưu tập quyết định nó xuất hiện ở đâu:

| Trạng thái | Menu và trang danh sách bộ sưu tập | Banner trang chủ |
|---|---|---|
| Chưa kích hoạt, Đã kích hoạt | Không | Không |
| Hiển thị, Hiển thị trên menu | Có | Không |
| Nổi bật | Không | Có |
| Nổi bật và hiển thị | Có | Có |

Trang chi tiết `/product-collections/<Tên>` chỉ mở được khi bộ sưu tập ở trạng thái **Hiển thị**, **Hiển thị trên menu** hoặc **Nổi bật và hiển thị**.

## Cài đặt hiển thị tên bộ sưu tập

Hai cài đặt trong **E-Commerce** > **Cài đặt** điều khiển việc hiện chữ trên ảnh bộ sưu tập, hữu ích khi ảnh của bạn chưa có sẵn tên.

![Cài đặt hiển thị tên bộ sưu tập](/api/v1/media/66b7a0e40e8653e4482ff8ed7d840f3d0ec66ddd8363be1a619ac15e17d521a4.png)

1. **Hiển thị tên bộ sưu tập**: hiện **Tên hiển thị** dưới ảnh của từng bộ sưu tập trên trang danh sách bộ sưu tập.
2. **Hiển thị tên bộ sưu tập chính**: hiện tiêu đề, phụ đề và nút "Khám phá" trên các slide banner trang chủ.

# Lưu ý

- Chuẩn bị ảnh **Băng rôn** dạng dọc, cùng tỉ lệ cho mọi bộ sưu tập để trang danh sách bộ sưu tập đều và đẹp; ảnh trong **Các đa phương tiện** dùng cho banner trang chủ nên là ảnh ngang, khổ lớn.
- Giữ **Tên** (đường dẫn) ổn định sau khi đã công bố bộ sưu tập, vì đổi tên sẽ làm các đường dẫn cũ đã chia sẻ không còn mở được.
- Khi bộ sưu tập hết mùa, chuyển trạng thái từ **Nổi bật và hiển thị** về **Hiển thị** để gỡ khỏi banner trang chủ mà vẫn giữ trong kho lưu trữ bộ sưu tập, hoặc **Chưa kích hoạt** để ẩn hẳn.
- Thêm ảnh lookbook vào sản phẩm trước rồi mới sắp xếp **Các đa phương tiện của sản phẩm**, vì danh sách này chỉ lấy ảnh từ các sản phẩm đang thuộc bộ sưu tập.
