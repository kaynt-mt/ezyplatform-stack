<!--
Mirrored from official marketplace documentation.
Source: https://ezyplatform.com/market/items/ezyarticle/docs/huong-dan-tao-tap-tin-thong-qua-bai-viet
API: https://ezyplatform.com/api/v1/projects/ezyarticle/docs/huong-dan-tao-tap-tin-thong-qua-bai-viet/markdown?lang=vi
Plugin: ezyarticle | Fetched: 2026-11-30 | Lang: vi
Do not edit by hand — rerun target/mirror_official_docs.py to refresh.
-->

#Giới thiệu
Trong quá trình quản trị website, đôi khi bạn không chỉ cần tạo các bài viết thông thường để hiển thị nội dung cho người đọc, mà còn cần tạo những tập tin dạng văn bản để phục vụ cho các mục đích kỹ thuật như xác minh website, cấu hình quảng cáo, khai báo dữ liệu hoặc cung cấp nội dung đặc biệt theo một đường dẫn riêng.

Thay vì phải truy cập trực tiếp vào hosting hoặc chỉnh sửa mã nguồn, quản trị viên có thể tạo tập tin ngay thông qua tính năng Bài viết trên hệ thống quản trị website. Cách làm này giúp thao tác đơn giản hơn, dễ kiểm soát nội dung và phù hợp với cả những người không có nhiều kinh nghiệm kỹ thuật.Bài viết dưới đây sẽ hướng dẫn bạn cách tạo tập tin thông qua bài viết trên website, từ bước tạo nội dung, thiết lập đường dẫn, chọn loại bài viết cho đến kiểm tra kết quả sau khi xuất bản.

#Tạo bài viết mới với tên ads.txt

Đầu tiên, quản trị viên đăng nhập vào trang quản trị website trên EzyPlatform.Tại menu bên trái, chọn mục Các bài viết, sau đó chọn Tạo để bắt đầu tạo nội dung mới.
Ở ô tiêu đề bài viết, ví dụ nhập như ảnh dưới đây:

![11.png](/api/v1/media/a047c176f01a55091b968eb37c81c08449e9ed9a034592473c8dd4fb460146f2.png)

Sau khi nhập xong nội dung, nhấn **Xuất bản** để lưu bài viết.

**Lưu ý:** Mã pub-... trong ví dụ cần được thay bằng mã nhà xuất bản AdSense thực tế của website bạn đang cấu hình.

#Chỉnh sửa bài viết và thiết lập đúng dạng file

Sau khi bài viết được tạo, hệ thống sẽ chuyển sang giao diện chỉnh sửa bài viết. Ở cột cấu hình bên phải, bạn tìm đến phần Cuối đường dẫn, Loại bài viết, Kiểu nội dung như ví dụ bên dưới.

![12.png](/api/v1/media/17f4e605d11e96eab4ec26da0c46b2fdcfff1380213eb0ec9b872d4797162045.png)

Sau khi đã nhập nội dung, thiết lập cuối đường dẫn,quản trị viên nhấn nút **lưu** để cập nhật cấu hình.

#Kiểm tra tập tin ngoài website
Sau khi lưu thành công, mở trình duyệt và truy cập trực tiếp vào đường dẫn tập tin vừa tạo.Nếu cấu hình đúng, trình duyệt sẽ hiển thị nội dung tập tin dưới dạng văn bản như sau đây:


![13.png](/api/v1/media/ce792afcb8f647097f257325a161fc36b0b2fda2af9edace42ede7013c423b62.png)

#Kiểm tra trạng thái website và hoàn tất yêu cầu trong AdSense

Sau khi đã dán mã AdSense vào website và gửi yêu cầu xem xét, bạn nên quay lại mục **Trang web trong Google AdSense** để kiểm tra trạng thái của website. Lúc này, website có thể hiển thị trạng thái **Cần xem xét**, nghĩa là Google đang chuẩn bị kiểm tra và đánh giá website trước khi cho phép hiển thị quảng cáo chính thức.

![13.1.png](/api/v1/media/f91436e4d8747317efb587aa0cd2e2b12edde6787e8d8ab25ece21e0b1862165.png)

Ngoài mã AdSense, Google cũng có thể hiển thị thêm phương thức xác minh bằng **Đoạn mã ads.txt**. Nếu chọn phương thức này, bạn cần **Xác minh** dòng mã mà Google cung cấp.Trong đó, phần **Xác minh quyền sở hữu trang web** có thể đã được đánh dấu hoàn thành nếu Google nhận diện được mã AdSense, ví dụ có dạng như ảnh bên dưới:

![14.png](/api/v1/media/f824a11cf31acd82d798a443033d34591a7bacb8d711f740938e7f51869327b3.png)

Tiếp theo, tại mục **Đã yêu cầu xem xét**, Google sẽ thông báo rằng hệ thống đang kiểm tra website. Quá trình này có thể mất vài ngày, trong một số trường hợp có thể lâu hơn tùy vào tình trạng website và nội dung hiện có.

![13.2.png](/api/v1/media/e9ac27318b20d6210f65dfd759f385546f5ef5563c42b4e6ca36b75fd6f51a24.png)
![13.3.png](/api/v1/media/8d16bbc53c5c98215a308e416ab4efff46eaa6ce9ee09a8a930cc7491cff9e0d.png)

Trong một số trường hợp, AdSense sẽ yêu cầu bạn tạo thông báo yêu cầu đồng ý cho website.Tại phần **Tạo thông báo yêu cầu đồng ý cho trang web của bạn**, Google sẽ hiển thị các lựa chọn thiết lập thông báo bằng CMP của Google hoặc một CMP khác được chứng nhận. Với người mới, bạn có thể chọn phương án sử dụng CMP của Google theo gợi ý có sẵn trên giao diện.

![15.png](/api/v1/media/979c879edd9259b6210a07eae33537393eb3000603cbab12bd9a9b8555aca5f3.png)

Sau khi chọn phương án phù hợp, bạn nhấn **Gửi** để lưu thiết lập. Nếu thao tác thành công, mục này sẽ chuyển sang trạng thái hoàn tất và hiển thị dấu tích màu xanh.

![16.png](/api/v1/media/831cb45ae62dc6f0f84c6303242ecf690a25e4ef81a8429e5ee803cbfddd9e0f.png)

Khi cả ba phần gồm Xác minh quyền sở hữu trang web, Đã yêu cầu xem xét và Tạo thông báo yêu cầu đồng ý đều được ghi nhận, website sẽ ở trạng thái sẵn sàng hơn để Google tiếp tục quá trình xét duyệt và bật quảng cáo sau khi đủ điều kiện.

![17.png](/api/v1/media/683236359032a27a2be0e44c53a7227f02c38f4385d381684c82fb1c9cb85f03.png)

#Lưu ý khi tạo tập tin thông qua bài viết

- Bạn nên đặt tên tập tin ngắn gọn, đúng mục đích sử dụng và đúng định dạng được yêu cầu.

- Không nên thêm nội dung trang trí, hình ảnh hoặc các đoạn văn bản không liên quan vào tập tin kỹ thuật.

- Với các tập tin yêu cầu định dạng chính xác, cần sao chép đúng nội dung từ hệ thống cung cấp.

- Nếu tập tin dùng để xác minh hoặc kết nối với nền tảng bên ngoài, hãy kiểm tra lại đường dẫn sau khi tạo để đảm bảo nền tảng đó có thể truy cập được.

- Mỗi tập tin nên có một đường dẫn riêng, tránh đặt trùng với bài viết hoặc trang đã tồn tại trên website.

- Kiểm tra lại trạng thái website và hoàn tất yêu cầu còn thiếu trong trang AdSense.