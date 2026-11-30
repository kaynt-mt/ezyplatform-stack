<!--
Mirrored from official marketplace documentation.
Source: https://ezyplatform.com/market/items/ezyarticle/docs/gioi-thieu-tinh-nang-binh-luan-du-lieu-voi-ezyarticle
API: https://ezyplatform.com/api/v1/projects/ezyarticle/docs/gioi-thieu-tinh-nang-binh-luan-du-lieu-voi-ezyarticle/markdown?lang=vi
Plugin: ezyarticle | Fetched: 2026-11-30 | Lang: vi
Do not edit by hand — rerun target/mirror_official_docs.py to refresh.
-->

# Giới thiệu tính năng bình luận dữ liệu với EzyArticle

Khi nhiều quản trị viên cùng vận hành một hệ thống nội dung, trao đổi qua chat hoặc email thường làm mất ngữ cảnh: người đọc phải tự tìm lại bài viết, chuyên mục hay bình luận đang được nhắc đến. Tính năng bình luận dữ liệu của EzyArticle giải quyết vấn đề này bằng cách gắn mỗi cuộc thảo luận trực tiếp với đối tượng đang được xử lý.

Thay vì chỉ hỗ trợ bình luận công khai dưới bài viết, EzyArticle cung cấp một không gian trao đổi nội bộ dành cho đội ngũ quản trị. Tại đây, các thành viên có thể tạo chủ đề, trả lời, nhắc tên đồng nghiệp và đánh dấu công việc đã được giải quyết mà không rời khỏi trang dữ liệu hiện tại.

# Bình luận dữ liệu là gì?

![Screenshot 2026-10-04 at 10.23.31.png](/api/v1/media/9bec301206fb1ff43dd5b882baba40becf5c034bb11449004bfd02b6d41ab0de.png)

Một bình luận dữ liệu là cuộc thảo luận nội bộ được liên kết với một thực thể cụ thể trong hệ thống, chẳng hạn:

- Bài viết hoặc trang nội dung
- Chuyên mục, thẻ và các loại thuật ngữ
- Bình luận của người đọc
- Những loại dữ liệu khác được tích hợp với cơ chế nhận diện thực thể của nền tảng

Mỗi thực thể được xác định bằng loại dữ liệu và mã định danh. Nhờ vậy, thảo luận không phụ thuộc vào một màn hình cố định: hệ thống vẫn biết cuộc trao đổi đang nói về đối tượng nào và có thể cung cấp liên kết để mở lại đối tượng đó.

Ví dụ, khi biên tập một bài viết, quản trị viên có thể tạo thảo luận:

> Phần mô tả sản phẩm cần được kiểm tra lại trước khi xuất bản. @Lan vui lòng xác nhận giúp.

Cuộc trao đổi này được lưu cùng bài viết tương ứng. Khi một thành viên khác mở khu vực bình luận, họ có thể đọc toàn bộ ngữ cảnh, trả lời và theo dõi trạng thái xử lý.

# Một không gian trao đổi ngay trong trang quản trị

EzyArticle hiển thị tính năng dưới dạng một công cụ ở thanh bên của trang quản trị. Biểu tượng bình luận có thể kèm huy hiệu cho biết số cuộc thảo luận đang mở trên dữ liệu hiện tại.

Khi mở công cụ, người dùng nhận được giao diện gồm hai khu vực:

- Danh sách các cuộc thảo luận và thông tin tóm tắt
- Nội dung chi tiết của cuộc thảo luận đang được chọn

Một chủ đề hiển thị nội dung mở đầu, người tạo, thời gian cập nhật, số phản hồi và dữ liệu mà nó đang tham chiếu. Với các cuộc thảo luận thuộc dữ liệu khác, người dùng có thể mở nhanh đối tượng liên quan trong một trang mới.

Giao diện cũng hỗ trợ chế độ sáng, chế độ tối, thao tác bằng bàn phím và tự động tải thêm nội dung khi cuộn.

# Tạo chủ đề và trao đổi theo luồng

Khi một dữ liệu đã được lưu và có mã định danh, quản trị viên có thể bắt đầu cuộc thảo luận ngay trên trang của dữ liệu đó.

Nội dung mở đầu được lưu như thông điệp đầu tiên của chủ đề. Các phản hồi tiếp theo được tổ chức theo cùng một luồng, giúp người tham gia theo dõi diễn biến mà không tạo ra nhiều bình luận rời rạc.

EzyArticle chỉ chấp nhận nội dung không rỗng và tự động loại bỏ khoảng trắng dư thừa ở đầu, cuối thông điệp. Nội dung được xử lý như văn bản thuần khi hiển thị, nhờ đó mã HTML do người dùng nhập không được thực thi trên giao diện.

Người dùng có thể gửi nội dung bằng nút gửi hoặc phím tắt `Ctrl + Enter` hay `Command + Enter`.

# Theo dõi thảo luận theo nhiều phạm vi

Không phải lúc nào người dùng cũng chỉ muốn xem bình luận của dữ liệu hiện tại. Vì vậy, EzyArticle cung cấp bốn phạm vi theo dõi:

- **Dữ liệu hiện tại:** các cuộc thảo luận được gắn với đối tượng đang mở.
- **Toàn hệ thống:** tất cả các cuộc thảo luận mà người dùng có quyền truy cập.
- **Do tôi tạo:** các chủ đề do quản trị viên hiện tại khởi tạo.
- **Nhắc đến tôi:** những chủ đề trong đó quản trị viên đã được nhắc tên.

Mỗi phạm vi có thể được xem theo hai trạng thái: đang hoạt động hoặc đã giải quyết. Danh sách được phân trang bằng token, phù hợp với hệ thống có nhiều cuộc thảo luận mà không cần tải toàn bộ dữ liệu cùng lúc.

Các phản hồi cũng được phân trang riêng. Giao diện ưu tiên tải những phản hồi mới nhất, sau đó tải thêm nội dung cũ khi người dùng cuộn lên.

# Nhắc tên và gửi thông báo

Khi nhập ký tự `@`, EzyArticle tìm kiếm quản trị viên theo từ khóa và hiển thị danh sách gợi ý. Người dùng có thể lựa chọn bằng chuột hoặc bàn phím.

Việc nhắc tên không chỉ tạo phần chữ có định dạng nổi bật trong nội dung. Mã định danh của người được chọn còn được gửi cùng yêu cầu lưu bình luận. Điều này giúp hệ thống xác định chính xác người nhận, thay vì cố gắng suy đoán danh tính từ văn bản.

Người được nhắc đến nhận được thông báo và thư trong hộp thư quản trị. Thông báo chứa thông tin người gửi, nội dung trao đổi và dữ liệu liên quan. Người tạo không nhận thông báo khi tự nhắc chính mình, và danh sách người nhận được loại bỏ trùng lặp trước khi gửi.

![Screenshot 2026-10-04 at 10.24.58.png](/api/v1/media/8d0c6fbb7c2db46ab9d518d1f228aaf8966847ae577312d5760d8cbcd0f1d998.png)

Các lượt nhắc tên cũng được ghi nhận ở cấp chủ đề, nhờ đó người dùng có thể quay lại phạm vi “Nhắc đến tôi” để tìm những cuộc trao đổi liên quan.

# Đánh dấu đã giải quyết và mở lại

Mỗi cuộc thảo luận có hai trạng thái nghiệp vụ chính:

- **Đang hoạt động:** cho phép thành viên tiếp tục trả lời.
- **Đã giải quyết:** đóng luồng trao đổi và ngăn việc thêm phản hồi mới.

Khi một quản trị viên đánh dấu chủ đề đã giải quyết, EzyArticle lưu lại người thực hiện, đóng khả năng bình luận và đưa chủ đề sang danh sách đã xử lý. Thao tác này cũng được ghi vào lịch sử thay đổi.

Nếu vấn đề xuất hiện trở lại, quản trị viên có thể mở lại chủ đề. Hệ thống khôi phục trạng thái hoạt động, cho phép tiếp tục trao đổi và bổ sung lịch sử tương ứng.

Việc kiểm tra trạng thái không chỉ diễn ra trên giao diện. Máy chủ cũng từ chối phản hồi mới nếu cuộc thảo luận đã đóng, tránh trường hợp một yêu cầu gửi trực tiếp có thể vượt qua giới hạn của giao diện.

# Cách EzyArticle tổ chức dữ liệu

Ở mức kiến trúc, một cuộc thảo luận gồm ba lớp dữ liệu:

1. **Chủ đề** chứa nội dung mở đầu, người tạo, trạng thái và thời gian cập nhật.
2. **Liên kết dữ liệu** xác định loại và mã của thực thể được bình luận.
3. **Phản hồi** chứa các thông điệp tiếp theo của thành viên.

Thông tin về người được nhắc đến và người đánh dấu hoàn thành được lưu dưới dạng dữ liệu bổ sung của chủ đề. Cách tổ chức này cho phép EzyArticle tái sử dụng cơ chế lưu trữ nội dung, bình luận, phân trang và lịch sử sẵn có, đồng thời vẫn tách biệt thảo luận nội bộ với bình luận công khai của độc giả.

Khi trả danh sách chủ đề, hệ thống nhóm các mã định danh theo từng loại dữ liệu và lấy thông tin hiển thị theo lô. Nếu loại dữ liệu có bộ cung cấp thông tin phù hợp, giao diện có thể trình bày tên và đường dẫn thân thiện. Nếu không, hệ thống vẫn giữ được liên kết kỹ thuật bằng loại và mã định danh.

# Kiểm soát truy cập

Các API của tính năng yêu cầu người dùng đã đăng nhập vào trang quản trị và có quyền sử dụng chức năng quản lý bình luận. Danh tính người tạo, người phản hồi và người giải quyết được lấy từ phiên đăng nhập thay vì tin vào dữ liệu gửi lên từ trình duyệt.

EzyArticle cũng kiểm tra một số điều kiện quan trọng:

- Loại dữ liệu không được để trống.
- Mã định danh phải là số dương.
- Nội dung thảo luận và phản hồi không được để trống.
- Chủ đề phải tồn tại và đúng loại thảo luận nội bộ.
- Chỉ chủ đề đang mở mới nhận phản hồi mới.

Cần lưu ý rằng định dạng loại dữ liệu và mã định danh chỉ xác định mục tiêu liên kết. Muốn hiển thị tên, đường dẫn hoặc xác minh sâu hơn rằng đối tượng nghiệp vụ còn tồn tại, ứng dụng tích hợp cần đăng ký bộ cung cấp thông tin cho loại dữ liệu đó.

# Những tình huống sử dụng phù hợp

Tính năng bình luận dữ liệu đặc biệt hữu ích trong các quy trình có nhiều người tham gia:

- Biên tập viên yêu cầu tác giả sửa nội dung trước khi xuất bản.
- Người kiểm duyệt cần xác minh một bình luận của độc giả.
- Quản trị viên SEO đề nghị cập nhật tiêu đề hoặc mô tả.
- Nhân viên nội dung trao đổi về cách phân loại bài viết.
- Quản lý đánh dấu một vấn đề đã xử lý nhưng vẫn muốn giữ lịch sử.
- Thành viên cần xem lại tất cả chủ đề đã tạo hoặc những nơi mình được nhắc đến.

So với một hệ thống chat độc lập, nội dung trao đổi trong EzyArticle luôn đi cùng dữ liệu nguồn. So với ghi chú đơn lẻ, cấu trúc theo luồng giúp nhiều người phối hợp và theo dõi kết quả rõ ràng hơn.

# Kết luận

Bình luận dữ liệu biến EzyArticle từ một công cụ quản lý nội dung thành không gian cộng tác cho đội ngũ vận hành. Mỗi cuộc trao đổi có ngữ cảnh rõ ràng, người phụ trách có thể được nhắc tên, tiến độ được thể hiện bằng trạng thái và toàn bộ lịch sử vẫn được giữ lại để tra cứu.

Thiết kế dựa trên loại dữ liệu và mã định danh cũng giúp tính năng không bị giới hạn ở bài viết. Bất kỳ loại thực thể nào được tích hợp với hệ thống quản trị đều có thể trở thành đối tượng của một cuộc thảo luận nội bộ.