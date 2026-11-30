<!--
Mirrored from official marketplace documentation.
Source: https://ezyplatform.com/market/items/ezymarketing/docs/huong-dan-quan-ly-url-lam-ngan-trong-ezymarketing
API: https://ezyplatform.com/api/v1/projects/ezymarketing/docs/huong-dan-quan-ly-url-lam-ngan-trong-ezymarketing/markdown?lang=vi
Plugin: ezymarketing | Fetched: 2026-11-30 | Lang: vi
Do not edit by hand — rerun target/mirror_official_docs.py to refresh.
-->

#Giới thiệu
Trong hoạt động marketing, việc sử dụng ***các đường dẫn (URL) rút gọn*** giúp bạn dễ dàng chia sẻ trên nhiều kênh, đồng thời quản lý và theo dõi hiệu quả chiến dịch một cách tập trung. Trên hệ thống EzyPlatform, chức năng Các URL được làm ngắn trong module EzyMarketing hỗ trợ bạn tạo và quản lý các đường dẫn này một cách đơn giản.

#Truy cập vào danh sách URL làm ngắn
Từ menu bên trái, bạn chọn **EzyMarketing → Các URL** được làm ngắn. Tại đây, hệ thống sẽ hiển thị danh sách tất cả các URL đã được tạo. Trong danh sách, bạn có thể xem các thông tin chính sau:

- Tiêu đề: Tên hiển thị giúp bạn dễ nhận diện link.
- Người tạo: Người đã thêm link rút gọn.
- URL ngắn: Đường dẫn đã được hệ thống rút gọn.
- URL thật: Đường dẫn gốc.
- Trạng thái: Cho biết link đang kích hoạt hay chưa kích hoạt.
- Các hành động: Thực hiện chỉnh sửa, xóa hoặc thao tác khác.
➡️ Ngoài ra, bạn có thể lọc theo trạng thái hoặc nhập từ khóa tìm kiếm để nhanh chóng tìm được URL cần quản lý.
![2.png](/api/v1/media/9aa1eaea24ea5ba6ed5c2a29480f9e46c3fb7cecbf5330dade1231666eb9006b.png)
#Cấu hình cách chuyển hướng Short Link
Đầu tiên, bạn vào mục **EzyMarketing → Cài đặt**.Bạn sẽ thấy phần phương thức chuyển hướng URL được làm ngắn có 2 cách và bạn có thể chọn:
- Ngay lập tức: Khi người dùng bấm vào short link, hệ thống chuyển thẳng sang URL đích.
- Qua trang trung gian: Khi người dùng click link, website sẽ hiển thị màn hình: "Đang chuyển hướng sang...".Sau vài giây mới chuyển sang URL đích.
![0.png](/api/v1/media/6e3df2780ffac44abb5dbc7e0dbf1f8b4ce04ddd986ec59f18933284902126d4.png)
#Thiết lập thời gian chờ chuyển hướng
Bạn cũng có thể, thiết lập thời gian chờ chuyển hướng. Tại mục **Độ trễ chuyển hướng url** được làm ngắn tính theo milliseconds.Ví dụ:

- 1000 = 1 giây
- 1500 = 1.5 giây
- 3000 = 3 giây
➡️ Sau khi bạn hoàn tất thiết lập,click vào nút **Lưu** để lưu lại.
![0.1.png](/api/v1/media/e30b4f6df8d06f9eabc1def138f9ac483aded2376e86a679d83ba1f0e9e79fc0.png)
#Thêm mới một URL rút gọn
Để tạo mới một URL, bạn nhấn nút **Thêm mới** ở góc trên bên phải màn hình. Form thêm mới sẽ hiển thị với các trường sau:

- Tiêu đề: Tên chiến dịch để dễ quản lý.(Ví dụ: Chiến dịch nghỉ lễ 30/4, Sale hè 2026, Shopee Flash Sale)
- URL thật*: Link đích muốn chuyển tới.(Ví dụ: "https://shopee.vn/latanh_30")
- utm_source: Nguồn traffic đến từ đâu.( Ví dụ:facebook/ google/ tiktok/ zalo)
- utm_medium: Loại traffic.(Ví dụ:cpc/ ads/ social )
- utm_campaign: Tên chiến dịch.(Ví dụ: nghi le/ sale thang 5/ black friday)
- utm_content: Dùng phân biệt mẫu quảng cáo.
- utm_term: Thường dùng cho keyword quảng cáo Google.(Ví dụ: ao thun nam/ vay cong so)
- Trạng thái: Chọn “Đã kích hoạt” nếu muốn sử dụng ngay, hoặc “Chưa kích hoạt” nếu chưa sẵn sàng triển khai.
➡️ Sau khi hoàn tất, bạn bấm Lưu để hệ thống tạo đường dẫn rút gọn mới. Nếu không muốn tiếp tục, bạn chọn **Hủy** để quay lại.
![1.png](/api/v1/media/22c1196627afffaaa10a4cc220545a4629a2946a7cdab38b383121c57cd09476.png)
![1.png](/api/v1/media/3838f1bef6d2c7f8a1c7780ebb9ce1b5c398c1d2ecf6a51e3bcab1b2da9c2d51.png)
#Kết quả sau khi tạo link
Sau khi tạo Short Link thành công, hệ thống sẽ hiển thị toàn bộ danh sách.Tại đây bạn có thể theo dõi và quản lý tất cả link đã tạo như ảnh bên dưới.
![2.png](/api/v1/media/9aa1eaea24ea5ba6ed5c2a29480f9e46c3fb7cecbf5330dade1231666eb9006b.png)

#Kiểm tra kết quả hiển thị

Nếu bạn bật chế độ: `Qua trang trung gian`. Khi người dùng người dùng click Short Link (ví dụ link này gắn với link đích dẫn đến cửa hàng của bạn Shopee) bạn sẽ thấy hiển thị một trang trung gian kiểu thế này:

![3.png](/api/v1/media/36593c017bc6df29d6688d1f481452bf3e148e7e70d3b751a71704747421397c.png)

Sau vài giây hệ thống sẽ chuyển sang link đích ví dụ Shopee, ví dụ:

![4.png](/api/v1/media/486e4abe884570ec9f676a346667215e3733b0fbc21de96151657f8371b472b6.png)

# Lợi ích khi sử dụng URL rút gọn
Chức năng quản lý URL trong EzyMarketing mang lại nhiều lợi ích thiết thực:

- Gọn đẹp chuyên nghiệp, Dễ nhớ
- Tăng CTR khi chia sẻ
- Theo dõi chiến dịch dễ dàng
- Hỗ trợ marketing đa kênh, Chống link dài xấu
- URL trung gian sẽ share dữ liệu cho các kênh thống kê ví dụ như Google Analytics