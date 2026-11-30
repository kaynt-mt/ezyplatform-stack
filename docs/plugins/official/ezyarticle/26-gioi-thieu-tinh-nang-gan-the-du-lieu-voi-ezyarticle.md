<!--
Mirrored from official marketplace documentation.
Source: https://ezyplatform.com/market/items/ezyarticle/docs/gioi-thieu-tinh-nang-gan-the-du-lieu-voi-ezyarticle
API: https://ezyplatform.com/api/v1/projects/ezyarticle/docs/gioi-thieu-tinh-nang-gan-the-du-lieu-voi-ezyarticle/markdown?lang=vi
Plugin: ezyarticle | Fetched: 2026-11-30 | Lang: vi
Do not edit by hand — rerun target/mirror_official_docs.py to refresh.
-->

# Giới thiệu tính năng gắn thẻ dữ liệu với EzyArticle

Khi dữ liệu ngày càng nhiều, việc tìm đúng nội dung, đúng khách hàng hoặc đúng nhóm công việc thường trở nên khó khăn. Thư mục có thể giúp sắp xếp dữ liệu theo một cấu trúc cố định, nhưng không phải lúc nào một dữ liệu cũng chỉ thuộc về một nhóm.

Tính năng gắn thẻ dữ liệu của EzyArticle mang đến một cách tổ chức linh hoạt hơn. Bạn có thể tạo các nhóm thẻ theo nhu cầu thực tế, sau đó gắn bài viết, trang nội dung, bình luận hoặc những loại dữ liệu được tích hợp khác vào các thẻ phù hợp.

# Gắn thẻ dữ liệu là gì?

Gắn thẻ dữ liệu là việc thêm một hoặc nhiều nhãn có ý nghĩa vào một dữ liệu đang có trong hệ thống.

Ví dụ, một bài viết có thể đồng thời được gắn với các thẻ:

- Chiến dịch Tết
- Cần tối ưu SEO
- Nội dung ưu tiên
- Sản phẩm mới

Các thẻ không làm thay đổi nội dung gốc. Chúng bổ sung một lớp phân loại để đội ngũ có thể tìm kiếm, tập hợp và quản lý dữ liệu thuận tiện hơn.

Có thể hình dung:

```mermaid
flowchart LR
    A[Bài viết giới thiệu sản phẩm] --> B[Chiến dịch Tết]
    A --> C[Cần tối ưu SEO]
    A --> D[Nội dung ưu tiên]

    E[Trang khuyến mại] --> B
    F[Bình luận cần xử lý] --> D
```

Nhờ đó, cùng một thẻ có thể tập hợp nhiều dữ liệu liên quan, kể cả khi chúng nằm ở những khu vực khác nhau trong hệ thống.

# Điểm khác biệt so với danh mục

Danh mục thường được dùng để phân loại nội dung theo chủ đề xuất bản, chẳng hạn Tin tức, Hướng dẫn hoặc Sản phẩm. Cấu trúc danh mục thường tương đối ổn định và có thể xuất hiện trực tiếp trên website.

Thẻ dữ liệu phù hợp hơn với nhu cầu quản trị nội bộ:

| Danh mục | Thẻ dữ liệu |
|---|---|
| Phân loại nội dung theo chủ đề | Gom dữ liệu theo bất kỳ mục đích quản lý nào |
| Thường gắn với cấu trúc website | Chủ yếu phục vụ quy trình nội bộ |
| Cấu trúc tương đối ổn định | Có thể thay đổi theo chiến dịch hoặc công việc |
| Chủ yếu áp dụng cho nội dung | Có thể áp dụng cho nhiều loại dữ liệu |

Hai hình thức này có thể được sử dụng song song. Một bài viết vẫn thuộc danh mục “Kiến thức”, đồng thời được gắn thẻ “Cần cập nhật quý IV”.

# Những gì có thể được gắn thẻ?

EzyArticle hỗ trợ gắn thẻ cho các loại dữ liệu nội dung phổ biến như:

- Bài viết
- Trang nội dung
- Bình luận
- Nhóm nội dung hoặc thuật ngữ phân loại
- Các loại dữ liệu khác được tích hợp từ plugin

Khả năng mở rộng là một điểm quan trọng của tính năng này. Khi một plugin được tích hợp phù hợp, dữ liệu của plugin đó cũng có thể xuất hiện trong cùng khu vực quản lý thẻ.

Ví dụ, một hệ thống thương mại điện tử có thể gắn chung thẻ “Chiến dịch hè” cho:

- Bài viết giới thiệu chiến dịch
- Trang đích khuyến mại
- Sản phẩm tham gia chương trình
- Phản hồi của khách hàng cần theo dõi

Người dùng không phải tạo nhiều hệ thống phân loại riêng cho từng loại dữ liệu.

# Tổ chức thẻ theo dạng cây

Thẻ dữ liệu trong EzyArticle có thể được tổ chức thành nhiều cấp. Cách tổ chức này giúp xây dựng một hệ thống phân loại từ tổng quát đến cụ thể.

```mermaid
flowchart TD
    A[Marketing] --> B[Chiến dịch]
    A --> C[Trạng thái nội dung]

    B --> D[Ra mắt sản phẩm]
    B --> E[Khuyến mại mùa hè]

    C --> F[Cần biên tập]
    C --> G[Chờ phê duyệt]
    C --> H[Đã hoàn thành]
```

Một số cấu trúc thẻ tham khảo:

- Theo chiến dịch: Ra mắt sản phẩm, Black Friday, Tết
- Theo trạng thái: Cần xử lý, Đang thực hiện, Đã hoàn thành
- Theo mức độ ưu tiên: Khẩn cấp, Quan trọng, Theo dõi
- Theo đối tượng: Khách hàng mới, Khách hàng VIP, Đối tác
- Theo kênh: Website, Email, Mạng xã hội
- Theo đội phụ trách: Marketing, Nội dung, Chăm sóc khách hàng

Không có một cấu trúc duy nhất phù hợp với mọi tổ chức. Doanh nghiệp có thể thiết kế cây thẻ theo quy trình làm việc của mình.

# Cách sử dụng

![Screenshot 2026-09-06 at 22.58.04.png](/api/v1/media/c5b7f95742fd9d6d43fe47c2ad6b827957abcac0828aa928d7aa5dc9b4ab0cdd.png)

Tính năng quản lý thẻ được đặt trong khu vực công cụ của trang quản trị. Khi mở công cụ này, người dùng có thể:

- Xem cây thẻ hiện có
- Tìm kiếm thẻ
- Tạo thẻ cấp cao nhất
- Tạo thẻ con
- Đổi tên hoặc lưu trữ thẻ
- Xem dữ liệu đang thuộc một thẻ
- Tìm kiếm trong danh sách dữ liệu đã gắn thẻ
- Thêm dữ liệu đang chọn vào thẻ
- Loại bỏ dữ liệu khỏi hệ thống thẻ

Quy trình thông thường chỉ gồm ba bước:

```mermaid
flowchart LR
    A[Chọn dữ liệu cần quản lý] --> B[Mở công cụ gắn thẻ]
    B --> C[Chọn hoặc tạo thẻ]
    C --> D[Thêm dữ liệu vào thẻ]
```

Ví dụ, khi đang xem một bài viết “Hướng dẫn sử dụng sản phẩm A”, người làm nội dung có thể mở công cụ gắn thẻ và thêm bài viết vào thẻ “Cần cập nhật hình ảnh”.

Sau đó, khi cần rà soát hình ảnh trên toàn bộ website, đội ngũ chỉ cần mở thẻ này để xem danh sách nội dung liên quan.

# Các tình huống dành cho marketing

## Quản lý chiến dịch

Một chiến dịch thường có nhiều tài sản khác nhau:

- Bài viết
- Landing page
- Nội dung quảng cáo
- Sản phẩm
- Phản hồi của khách hàng

Thay vì quản lý từng nhóm riêng biệt, marketer có thể tạo một thẻ mang tên chiến dịch và tập hợp toàn bộ dữ liệu liên quan vào đó.

Ví dụ:

```text
Chiến dịch
└── Ra mắt sản phẩm mùa thu
    ├── Nội dung cần duyệt
    ├── Nội dung đã xuất bản
    └── Phản hồi cần xử lý
```

Cấu trúc này giúp đội ngũ nhanh chóng biết chiến dịch đang có những tài sản nào và chúng đang ở trạng thái nào.

## Theo dõi vòng đời nội dung

Nội dung sau khi xuất bản vẫn cần được theo dõi và cập nhật. Có thể sử dụng các thẻ:

- Cần kiểm tra lại
- Cần tối ưu SEO
- Thiếu hình ảnh
- Nội dung lỗi thời
- Có thể tái sử dụng
- Chờ phê duyệt

Khi có kế hoạch làm mới nội dung, marketer chỉ cần truy cập thẻ tương ứng để lấy danh sách công việc.

## Xây dựng kho nội dung tái sử dụng

Một bài viết tốt có thể được chuyển thành email, bài đăng mạng xã hội, video hoặc tài liệu bán hàng.

Các thẻ như “Có thể tái sử dụng”, “Phù hợp cho email” hoặc “Ý tưởng video” giúp đội ngũ phát hiện lại những nội dung có giá trị mà không phải tìm kiếm thủ công trong toàn bộ kho bài viết.

## Phân nhóm phản hồi

Bình luận hoặc phản hồi có thể được gắn theo mục đích xử lý:

- Câu hỏi về sản phẩm
- Phản hồi tích cực
- Khiếu nại
- Ý tưởng cải tiến
- Cần liên hệ lại

Nhờ đó, phản hồi không chỉ nằm rải rác dưới từng bài viết mà có thể được tập hợp thành những nhóm phục vụ chăm sóc khách hàng hoặc nghiên cứu thị trường.

## Phối hợp giữa các đội nhóm

Thẻ có thể đóng vai trò như một tín hiệu phối hợp:

- Marketing cần duyệt
- Thiết kế cần bổ sung ảnh
- Pháp lý cần kiểm tra
- Kinh doanh có thể sử dụng
- Chăm sóc khách hàng cần phản hồi

Mỗi đội có thể xem nhóm dữ liệu liên quan đến mình mà không làm thay đổi danh mục hoặc cấu trúc xuất bản của website.

# Tìm kiếm dữ liệu nhanh hơn

EzyArticle lập chỉ mục dữ liệu đã được gắn thẻ để hỗ trợ tìm kiếm. Tùy vào loại dữ liệu, người dùng có thể tìm bằng những thông tin như:

- Tên dữ liệu
- Mã hoặc đường dẫn rút gọn
- ID
- Loại dữ liệu
- Thông tin mô tả được lưu khi gắn thẻ

Ví dụ, trong thẻ “Sản phẩm cần quảng bá”, người dùng có thể nhập tên hoặc mã sản phẩm để tìm bản ghi mong muốn.

Dữ liệu vừa được gắn thẻ có thể cần một khoảng thời gian ngắn trước khi xuất hiện trong kết quả tìm kiếm. Điều này không có nghĩa là thao tác gắn thẻ thất bại; danh sách và chỉ mục tìm kiếm được cập nhật theo hai luồng riêng.

# Giá trị đối với doanh nghiệp

## Giảm thời gian tìm kiếm

Thay vì nhớ dữ liệu nằm ở đâu, người dùng có thể tìm theo mục đích công việc: nội dung cần duyệt, chiến dịch đang chạy hoặc phản hồi cần xử lý.

## Hạn chế thay đổi cấu trúc website

Đội ngũ có thể tạo các nhóm quản lý nội bộ mà không phải thay đổi menu, danh mục hay đường dẫn trên website.

## Linh hoạt theo từng chiến dịch

Thẻ có thể được tạo nhanh cho một chiến dịch ngắn hạn và lưu trữ khi chiến dịch kết thúc.

## Kết nối nhiều loại dữ liệu

Một thẻ có thể trở thành điểm tập hợp chung cho nội dung và dữ liệu đến từ nhiều module khác nhau.

## Tạo ngôn ngữ làm việc chung

Khi cả đội thống nhất cách đặt thẻ, các khái niệm như “Cần duyệt”, “Ưu tiên cao” hay “Chiến dịch hè” sẽ có cùng ý nghĩa đối với mọi thành viên.

# Gợi ý xây dựng hệ thống thẻ hiệu quả

Thẻ càng nhiều chưa chắc càng hữu ích. Một hệ thống thẻ tốt cần dễ hiểu và được sử dụng nhất quán.

## Bắt đầu từ nhu cầu thực tế

Chỉ nên tạo thẻ khi nó trả lời được một câu hỏi cụ thể, chẳng hạn:

- Nội dung nào đang chờ duyệt?
- Những dữ liệu nào thuộc chiến dịch này?
- Bình luận nào cần chăm sóc khách hàng xử lý?
- Bài viết nào cần cập nhật trong tháng tới?

## Dùng tên rõ nghĩa

Nên dùng:

- Cần tối ưu SEO
- Chờ phê duyệt
- Chiến dịch Tết 2027

Hạn chế dùng:

- Quan trọng
- Xử lý
- Nhóm 1

Tên rõ nghĩa giúp người mới cũng hiểu cách sử dụng mà không cần được giải thích nhiều.

## Tách mục đích bằng thẻ cha

Có thể tạo các nhóm lớn như:

- Chiến dịch
- Trạng thái
- Mức độ ưu tiên
- Đội phụ trách
- Kênh truyền thông

Sau đó đặt các thẻ cụ thể bên dưới. Cách này tránh việc tất cả thẻ nằm chung trong một danh sách dài.

## Lưu trữ thẻ không còn sử dụng

Khi chiến dịch kết thúc hoặc quy trình thay đổi, nên lưu trữ thẻ cũ. Việc này giúp danh sách hiện tại gọn hơn mà không cần tiếp tục sử dụng những nhãn đã hết giá trị.

## Quy định người phụ trách

Nếu nhiều bộ phận cùng sử dụng tính năng, doanh nghiệp nên chỉ định người hoặc nhóm chịu trách nhiệm:

- Duy trì cấu trúc thẻ
- Kiểm tra tên trùng lặp
- Lưu trữ thẻ cũ
- Hướng dẫn cách dùng chung

# Những điều cần lưu ý

Gắn thẻ là công cụ tổ chức dữ liệu, không phải hệ thống phân quyền. Việc một bản ghi thuộc thẻ nào không quyết định ai được phép xem hoặc chỉnh sửa bản ghi đó.

Thẻ cũng không tự động thực hiện công việc. Ví dụ, gắn thẻ “Cần cập nhật” không tự sửa bài viết hoặc gửi thông báo cho người phụ trách, trừ khi hệ thống được tích hợp thêm một quy trình tự động hóa riêng.

Khi dữ liệu gốc bị xóa, thông tin gắn thẻ cũ có thể vẫn cần được dọn dẹp. Doanh nghiệp nên đưa việc kiểm tra và quản lý thẻ vào quy trình vận hành định kỳ.

Ngoài ra, khi loại bỏ một dữ liệu khỏi hệ thống thẻ, người dùng nên kiểm tra kỹ trước khi xác nhận, đặc biệt nếu dữ liệu đang được dùng trong nhiều nhóm thẻ.

# Kết luận

Tính năng gắn thẻ dữ liệu giúp EzyArticle vượt ra ngoài cách phân loại nội dung truyền thống. Thay vì chỉ hỏi “dữ liệu này nằm ở danh mục nào?”, đội ngũ có thể tổ chức dữ liệu theo những câu hỏi gần với công việc hơn:

- Dữ liệu này thuộc chiến dịch nào?
- Ai cần xử lý?
- Mức độ ưu tiên ra sao?
- Nội dung đang ở giai đoạn nào?
- Có thể sử dụng lại cho mục đích gì?

Với cây thẻ linh hoạt, khả năng tập hợp nhiều loại dữ liệu và công cụ tìm kiếm tích hợp, EzyArticle giúp đội ngũ marketing xây dựng một không gian quản lý nội dung rõ ràng, dễ mở rộng và phù hợp với quy trình thực tế.