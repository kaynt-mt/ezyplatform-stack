<!--
Mirrored from official marketplace documentation.
Source: https://ezyplatform.com/market/items/ecommerce/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-cac-bang-gia
API: https://ezyplatform.com/api/v1/projects/ecommerce/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-cac-bang-gia/markdown?lang=vi
Plugin: ecommerce | Fetched: 2026-11-30 | Lang: vi
Do not edit by hand — rerun target/mirror_official_docs.py to refresh.
-->

# Mô tả chi tiết tính năng quản lý các bảng giá

Bảng giá cho phép đặt trước giá mới cho một nhóm sản phẩm trong một khoảng thời gian, ví dụ chương trình khuyến mãi cuối tuần hay dịp Tết. Khi đến thời điểm bắt đầu, hệ thống tự đổi giá bán của các sản phẩm sang giá trong bảng giá; khi đến thời điểm kết thúc, giá được trả về như trước lúc áp dụng. Quản trị viên không phải sửa giá từng sản phẩm hai lần.

Bài viết đi theo vòng đời của một bảng giá: tạo bảng giá ở trạng thái nháp, thêm sản phẩm và giá mới, lên lịch, rồi theo dõi hệ thống áp dụng và kết thúc bảng giá. Ví dụ dưới đây là bảng giá "Khuyến mãi cuối tuần" của cửa hàng Tiệm bánh Mây, giảm giá bánh kem, bánh ngọt và bánh nâu.

# Cách bảng giá hoạt động

Trước khi đi vào từng màn hình, phần này tóm tắt các khái niệm để bạn biết mỗi thiết lập ảnh hưởng tới đâu.

## Các kiểu bảng giá

- **Áp dụng theo lịch trình**: kiểu dùng cho các chương trình giá có thời hạn. Hệ thống tự áp dụng bảng giá khi đến **Bắt đầu áp dụng lúc** và tự kết thúc khi đến **Kết thúc áp dụng lúc**. Các phần tiếp theo của bài mô tả kiểu này.
- **Giảm giá hàng loạt**: không cần tạo tay. Mỗi lần dùng hành động hàng loạt **Giảm giá các sản phẩm** ở trang **Các sản phẩm**, hệ thống giảm giá ngay và tự tạo một bảng giá "Bulk Discount" ở trạng thái **Đã áp dụng** cho mỗi cửa hàng, lưu lại giá trước và sau khi giảm của từng sản phẩm để tra cứu. Bảng giá này không tự kết thúc; để trả giá cũ, dùng hành động **Huỷ giảm giá các sản phẩm**.
- **Áp dụng thủ công**: hiện chỉ được lưu lại, chưa có thao tác nào áp dụng loại bảng giá này vào giá sản phẩm. Hãy dùng **Áp dụng theo lịch trình** khi muốn giá thật sự thay đổi.

## Các trạng thái

Trạng thái được chọn trong form thêm hoặc sửa bảng giá. Với kiểu **Áp dụng theo lịch trình**:

- **Nháp**: đang soạn, hệ thống bỏ qua bảng giá.
- **Đã lập lịch**: chờ đến **Bắt đầu áp dụng lúc** để áp dụng.
- **Đã áp dụng**: hệ thống đã đổi giá sản phẩm, chờ đến **Kết thúc áp dụng lúc** để kết thúc.
- **Đã kết thúc**: giá sản phẩm đã được trả về như trước khi áp dụng.
- **Đã xoá**: bảng giá đã bị xoá.

Hai trạng thái **Đã áp dụng** và **Đã kết thúc** do hệ thống tự chuyển; quản trị viên chỉ cần chuyển bảng giá từ **Nháp** sang **Đã lập lịch** khi đã sẵn sàng.

## Trình áp dụng bảng giá

Việc áp dụng và kết thúc do **Trình áp dụng bảng giá sản phẩm** thực hiện. Trình này chạy nền, kiểm tra các bảng giá vài giây một lần và được bật, dừng, khởi động lại ở **E-Commerce > Cài đặt** (xem bài [quản lý cài đặt](/market/items/ecommerce/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-cai-dat)). Nếu trình này đang dừng, bảng giá **Đã lập lịch** sẽ không được áp dụng dù đã đến giờ.

# Danh sách bảng giá

Vào menu **E-Commerce > Các bảng giá**.

![Menu Các bảng giá](/api/v1/media/06bf107260789a36d3fc4a820b7dc11e7bfe655f3966dd277180459ebe3968a1.png)

1. **Các bảng giá**: danh sách toàn bộ bảng giá của các cửa hàng.

![Danh sách bảng giá](/api/v1/media/6130423f074f65ba14d116a4ed24e7ae5d40307395d8aebc08ecdeb2eed9f70e.png)

1. **Thêm mới**: mở form tạo bảng giá.
2. Bộ lọc theo **Trạng thái**, **Kiểu** và ô **Tìm kiếm** theo từ khoá.
3. **Các hành động**: xem chi tiết, sửa và xoá bảng giá.

Bảng còn cho biết cửa hàng, người tạo, thời gian bắt đầu, kết thúc và trạng thái của từng bảng giá. Trong ảnh, "Khuyến mãi cuối tuần" đã chạy xong (**Đã kết thúc**), còn "Khuyến mãi Tết" vẫn đang là **Nháp**.

# Tạo bảng giá

Bấm **Thêm mới** để mở trang **Thêm bảng giá**. Nên tạo bảng giá ở trạng thái **Nháp**, thêm sản phẩm xong rồi mới lên lịch.

![Form thêm bảng giá](/api/v1/media/33de3e5309b8c3c4671ad8aa05e3c99fc7a0bef718a4035a33ee06edbc7832fc.png)

1. **Cửa hàng**: gõ để chọn cửa hàng sở hữu bảng giá (mặc định là cửa hàng mặc định). **Kiểu** (bắt buộc): chọn **Áp dụng theo lịch trình**.
2. **Tên**: mã nội bộ, nên viết không dấu, ví dụ `khuyen-mai-cuoi-tuan`. **Tên hiển thị** (bắt buộc) và **Mô tả** giúp nhận ra bảng giá trong danh sách.
3. **Được lặp lại**, **Kiểu lịch lặp lại** (hàng ngày, hàng tuần, hàng tháng, hàng quý, hàng năm) và bốn ô **Cho tất cả kênh bán hàng**, **Cho tất cả chi nhánh**, **Cho tất cả nhóm người dùng**, **Cho tất cả người dùng**: hiện được lưu kèm bảng giá để tham khảo nhưng chưa ảnh hưởng tới việc áp dụng. Bảng giá luôn chạy một lần và giá mới áp dụng cho mọi khách hàng. Khi đánh dấu **Được lặp lại**, bắt buộc phải chọn **Kiểu lịch lặp lại**.
4. **Bắt đầu áp dụng lúc** và **Kết thúc áp dụng lúc**: chọn ngày giờ trong lịch. Luôn nhập cả hai: nếu bỏ trống, thời điểm được coi là đã qua và bảng giá sẽ được áp dụng rồi kết thúc gần như ngay khi chuyển sang **Đã lập lịch**.
5. **Trạng thái**: để **Nháp**.
6. **Gửi đi**: lưu bảng giá và chuyển sang trang chi tiết.

# Trang chi tiết bảng giá

Trang chi tiết hiển thị toàn bộ thông tin của bảng giá và danh sách sản phẩm trong bảng giá.

![Chi tiết bảng giá](/api/v1/media/3e3944e3f9e71267f1eded40da7c773bc969221d636acc0d57fc316961ed5d72.png)

1. **Sửa**: mở form sửa bảng giá, có các trường giống form thêm mới.
2. **Trạng thái** hiện tại của bảng giá.
3. **Xoá**: xoá bảng giá (chuyển sang trạng thái **Đã xoá**).
4. **Thêm mới**: chuyển phần **Các sản phẩm** sang chế độ chọn sản phẩm để thêm vào bảng giá.

# Thêm sản phẩm vào bảng giá

Mỗi sản phẩm trong bảng giá có giá bán và giá gốc riêng sẽ được áp dụng. Có hai cách thêm: từng sản phẩm với giá tự nhập, hoặc nhiều sản phẩm cùng lúc theo phần trăm chiết khấu.

## Chọn sản phẩm

Sau khi bấm **Thêm mới**, phần **Các sản phẩm** liệt kê các sản phẩm chưa có trong bảng giá, kèm giá hiện tại của chúng.

![Chế độ chọn sản phẩm](/api/v1/media/8808c831373adb9ded343c1927ec1060a8ff153f801374b7fbf70b321c03b888.png)

1. **Xong**: kết thúc việc thêm, quay lại danh sách sản phẩm đã có trong bảng giá.
2. **Hành động hàng loạt** và **Thực thi**: dùng cho cách thêm nhiều sản phẩm (xem bên dưới).
3. **Tìm kiếm**: lọc sản phẩm theo từ khoá, ví dụ "banh".
4. Nút **+** ở cột **Các hành động**: thêm một sản phẩm với giá tự nhập.

## Thêm từng sản phẩm

Bấm nút **+** của sản phẩm để mở hộp thoại **Thêm sản phẩm vào bảng giá**. Ví dụ dưới đây đặt bánh kem còn 70,000 VND trong thời gian khuyến mãi.

![Hộp thoại Thêm sản phẩm vào bảng giá](/api/v1/media/ee8d7b127b87e764a993d225a39f3a38714537c072397e223c20709368b8004f.png)

1. **Số lượng** (bắt buộc): số lượng sản phẩm dành cho bảng giá, hiển thị ở cột **Còn lại**.
2. **Loại tiền** (bắt buộc) của giá.
3. **Giá** và **Giá gốc** sẽ được áp dụng. Nếu để 0, hệ thống dùng giá hiện tại của sản phẩm. **Phần trăm chiết khấu** được tự tính từ hai giá này (ví dụ 70,000 so với 100,000 là 30%).

Bấm **Lưu** để thêm. Nút sửa ở mỗi dòng sản phẩm mở lại hộp thoại này để đổi số lượng hoặc giá.

## Thêm nhiều sản phẩm theo phần trăm chiết khấu

Để giảm cùng một mức cho nhiều sản phẩm, đánh dấu các sản phẩm cần thêm, chọn hành động hàng loạt **Thêm các sản phẩm vào bảng giá** rồi bấm **Thực thi**.

![Hộp thoại Thêm các sản phẩm vào bảng giá](/api/v1/media/b236ae1a4f94eb252376d6a0c1d9c0f5caea2cfc4176bc214e180bac939bbe7c.png)

1. **Phần trăm chiết khấu** (bắt buộc, từ 0 đến 100).

Với mỗi sản phẩm được chọn, hệ thống lấy giá hiện tại theo loại tiền mặc định làm **Giá gốc**, trừ đi phần trăm chiết khấu để ra **Giá** mới, và lấy số lượng tồn kho làm **Số lượng**. Ví dụ bánh ngọt đang bán 80,000 VND, giảm 10% thành 72,000 VND với giá gốc 80,000 VND.

Ngoài hai hành động thêm và loại bỏ sản phẩm khỏi bảng giá, danh sách **Hành động hàng loạt** còn chứa các hành động của trang **Các sản phẩm** (xoá, lưu trữ, giảm giá, đổi trạng thái sản phẩm...). Các hành động này tác động trực tiếp lên sản phẩm chứ không chỉ lên bảng giá, nên cần chọn đúng hành động.

## Sản phẩm trong bảng giá

Bấm **Xong** để xem các sản phẩm đã thêm.

![Sản phẩm trong bảng giá](/api/v1/media/51518522b7a08796b0ab1fc2e8cd6b4e94dbb85f0d51e0e1e3ede152e6389d6d.png)

1. Mỗi dòng cho biết **Giá**, **Giá gốc** và **Phần trăm chiết khấu** sẽ được áp dụng, cùng **Còn lại**. Nút sửa mở hộp thoại sửa giá, nút tròn màu đỏ loại sản phẩm khỏi bảng giá. Có thể loại nhiều sản phẩm cùng lúc bằng hành động hàng loạt **Loại bỏ sản phẩm khỏi bảng giá**.

# Lên lịch và áp dụng bảng giá

Khi danh sách sản phẩm và giá đã đúng, bấm **Sửa** ở trang chi tiết, kiểm tra lại thời gian rồi chuyển trạng thái sang **Đã lập lịch**.

![Lên lịch bảng giá](/api/v1/media/de0bbed58dfd62a26295a6dcd544c417529feba60307f947fb8ab53f649cc5b7.png)

1. **Bắt đầu áp dụng lúc** và **Kết thúc áp dụng lúc** của chương trình. Ảnh này dùng khoảng thời gian ngắn vài chục giây để minh hoạ.
2. **Trạng thái**: **Đã lập lịch**.

Bấm **Gửi đi**. Từ lúc này, **Trình áp dụng bảng giá sản phẩm** sẽ xử lý bảng giá:

- Khi đến **Bắt đầu áp dụng lúc**, giá bán, giá gốc và chiết khấu của từng sản phẩm được đổi sang giá trong bảng giá, và giá đang bán ngay lúc đó được ghi nhớ lại. Bảng giá chuyển sang **Đã áp dụng**.
- Khi đến **Kết thúc áp dụng lúc**, giá của từng sản phẩm được trả về giá đã ghi nhớ lúc áp dụng. Bảng giá chuyển sang **Đã kết thúc**.

![Bảng giá đã được áp dụng](/api/v1/media/6667143f527b10a38c66e37f40d41f8ff9dfa1b3d62698f9527e9e3ee3010cbb.png)

1. **Trạng thái** chuyển sang **Đã áp dụng** khi đến giờ bắt đầu, trong ví dụ là lúc giá bánh kem đổi từ 80,000 VND sang 70,000 VND, bánh ngọt và bánh nâu sang 72,000 VND.

Mỗi lần áp dụng hoặc kết thúc, thay đổi giá được ghi vào lịch sử giá của từng sản phẩm.

# Lưu ý

- Bật **Trình áp dụng bảng giá sản phẩm** trong **E-Commerce > Cài đặt**, nếu không bảng giá sẽ không được áp dụng.
- Luôn nhập cả **Bắt đầu áp dụng lúc** và **Kết thúc áp dụng lúc** trước khi chuyển sang **Đã lập lịch**.
- Nếu một sản phẩm đổi giá trong lúc bảng giá đang áp dụng, khi kết thúc giá vẫn được trả về mức trước lúc áp dụng, nên thay đổi đó sẽ bị ghi đè. Hãy đổi giá sản phẩm sau khi bảng giá kết thúc.
- Giá trong bảng giá áp dụng cho sản phẩm, không áp dụng riêng cho từng màu sắc, kích thước, chất liệu.
