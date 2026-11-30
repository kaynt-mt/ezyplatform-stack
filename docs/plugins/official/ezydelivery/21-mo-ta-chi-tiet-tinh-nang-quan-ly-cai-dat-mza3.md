<!--
Mirrored from official marketplace documentation.
Source: https://ezyplatform.com/market/items/ezydelivery/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-cai-dat-MzA3
API: https://ezyplatform.com/api/v1/projects/ezydelivery/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-cai-dat-MzA3/markdown?lang=vi
Plugin: ezydelivery | Fetched: 2026-11-30 | Lang: vi
Do not edit by hand — rerun target/mirror_official_docs.py to refresh.
-->

# Mô tả chi tiết tính năng quản lý cài đặt

Tính năng `quản lý cài đặt` cho phép bạn tùy chỉnh các thông số hoạt động của hệ thống để phù hợp với nhu cầu và quy trình làm việc của mình. Tại đây, bạn có thể thiết lập các thông tin cơ bản cho vận đơn, cấu hình các tùy chọn phân chia đơn hàng, tích hợp với các dịch vụ theo dõi vận đơn bên ngoài và quản lý việc tính hoa hồng cho cộng tác viên.Các cài đặt này ảnh hưởng đến nhiều khía cạnh của tính năng bao gồm vận chuyển, đơn hàng, sản phẩm và giao diện.
# Giao diện hiển thị quản lý cài đặt
![gd cd.png](/api/v1/media/3d64d0b53c345c5e1ca20de904b6e0b04e1cbd057b3c859040905b8cd457c21b.png)
![gd cd 2.png](/api/v1/media/5be47c844ad5a54293981034b47a429c90d0c6531d83bac93a8278c1ae9ac842.png)
Giao diện tính năng "Cài đặt" được chia làm 4 phần chính:
-Nhập mã vận đơn: Cài đặt các thông tin liên quan đến vận đơn.
-Phân chia mã đơn: Cài đặt các thông tin liên quan đến việc phân chia đơn hàng.
-Dịch vụ theo dõi vận đơn bên ngoài:Cho phép người dùng thiết lập mẫu đường dẫn để theo dõi vận đơn từ các dịch vụ bên ngoài.
-Hoa hồng cộng tác viên:Cho phép người dùng quản lý quá trình tính hoa hồng cho cộng tác viên dựa trên vận đơn của khách hàng.
Giao diện được thiết kế đơn giản, rõ ràng, dễ sử dụng.Các trường thông tin được sắp xếp theo dạng form, giúp người dùng dễ dàng nhập liệu và theo dõi.Nút "Lưu" được đặt ở cuối mỗi phần để người dùng lưu lại các thay đổi.
# Hướng dẫn sử dụng

Để cài đặt hệ thống, bạn cần thực hiện theo các bước sau: 
B1: Nhập mã vận đơn: Cấu hình các thông tin cơ bản cho vận đơn như: `tiền tệ, khoảng giá, trọng lượng, quốc gia, kích thước tem và thời gian vận chuyển`. Nhằm thiết các quốc gia giữa đầu vào và đầu ra.Ví dụ, kết quả cài đặt hiển thị như dưới đây.
![các qg .png](/api/v1/media/28fbf728f3dbcb65c5faf7bca13d5319184c9abd3f3570be1f461f8e94c58e35.png)
B2: Phân chia mã đơn: Thiết lập nhập hoặc các tùy chọn liên quan đến phân chia đơn hàng, bao gồm:  `bật/tắt thông báo, thời gian trễ, kho nhận hàng, tên sản phẩm, giá vận chuyển, người trả phí, kích thước giấy in và thời gian giao hàng`. Nhằm thiết lập các kho chứa và các đại lý giữa đầu vào và đầu ra Ví dụ, kết quả cài đặt hiển thị như dưới đây.
![kho chứa 1.png](/api/v1/media/4b1dadeaf7fe9f3000178bdf5f1861d313785c3221373c6bcbb930aa34d64945.png)
![kho chứa chi tiết 1.png](/api/v1/media/f6b3dff5ce3483920cb9b4d6f0ccdbb7b4f92fa16a285c87d8dabc7709eec819.png)
![kho chứa 2..png](/api/v1/media/0128009d5e0767479f9871af55020c7344441a348358130eaf49c57336daac45.png)
![kho chứa chi tiết 2.png](/api/v1/media/5de9b0d026f7f9fba6cdef238a10a6ee6960232f6f85293f1e4825bf3d4cc815.png)
B3: Dịch vụ theo dõi vận đơn bên ngoài: Tích hợp với các dịch vụ theo dõi vận đơn khác bằng cách cung cấp mẫu đường dẫn, bộ chọn JavaScript và tùy chọn hiển thị iframe.Nhằm thiết lập mẫu đường dẫn để theo dõi vận đơn từ các dịch vụ bên ngoài.Ví dụ, dịch vụ vận chuyển VIETTELPOST như hiển thị dưới dây:
![dvvc.png](/api/v1/media/552b57446f7c6042a65e09202bab2f61d15eee281f986f5e833740946644c57a.png)
B4: Hoa hồng cho cộng tác viên ( tùy theo nhu cầu): Quản lý việc tính hoa hồng cho cộng tác viên thông qua việc bật/tắt và khởi động lại quá trình tính toán.Ví dụ, kết quả cài đặt hiển thị như dưới đây.
![gd tiếp thị.png](/api/v1/media/6c9a6441841c6007b1e1e19fceed39ba9b7d36d91258e25e2a55e50bb79977b2.png)
![chi tiết tiếp thị.png](/api/v1/media/b673eaad908bf8614584042053975267922f73e5e10857404107aee81be54886.png)
# Lưu ý

-Kiểm tra kỹ thông tin: Trước khi lưu bất kỳ thay đổi nào, hãy đảm bảo rằng tất cả các thông tin đã nhập đều chính xác. Sai sót trong cài đặt có thể ảnh hưởng đến quá trình xử lý vận đơn và các hoạt động liên quan.
-Giá trị mặc định: Các giá trị mặc định được cung cấp chỉ mang tính chất tham khảo. Hãy điều chỉnh chúng cho phù hợp với yêu cầu và quy trình làm việc cụ thể của bạn.
-JavaScript Selector: Đối với bộ chọn JavaScript nội dung theo dõi vận đơn, hãy kiểm tra kỹ lưỡng để đảm bảo rằng nó trỏ đến đúng phần tử trên trang web của dịch vụ theo dõi vận đơn bên ngoài.
-Tính năng hoa hồng: Chức năng tính hoa hồng cho cộng tác viên có thể yêu cầu cấu hình bổ sung. Hãy tham khảo tài liệu hướng dẫn chi tiết (nếu có) để biết thêm thông tin.
-Lưu thay đổi: Đừng quên nhấn nút "Lưu" sau khi hoàn tất việc cài đặt ở mỗi phần để đảm bảo các thay đổi được áp dụng.
-Thử nghiệm: Sau khi cài đặt, hãy thực hiện thử nghiệm với một vài đơn hàng mẫu để đảm bảo rằng mọi thứ hoạt động như mong đợi.
-Sao lưu cài đặt: Nên sao lưu lại những cài đặt sau khi chỉnh sửa thành công, để lỡ như có sự cố thì có thể khôi phục lại.