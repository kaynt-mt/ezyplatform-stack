<!--
Mirrored from official marketplace documentation.
Source: https://ezyplatform.com/market/items/ezycrm/docs/huong-dan-them-du-lieu-bo-sung-cho-khach-hang
API: https://ezyplatform.com/api/v1/projects/ezycrm/docs/huong-dan-them-du-lieu-bo-sung-cho-khach-hang/markdown?lang=vi
Plugin: ezycrm | Fetched: 2026-11-30 | Lang: vi
Do not edit by hand — rerun target/mirror_official_docs.py to refresh.
-->

#Giới thiệu

Để đáp ứng nhu cầu quản lý thông tin khách hàng đa dạng giữa các doanh nghiệp, EzyPlatform hỗ trợ tính năng **Dữ liệu bổ sung**, cho phép người quản trị tự định nghĩa và lưu trữ các trường dữ liệu mở rộng ngay trong hồ sơ khách hàng. Tính năng này giúp doanh nghiệp dễ dàng tùy biến hệ thống theo từng nghiệp vụ mà vẫn đảm bảo việc quản lý dữ liệu được tập trung và nhất quán. Trong nội dung dưới đây, bạn sẽ được hướng dẫn chi tiết cách thêm dữ liệu bổ sung cho khách hàng trên hệ thống.

#Truy cập mục Dữ liệu bổ sung

Sau khi mở hồ sơ của khách hàng cần cập nhật, bạn cuộn xuống phía dưới trang để tìm đến phần Dữ liệu bổ sung. Đây là khu vực dùng để lưu trữ các thông tin mở rộng ngoài những trường dữ liệu mặc định của hệ thống.

![2.png](/api/v1/media/0fd5f19d2ac67c2780de1b5a1b5ae88043b561065e08e7bf4bdf765c9c2b72b7.png)

Nếu khách hàng chưa có dữ liệu bổ sung nào, danh sách sẽ hiển thị trống. Ngược lại, các dữ liệu đã tạo trước đó sẽ được liệt kê ngay tại đây để bạn dễ dàng theo dõi và quản lý.

![1.png](/api/v1/media/dea4c0b9ff2f460ab0e3dd1c3e3effc23b8c4382cb65b6ae3ff4019b6e1cbf97.png)

Để thêm một trường dữ liệu mới, bạn chỉ cần nhấn vào nút **Thêm bên cạnh tiêu đề Dữ liệu bổ sung**. Hệ thống sẽ mở cửa sổ nhập thông tin, sẵn sàng để bạn khai báo dữ liệu cần lưu cho khách hàng.

#Nhập thông tin dữ liệu cần lưu

Sau khi cửa sổ Thêm dữ liệu khách hàng xuất hiện, bạn lần lượt điền các thông tin phù hợp với nhu cầu quản lý của doanh nghiệp như ví dụ ảnh bên dưới.

![2.png](/api/v1/media/5bcead7708b93725d4332575c8e6cb9fbfcf407285ccade8edef18dfd01cfb39.png)

Sau khi hoàn tất việc nhập thông tin, nhấn **Thêm** để lưu dữ liệu vào hồ sơ khách hàng.

# Kiểm tra dữ liệu sau khi lưu

Ngay sau khi thao tác hoàn tất, hệ thống sẽ tự động cập nhật danh sách Dữ liệu bổ sung trong hồ sơ khách hàng.Bạn sẽ thấy trường dữ liệu vừa tạo xuất hiện cùng với các thông tin như tên dữ liệu, giá trị, quyền ưu tiên và thời gian cập nhật. Từ đây, bạn có thể dễ dàng kiểm tra lại nội dung đã lưu, đồng thời sử dụng các biểu tượng ở cột Các hành động để chỉnh sửa hoặc xóa dữ liệu khi cần thiết.

![3.png](/api/v1/media/62b70af11cd5505657f63ac0f2ff3dc8b9c926061d813bac8ad39a6af63dc1d0.png)

Nếu doanh nghiệp cần lưu thêm nhiều thông tin mở rộng khác cho cùng một khách hàng, bạn chỉ cần tiếp tục thực hiện lại các bước trên. Nhờ đó, hồ sơ khách hàng sẽ ngày càng đầy đủ và đáp ứng tốt hơn nhu cầu quản lý theo từng nghiệp vụ cụ thể.

#Một số lưu ý khi sử dụng

- Nên đặt Tên dữ liệu (Key) theo một quy ước thống nhất, ưu tiên sử dụng tiếng Anh không dấu và dấu gạch dưới (snake_case) để thuận tiện cho việc tích hợp hoặc khai thác dữ liệu sau này.
- Chỉ nên tạo các trường dữ liệu thực sự cần thiết để tránh làm hồ sơ khách hàng trở nên phức tạp.
- Có thể sử dụng Giá trị số hoặc Giá trị thập phân khi cần thực hiện tính toán hoặc thống kê.
- Dữ liệu bổ sung có thể được cập nhật hoặc xóa bất cứ lúc nào mà không ảnh hưởng đến các thông tin mặc định của khách hàng.
- Chỉ người dùng có quyền phù hợp mới có thể thêm, chỉnh sửa hoặc xóa dữ liệu bổ sung.