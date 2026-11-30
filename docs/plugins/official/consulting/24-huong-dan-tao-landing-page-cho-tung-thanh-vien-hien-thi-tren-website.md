<!--
Mirrored from official marketplace documentation.
Source: https://ezyplatform.com/market/items/consulting/docs/huong-dan-tao-landing-page-cho-tung-thanh-vien-hien-thi-tren-website
API: https://ezyplatform.com/api/v1/projects/consulting/docs/huong-dan-tao-landing-page-cho-tung-thanh-vien-hien-thi-tren-website/markdown?lang=vi
Plugin: consulting | Fetched: 2026-11-30 | Lang: vi
Do not edit by hand — rerun target/mirror_official_docs.py to refresh.
-->

#Giới thiệu
Trong quá trình xây dựng website tư vấn, luật, doanh nghiệp hoặc đội nhóm, việc tạo **trang Landing Page** riêng cho từng thành viên là rất quan trọng.
Trang này giúp hiển thị:

- Thông tin cá nhân
- Kinh nghiệm chuyên môn
- Hình ảnh đại diện
- Thông tin liên hệ
- Nội dung giới thiệu dịch vụ

👉 Khi người dùng click vào thành viên trên website, hệ thống sẽ mở trang Landing Page cá nhân tương ứng.Để thực hiện, bạn có thể làm theo 2 cách sau.
#Cách 1: Tạo Landing Page cơ bản trực tiếp trong hệ thống
##Bước 1: Tạo bài viết Landing Page cho thành viên
![1.png](/api/v1/media/908e3f0555dad93abe72044028166aae267e2d8ba73a30997d4aa42e0b4e9040.png)
![2.png](/api/v1/media/c24d22a118fc243c86305596e28550b32baed0ba4993c613ea470aee14604b53.png)

Thực hiện: Vào menu chọn mục ***Các bài viết → Tạo bài viết***

Sau đó:

- Nhập Tiêu đề (Ví dụ: Luật sư Chử Đức Toàn)
- Nhập nội dung Landing Page gồm:
- Giới thiệu
- Lĩnh vực chuyên môn
- Kinh nghiệm
- Thành tựu
- Liên hệ tư vấn

👉 Có thể chèn thêm:

- Hình ảnh
- Video
- Nút gọi điện(nếu cần)
- Nút đăng ký tư vấn( nếu cần)
##Bước 2: Chọn loại bài viết là Trang
![3.png](/api/v1/media/2f9d68bcb38c051108a8e72e16fd451014a54c5a1e6fc87d4151c807c77955a3.png)
Đây là bước rất quan trọng để bài viết hiển thị đúng mục ngoài website.Ở cột cấu hình bên phải:
👉 Tìm mục ***Loại bài viết → Chọn Trang***
👉 Sau khi hoàn tất → Nhấn ***Cập nhật / Xuất bản***
##Bước 3: Lấy đường dẫn Landing Page

![16.png](/api/v1/media/8513a00ca3d191f1fbc839121c72a9cafd6f7570244f5e984cbe2cbf930aef27.png)
![17.png](/api/v1/media/670335d7cc521d6d3234c04825353e6c852bc967788bb17d4701aff191ffd6b6.png)
Sau khi tạo bài viết, bạn sẽ mở phần review lên: ***Tại đường dẫn preview thành viên bạn vừa tạo, bạn xóa chữ Page và Preview  → Copy đường dẫn URL còn lại***

Ví dụ: "https://luatvicca.vn/luat-su-chu-duc-toan". Đây chính là đường dẫn Landing Page của thành viên.
##Bước 4: Gán Landing Page vào hồ sơ thành viên

![6.png](/api/v1/media/16fdeeea1a67d5e43ff9b9340d655487a93f65ac46ff54fd7e55def70a8a4785.png)
![7.png](/api/v1/media/22ed8d6d46507281778095c07e4d12fe808dfa59ddf968880d461c1b7ae612ca.png)
![8.png](/api/v1/media/c5fcaa94a068fb57fb4f7be756104366f0f3b18517f78379f1080c41efd68c32.png)

- Thực hiện: Vào mục ***Tư vấn → Các thành viên → Chọn thành viên cần chỉnh sửa → Chỉnh sửa***

- Tại mục: ***Website → Dán đường dẫn Landing Page vừa tạo vào. Sau đó → Gửi đi để lưu lại***

#Cách 2: Tạo Landing Page bằng Visual Studio Code (Nâng cao)

Cách này phù hợp khi bạn muốn:

- Thiết kế Landing Page đẹp hơn
- Có layout riêng
- Tùy chỉnh animation
- Tối ưu SEO tốt hơn
##Bước 1: Tạo file HTML Landing Page
Mở Visual Studio Code → Tạo file. Ví dụ: "chu-duc-toan.html"
![10.png](/api/v1/media/1e4e6b20ef30db0cca230dfc0e12c7a9ff85e1192c97a1a17566150598601ef1.png)
![11.png](/api/v1/media/1c0bd963ce5066e7ee935fcfc11b575db44d597544a11e264fb98c0cb1d1135e.png)

##Bước 2: Upload Landing Page lên Hosting

Sau khi thiết kế xong: Upload file lên hosting website .Ví dụ đường dẫn:"https://luatvicca.vn/landing/chu-duc-toan.html"

![14.png](/api/v1/media/5cc4921f4663feb5950e53edd288b151aa7bbf9ac969b4d585005015cb615c98.png)
##Bước 3: Gán link vào hồ sơ thành viên
Vào: ***Tư vấn → Các thành viên → Chỉnh sửa***.Dán link vào mục Website ➡️ Lưu lại
![13.png](/api/v1/media/94c465e68bcbbe716170c305a06cb181837b7d2e82dd67639b563e1ab3263c90.png)
![6.png](/api/v1/media/16fdeeea1a67d5e43ff9b9340d655487a93f65ac46ff54fd7e55def70a8a4785.png)
![7.png](/api/v1/media/22ed8d6d46507281778095c07e4d12fe808dfa59ddf968880d461c1b7ae612ca.png)
![15.png](/api/v1/media/2d9b36453eb7e37006af511b29a9c03123df69392132b633dd06164b28d49b67.png)
#Kiểm tra hiển thị ngoài Website
Sau khi hoàn tất việc tạo và gán đường dẫn Landing Page cho từng thành viên, bạn có thể truy cập vào trang danh sách thành viên trên website để kiểm tra hiển thị. Khi người dùng nhấp vào tên hoặc hồ sơ của một thành viên bất kỳ, hệ thống sẽ tự động chuyển đến trang Landing Page cá nhân tương ứng.
![4.png](/api/v1/media/279c76b69630d7f8bced4b3b2997e8285bed44113999e981649c11da5a551295.png)
![12.png](/api/v1/media/38844ae7a161e613debe9d339f44e7d17bccafcd6afc7f55284ca0818226b208.png)
➡️  Việc xây dựng trang Landing Page riêng cho từng thành viên không chỉ giúp website trở nên chuyên nghiệp và rõ ràng hơn mà còn góp phần tăng tỷ lệ khách hàng liên hệ tư vấn, nâng cao mức độ tin tưởng đối với đội ngũ chuyên môn và hỗ trợ tối ưu SEO cá nhân hiệu quả, từ đó giúp thành viên dễ dàng được tìm thấy trên công cụ tìm kiếm.
#Lưu ý quan trọng khi tạo Landing Page cho thành viên

✅ Nên sử dụng hình ảnh rõ nét, chuyên nghiệp để tạo thiện cảm và tăng độ tin tưởng cho khách hàng.
✅ Trình bày rõ ràng lĩnh vực hoạt động, kinh nghiệm, thành tựu hoặc dịch vụ mà thành viên cung cấp để khách hàng dễ dàng nắm bắt thông tin.
✅ Nên bổ sung các nút hành động như Gọi điện, Zalo, Messenger hoặc Email để khách hàng có thể liên hệ ngay khi cần tư vấn.
✅ Thêm biểu mẫu đăng ký giúp thu thập thông tin khách hàng tiềm năng và tăng tỷ lệ chuyển đổi.
✅ Đường dẫn Landing Page nên ngắn gọn, dễ nhớ và chứa tên thành viên hoặc từ khóa liên quan.
✅ Nội dung nên lặp lại hợp lý tên thành viên và lĩnh vực chuyên môn để tăng khả năng hiển thị trên công cụ tìm kiếm.
✅ Nếu có địa chỉ văn phòng, nên hiển thị bản đồ để khách hàng dễ dàng tìm đến.
✅ Thêm feedback hoặc nhận xét thực tế giúp tăng độ uy tín và tạo niềm tin.
✅ Trình bày các dự án, vụ việc hoặc kết quả tiêu biểu để chứng minh năng lực chuyên môn.