<!--
Mirrored from official marketplace documentation.
Source: https://ezyplatform.com/market/items/ecommerce/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-cac-ngan-hang
API: https://ezyplatform.com/api/v1/projects/ecommerce/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-cac-ngan-hang/markdown?lang=vi
Plugin: ecommerce | Fetched: 2026-11-30 | Lang: vi
Do not edit by hand — rerun target/mirror_official_docs.py to refresh.
-->

# Mô tả chi tiết tính năng quản lý các ngân hàng

Danh sách ngân hàng trong **E-Commerce > Các ngân hàng** là danh mục dùng chung cho cả website: khi thêm tài khoản nhận tiền cho cửa hàng, bạn chọn ngân hàng từ danh mục này, và khi khách thanh toán bằng chuyển khoản, plugin dùng **Mã BIN** của ngân hàng để tạo mã QR. Bài viết này giải thích kết quả mà khách nhìn thấy ở trang thanh toán, sau đó hướng dẫn tải, thêm, kích hoạt và chỉnh sửa ngân hàng trong trang quản trị.

# Ngân hàng xuất hiện ở đâu trên website

Khi khách chọn thanh toán bằng chuyển khoản ở trang thanh toán, website hiện phần **Thông tin chuyển khoản** với các tài khoản ngân hàng đang kích hoạt của cửa hàng mặc định:

![Thông tin chuyển khoản ở trang thanh toán](/api/v1/media/d1c0ea4e5a07147f112b406c32248be1718a27b7e4ff25ac50694c34d0a12276.png)

1. **Tên ngân hàng (Mã)**: lấy từ trường **Tên** và **Mã** của ngân hàng trong trang **Các ngân hàng**. Số tài khoản, chủ tài khoản và chi nhánh lấy từ tài khoản ngân hàng của cửa hàng.
2. **Mã QR**: được tạo theo chuẩn VietQR từ **Mã BIN** của ngân hàng, số tài khoản, số tiền và nội dung chuyển khoản của đơn hàng. Khách quét mã bằng ứng dụng ngân hàng hoặc bấm **Tải xuống mã QR** để lưu ảnh.

Nút thanh toán bằng chuyển khoản ngân hàng chỉ hiện khi cửa hàng mặc định có ít nhất một tài khoản ngân hàng đang kích hoạt. Vì vậy cần hai bước: ngân hàng có trong danh mục và **Đã kích hoạt** (bài này), rồi thêm tài khoản ngân hàng cho cửa hàng mặc định (xem [quản lý các cửa hàng](/market/items/ecommerce/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-cac-cua-hang)).

# Danh sách ngân hàng

Trang **Các ngân hàng** liệt kê mọi ngân hàng trong hệ thống với logo, mã, mã BIN, tên, địa chỉ, trạng thái và thời điểm cập nhật. Bấm vào tên ngân hàng để mở trang chi tiết.

![Danh sách ngân hàng](/api/v1/media/d2fc5fc8617e279e369af2e9a4e0b58a12313034b411749936db8a3589c9b7f0.png)

1. **Thêm mới**: mở form thêm một ngân hàng bằng tay.
2. **Tải xuống các ngân hàng của Vietnam**: tải toàn bộ ngân hàng Việt Nam (tên, mã, mã BIN và logo) từ VietQR. Liên kết này chỉ hiện khi quốc gia Việt Nam đã có trong trang [Các quốc gia](/market/items/ecommerce/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-cac-quoc-gia). Ngân hàng đã có cùng mã sẽ được bỏ qua, ngân hàng mới được thêm với trạng thái **Chưa kích hoạt**.
3. **Tìm kiếm**, **Trạng thái** và **Giới hạn**: tìm theo mã, mã BIN hoặc tên (gõ từ khoá rồi nhấn Enter), lọc theo trạng thái và chọn số dòng mỗi trang.
4. **Mã BIN**: mã định danh ngân hàng gồm 6 chữ số (ví dụ `970436` của Vietcombank), dùng để tạo mã QR chuyển khoản.
5. **Trạng thái**: **Đã kích hoạt**, **Chưa kích hoạt** hoặc **Đã lưu trữ**. Chỉ ngân hàng **Đã kích hoạt** mới có trong danh sách chọn khi thêm tài khoản ngân hàng cho cửa hàng.
6. **Các hành động**: biểu tượng máy bay giấy để kích hoạt ngân hàng đang chưa kích hoạt, biểu tượng ngắt liên kết để vô hiệu hoá ngân hàng đang kích hoạt, biểu tượng bút để sửa và thùng rác để xoá.

Sau khi tải danh sách từ VietQR, bạn chỉ cần kích hoạt những ngân hàng mà cửa hàng có tài khoản, các ngân hàng còn lại để nguyên trạng thái **Chưa kích hoạt** cho danh sách chọn gọn gàng.

# Thêm và sửa ngân hàng

Dùng form **Thêm ngân hàng** khi ngân hàng chưa có trong danh sách tải về, hoặc khi website không dùng dữ liệu từ VietQR.

![Thêm ngân hàng](/api/v1/media/a2f0511720835064b7753b24d8cf3809d63ae090971c8f34db63e02c348ec08f.png)

1. **Mã** (bắt buộc): tên viết tắt của ngân hàng, ví dụ `VCB`, `MB`. Mã không được trùng với ngân hàng khác và được hiện trong ngoặc sau tên ngân hàng ở trang thanh toán.
2. **Mã BIN**: không bắt buộc khi lưu và cũng không được trùng. Hãy nhập đúng mã BIN của ngân hàng, vì mã QR chuyển khoản được tạo từ mã này: sai hoặc thiếu mã BIN thì ứng dụng ngân hàng của khách không đọc được mã QR.
3. **Tên** (bắt buộc): tên đầy đủ của ngân hàng, hiện ở trang thanh toán.
4. **Logo** và **Banner Image**: chọn ảnh từ thư viện media. Logo hiện trong danh sách ngân hàng.
5. **Trạng thái**: chọn **Đã kích hoạt** để có thể dùng ngân hàng cho tài khoản của cửa hàng ngay.

**Địa chỉ** và **URL** (website của ngân hàng) là thông tin tham khảo; trong danh sách, bấm vào logo sẽ mở URL này. Bấm **Gửi đi** để lưu.

Để sửa, bấm biểu tượng bút ở cột **Các hành động** hoặc nút **Sửa** ở trang chi tiết. Trang **Sửa ngân hàng** có các trường giống hệt form thêm mới.

# Chi tiết và xoá ngân hàng

Trang **Chi tiết ngân hàng** hiện toàn bộ thông tin của ngân hàng cùng thời điểm tạo và cập nhật, kèm nút **Sửa** và **Xoá**.

![Chi tiết ngân hàng](/api/v1/media/eea2b298339fbd6d38cdbfa9c9dc04f5b5ed6dc1f0983c743073bb6618b61b6b.png)

Nút **Xoá** (ở đây hoặc biểu tượng thùng rác trong danh sách) xoá hẳn ngân hàng sau khi bạn xác nhận. Plugin không kiểm tra ngân hàng có đang được tài khoản nào của cửa hàng sử dụng hay không, và tài khoản đang dùng ngân hàng đã xoá sẽ không còn tạo được mã QR. Vì vậy, với ngân hàng không còn dùng, hãy vô hiệu hoá hoặc chuyển sang **Đã lưu trữ** thay vì xoá.
