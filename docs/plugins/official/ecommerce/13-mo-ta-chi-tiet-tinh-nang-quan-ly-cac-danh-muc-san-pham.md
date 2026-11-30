<!--
Mirrored from official marketplace documentation.
Source: https://ezyplatform.com/market/items/ecommerce/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-cac-danh-muc-san-pham
API: https://ezyplatform.com/api/v1/projects/ecommerce/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-cac-danh-muc-san-pham/markdown?lang=vi
Plugin: ecommerce | Fetched: 2026-11-30 | Lang: vi
Do not edit by hand — rerun target/mirror_official_docs.py to refresh.
-->

# Mô tả chi tiết tính năng quản lý các danh mục sản phẩm

Danh mục sản phẩm giúp bạn sắp xếp hàng hoá thành từng nhóm để khách dễ tìm trên website, ví dụ một tiệm bánh có danh mục **Bánh ngọt** gồm hai danh mục con **Bánh kem** và **Bánh nướng**, một bộ sưu tập **Quà Trung thu** cho mùa lễ và một nhóm **Bán chạy** để gom các sản phẩm nổi bật. Bài viết này đi lần lượt qua màn hình danh sách, cách thêm mới, trang chi tiết (danh mục cha/con, sản phẩm, đa phương tiện) và cài đặt quyết định danh mục nào được hiển thị trên website.

Bạn mở tính năng này trong trang quản trị tại menu **E-Commerce** > **Các danh mục sản phẩm**.

# Danh sách các danh mục

Màn hình danh sách cho thấy toàn bộ danh mục, bộ sưu tập và nhóm sản phẩm của các cửa hàng, kèm các thao tác nhanh mà không cần mở từng danh mục.

![Danh sách các danh mục sản phẩm](/api/v1/media/f110b40d0e63c19873ce2cfb09637abd94feb29cea56786dfcc5304299052c32.png)

1. **Thêm mới**: mở trang thêm danh mục (xem phần **Thêm mới danh mục** bên dưới).
2. Bộ lọc: tìm theo từ khoá, lọc theo **Kiểu** (Danh mục, Bộ sưu tập, Nhóm sản phẩm), theo **Trạng thái**, chọn **Thứ tự sắp xếp** (ID giảm dần, thứ tự hiển thị tăng dần hoặc giảm dần) và số dòng mỗi trang. Các lựa chọn lọc được giữ lại trên URL nên bạn có thể lưu hoặc chia sẻ đường dẫn.
3. **Các danh mục cha**: danh mục cha của từng dòng, nhấn vào tên để mở danh mục cha đó.
4. **Thứ tự hiển thị**: nhấn biểu tượng bút cạnh một số để sửa thứ tự của dòng đó, hoặc biểu tượng bút trên tiêu đề cột để mở ô nhập cho tất cả các dòng; gõ số mới rồi nhấn **Enter** để lưu ngay.
5. **Kiểu** và **Trạng thái** của danh mục. Ý nghĩa từng trạng thái được giải thích ở phần **Trạng thái của danh mục**.
6. **Các hành động**: xem chi tiết (con mắt), kích hoạt (máy bay giấy, chỉ hiện khi danh mục đang **Chưa kích hoạt**), huỷ kích hoạt (chỉ hiện khi danh mục đang **Đã kích hoạt**), sửa và xoá. Khi xoá, hệ thống hỏi xác nhận trước khi xoá hẳn danh mục.

Nhấn vào **Tên** hoặc **Tên hiển thị** của một dòng cũng mở trang chi tiết của danh mục đó.

# Thêm mới danh mục

Nhấn **Thêm mới** trên màn hình danh sách để mở form **Thêm danh mục sản phẩm**. Các trường có dấu (*) là bắt buộc.

![Form thêm danh mục sản phẩm](/api/v1/media/e610adffb7463b680cdb568e96837442d7d537af3149e4b065399cd76f52c424.png)

1. **Tên** và **Tên hiển thị**: **Tên** là định danh dùng trên đường dẫn website, nên viết chữ thường tiếng Anh và nối bằng dấu gạch ngang (ví dụ `banh-quy`); **Tên hiển thị** là tên khách nhìn thấy (ví dụ "Bánh quy").
2. **Cửa hàng**: gõ vài chữ rồi chọn cửa hàng sở hữu danh mục trong danh sách gợi ý.
3. **Thứ tự hiển thị**: số dùng để sắp xếp danh mục, khuyến nghị số lớn hơn hiển thị trước.
4. **Mở danh mục** và **Mở URL**: khi khách nhấn vào danh mục này trên website, giao diện có thể mở sang một danh mục khác (chọn trong danh sách gợi ý) hoặc tới một đường dẫn bất kỳ. Cả hai đều không bắt buộc.
5. **Mô tả ngắn**: đoạn giới thiệu danh mục, soạn bằng trình soạn thảo có định dạng.
6. **Kiểu**: **Danh mục** cho cây phân loại hàng hoá, **Bộ sưu tập** cho các bộ theo mùa hoặc chủ đề, **Nhóm sản phẩm** cho các nhóm dùng nội bộ hoặc cho từng khối giao diện riêng (ví dụ "Bán chạy").
7. **Biểu tượng** và **Ảnh băng rôn**: nhấn **Duyệt** để chọn ảnh trong thư viện đa phương tiện. Biểu tượng là ảnh nhỏ hiển thị trong danh sách, ảnh băng rôn là ảnh lớn phía trên trang danh mục.
8. **Trạng thái**: quyết định danh mục có xuất hiện trên website hay không và xuất hiện ở đâu (xem phần **Trạng thái của danh mục**).
9. **Gửi đi**: lưu danh mục và chuyển sang trang chi tiết của danh mục vừa tạo.

Trang **Sửa** có cùng các trường như trên, đã điền sẵn thông tin hiện tại. Riêng **Tên hiển thị** có thêm ô chọn ngôn ngữ để bạn nhập tên và mô tả cho từng ngôn ngữ của website.

# Trang chi tiết danh mục

Trang chi tiết là nơi bạn xem toàn bộ thông tin của một danh mục và quản lý những gì nằm trong nó: danh mục cha/con, sản phẩm và hình ảnh. Trang gồm phần thông tin chung ở trên và ba khối **Các sản phẩm**, **Các đa phương tiện**, **Các đa phương tiện của sản phẩm** ở dưới.

## Thông tin chung

![Thông tin chung của danh mục](/api/v1/media/90d01e96934c982cbf7fa0e01c3574e40607536f923dc7d8033a34d9dfba3254.png)

1. **Sửa**: mở trang sửa danh mục.
2. **Tên hiển thị**: ô chọn ngôn ngữ bên phải cho phép xem tên hiển thị và mô tả ngắn theo từng ngôn ngữ.
3. **Cửa hàng** sở hữu danh mục và **Thứ tự hiển thị**.
4. **Mở danh mục** và **Mở URL** đã cấu hình khi thêm mới.
5. **Các danh mục cha** và **Các danh mục con**: mỗi mục có số thứ tự trong ngoặc, biểu tượng bút để đổi thứ tự và biểu tượng thùng rác để gỡ liên kết. Nút **Thêm** mở hộp thoại gắn thêm danh mục cha hoặc con (xem **Gắn danh mục cha, danh mục con**).
6. **Mô tả ngắn** và **Mô tả nâng cao**: nút **Trình soạn thảo nâng cao** mở trình soạn bài viết của plugin EzyArticle để bạn viết một trang giới thiệu dài cho danh mục (nút chỉ có khi EzyArticle đang được kích hoạt).
7. **Kiểu**, **Biểu tượng**, **Băng rôn** và **Trạng thái** của danh mục.
8. **Xoá** danh mục hoặc **Tạo bản sao**: bản sao được tạo ngay và mở thẳng trang sửa để bạn đổi tên, rất tiện khi cần tạo nhiều danh mục có cấu hình giống nhau.

## Gắn danh mục cha, danh mục con

Một danh mục có thể có nhiều danh mục cha và nhiều danh mục con, nên bạn có thể dựng cây phân cấp nhiều tầng hoặc đặt một danh mục vào nhiều nhánh cùng lúc. Nhấn **Thêm** cạnh **Các danh mục cha** (hoặc **Các danh mục con**) để mở hộp thoại sau:

![Hộp thoại thêm mới danh mục cha](/api/v1/media/31df01ba1d325b884a78f1ee9ec400439e4fb666ab0748554e2025f91c4b2925.png)

1. **Danh mục cha**: gõ tên rồi chọn danh mục trong danh sách gợi ý.
2. **Thứ tự hiển thị**: thứ tự của danh mục trong nhánh này, độc lập với thứ tự hiển thị chung của danh mục.
3. **Thêm**: lưu liên kết, danh sách cha/con trên trang được cập nhật ngay.

Danh mục cha vừa gắn cũng hiện ở cột **Các danh mục cha** trên màn hình danh sách.

## Sản phẩm thuộc danh mục

Khối **Các sản phẩm** liệt kê các sản phẩm đã được đưa vào danh mục.

![Các sản phẩm thuộc danh mục](/api/v1/media/fc3c7fdb33823ff6c7df920d815c74dafd28513704bb07696e9df9806356fe58.png)

1. **Thêm mới**: chuyển bảng sang chế độ hiển thị tất cả sản phẩm, mỗi dòng có nút dấu cộng để đưa sản phẩm vào danh mục. Nhấn **Xong** để quay lại danh sách sản phẩm của danh mục.
2. **Hành động hàng loạt**: chọn các sản phẩm bằng ô đánh dấu ở đầu dòng, chọn một hành động rồi nhấn **Thực thi**. Có thể nhập giá từ file CSV hoặc Excel, xuất sản phẩm ra file, giảm giá hoặc huỷ giảm giá, chuyển sản phẩm sang nháp, xuất bản, sắp ra mắt, ngừng bán, lưu trữ, xoá, đổi loại hoặc đổi trạng thái sản phẩm, và thêm vào hay gỡ khỏi danh mục.
3. Tìm sản phẩm theo từ khoá và lọc theo trạng thái sản phẩm.
4. **Thứ tự hiển thị**: thứ tự của sản phẩm bên trong danh mục, sửa trực tiếp như cột thứ tự trên màn hình danh sách danh mục.
5. **Các hành động**: mở trang sản phẩm trên website (tab mới), sửa sản phẩm, hoặc gỡ sản phẩm khỏi danh mục (dấu trừ màu đỏ, có hỏi xác nhận). Gỡ khỏi danh mục không xoá sản phẩm.

## Đa phương tiện

Hai khối cuối trang quản lý hình ảnh và video gắn với danh mục, ví dụ để làm slide ảnh trên trang danh mục.

![Đa phương tiện của danh mục và của sản phẩm](/api/v1/media/014989527bf118b99035a2dc0f18c0bf97824891f5311985c5c1186785890377.jpg)

1. **Thêm mới**: chọn một hoặc nhiều ảnh, video trong thư viện đa phương tiện để gắn vào danh mục.
2. **Các đa phương tiện**: ảnh, video riêng của danh mục, khác với biểu tượng và ảnh băng rôn. Kéo thả để đổi thứ tự, nhấn dấu × để gỡ, nhấn vào ảnh để xem chi tiết.
3. **Các đa phương tiện của sản phẩm**: ảnh, video của các sản phẩm trong danh mục, giúp bạn chọn ra những ảnh sản phẩm muốn giới thiệu trên trang danh mục. Ảnh có dấu × đang được chọn (nhấn để bỏ chọn), ảnh có dấu + chưa được chọn (nhấn để chọn), kéo thả để sắp xếp. Khi chưa chọn ảnh nào, toàn bộ ảnh sản phẩm được hiển thị.

# Trạng thái của danh mục

Trạng thái quyết định danh mục được dùng ở đâu trên website. Ý nghĩa của từng trạng thái như sau, còn vị trí hiển thị cụ thể (menu, khối nổi bật...) phụ thuộc vào giao diện (theme) bạn đang dùng:

| Trạng thái | Ý nghĩa |
|---|---|
| **Đã kích hoạt** | Danh mục đang dùng được, nhưng không tự xuất hiện ở các khu vực đặc biệt của website. |
| **Chưa kích hoạt** | Danh mục bị tắt, không xuất hiện trên website và menu. |
| **Hiển thị** | Danh mục, bộ sưu tập được liệt kê công khai trên các trang danh sách của website. |
| **Hiển thị trên menu** | Danh mục, bộ sưu tập được hiển thị trên menu điều hướng của website. |
| **Nổi bật** | Danh mục, bộ sưu tập được đưa vào các khu vực quảng bá, giới thiệu nổi bật. |
| **Nổi bật và hiển thị** | Vừa được liệt kê công khai vừa được đưa vào khu vực nổi bật. |

Ngoài ra, danh sách các trạng thái được phép hiển thị trên website được cấu hình trong **E-Commerce** > **Cài đặt**:

![Cài đặt các trạng thái danh mục được hiển thị](/api/v1/media/cb78f41cbd16c61ee883ba2673d0a732d69fe588e9954ebc0c652f3289096f5c.png)

1. **Các trạng thái danh mục sản phẩm có thể hiển thị**: danh sách mã trạng thái, cách nhau bởi dấu phẩy. Chỉ danh mục và bộ sưu tập có trạng thái nằm trong danh sách này mới được trả về cho website. Mặc định gồm `ACTIVATED`, `SHOW`, `SHOW_ON_MENU`, `HIGHLIGHT` và `HIGHLIGHT_AND_SHOW`, tức là mọi trạng thái trừ **Chưa kích hoạt**.

# Lưu ý

Một vài gợi ý giúp cây danh mục gọn gàng và dễ duyệt cho khách:

- Giữ cây phân cấp nông, thường hai đến ba tầng là đủ; quá nhiều tầng lồng nhau khiến khách khó tìm sản phẩm.
- Danh mục chưa sẵn sàng hãy để **Chưa kích hoạt**, chỉ chuyển sang **Hiển thị** hoặc **Hiển thị trên menu** khi đã có đủ sản phẩm, mô tả và hình ảnh.
- Đặt **Tên** một lần rồi hạn chế đổi, vì tên là một phần đường dẫn của danh mục trên website; muốn đổi chữ khách nhìn thấy thì sửa **Tên hiển thị**.
- Dùng ảnh biểu tượng và ảnh băng rôn rõ nét, dung lượng vừa phải để trang tải nhanh.
