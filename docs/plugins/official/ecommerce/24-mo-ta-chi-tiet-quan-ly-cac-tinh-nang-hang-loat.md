<!--
Mirrored from official marketplace documentation.
Source: https://ezyplatform.com/market/items/ecommerce/docs/mo-ta-chi-tiet-quan-ly-cac-tinh-nang-hang-loat
API: https://ezyplatform.com/api/v1/projects/ecommerce/docs/mo-ta-chi-tiet-quan-ly-cac-tinh-nang-hang-loat/markdown?lang=vi
Plugin: ecommerce | Fetched: 2026-11-30 | Lang: vi
Do not edit by hand — rerun target/mirror_official_docs.py to refresh.
-->

# Mô tả chi tiết quản lý các tính năng hàng loạt

Thao tác hàng loạt cho phép quản trị viên chọn nhiều sản phẩm, thẻ hoặc đơn hàng cùng lúc rồi áp dụng một hành động cho tất cả, ví dụ giảm giá 20% cho cả nhóm bánh, chuyển nhiều sản phẩm sang ngừng kinh doanh hay cập nhật giá hàng trăm sản phẩm từ một file CSV, thay vì mở và sửa từng mục.

Bài viết đi từ cách dùng chung của ô **Hành động hàng loạt**, sang từng hành động với sản phẩm, rồi tới các hành động với thẻ và đơn hàng. Ví dụ trong bài dùng ba sản phẩm Bánh kem, Bánh Nâu và Bánh Ngọt của cửa hàng Tiệm bánh Mây.

# Thao tác hàng loạt có ở đâu

Ô **Hành động hàng loạt** nằm ở góc trên bên trái của các trang danh sách sau:

- **E-Commerce > Các sản phẩm**: đầy đủ các hành động với sản phẩm, mô tả chi tiết ở phần tiếp theo của bài.
- Danh sách sản phẩm trong trang chi tiết của một danh mục, bộ sưu tập, thẻ, kho chứa, đại lý hoặc bảng giá: cùng các hành động như trang **Các sản phẩm**, trừ hai hành động nhập số lượng sản phẩm từ file.
- **E-Commerce > Các thẻ**: xoá nhiều thẻ.
- **E-Commerce > Các đơn hàng**: xuất các đơn hàng ra file Excel.
- **E-Commerce > Các vận đơn**: cập nhật trạng thái, giao và in phiếu cho nhiều vận đơn, xem bài [quản lý vận đơn](/market/items/ecommerce/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-van-don).

# Cách thực hiện

Mọi trang danh sách dùng cùng một cách làm: chọn các dòng, chọn hành động, rồi bấm **Thực thi**.

![Thanh thao tác hàng loạt trên trang Các sản phẩm](/api/v1/media/4d5d94203f6f0f62e23206d399e95e88fc9d92c5367bde055bceaf289d10b9ad.png)

1. Tích ô ở đầu các dòng cần thao tác. Ô ở tiêu đề bảng chọn hoặc bỏ chọn tất cả các dòng đang hiển thị trên trang.
2. Dòng **Đã chọn N sản phẩm** cho biết số mục đang được chọn.
3. Chọn hành động trong ô **Hành động hàng loạt** rồi bấm **Thực thi**. Tuỳ hành động, hệ thống mở một hộp thoại để nhập thêm thông tin (phần trăm giảm giá, trạng thái mới, file giá...) hoặc hỏi xác nhận trước khi thực hiện.
4. Dùng ô **Tìm kiếm** và các bộ lọc **Kiểu**, **Trạng thái** để thu hẹp danh sách trước khi chọn.

Khi thực thi xong, hộp thoại đóng lại, các ô đã tích được bỏ chọn và danh sách tải lại để hiển thị dữ liệu mới. Nếu tài khoản quản trị không có quyền với hành động đó, góc màn hình hiện thông báo lỗi và không có gì thay đổi.

# Các hành động với sản phẩm

Trang **Các sản phẩm** có 15 hành động, chia thành sáu nhóm theo việc chúng thay đổi:

![Các hành động hàng loạt với sản phẩm](/api/v1/media/881146f9a6a7f9af626007f0346015d4f8f755b0362797a6afded7d40f4ba1c8.png)

1. Nhập giá hoặc số lượng sản phẩm từ file CSV hoặc Excel.
2. Xuất các sản phẩm ra file Excel.
3. Lưu trữ hoặc xoá các sản phẩm.
4. Giảm giá hoặc huỷ giảm giá các sản phẩm.
5. Chuyển các sản phẩm sang nháp, xuất bản, sắp ra mắt hoặc ngừng kinh doanh.
6. Cập nhật loại hoặc trạng thái của các sản phẩm về một giá trị bất kỳ.

Các hành động nhập từ file không cần chọn sản phẩm trước vì sản phẩm được xác định theo mã trong file. Hành động xuất file dùng các sản phẩm đã chọn. Các hành động còn lại chỉ áp dụng cho các sản phẩm đã tích chọn; nếu chưa chọn sản phẩm nào, bấm **Thực thi** sẽ không có gì thay đổi.

## Nhập giá từ file CSV hoặc Excel

Hai hành động **Nhập giá các sản phẩm từ tập tin CSV** và **Nhập giá các sản phẩm từ tập tin Excel** cập nhật giá của nhiều sản phẩm cùng lúc, dùng khi đổi bảng giá cả cửa hàng hay đồng bộ giá từ phần mềm bán hàng khác.

![Nhập giá các sản phẩm từ file CSV](/api/v1/media/09c101b08f3eeb50ffc2d5e68f0c382ec48ff44ae993dc7e7c64a9d2ee93b047.png)

1. Bấm **Chọn tập tin CSV** và chọn file trên máy, tên file hiện bên cạnh nút.
2. Bảng xem trước hiện các dòng đọc được từ file để bạn kiểm tra trước khi gửi. Hàng đầu tiên của file là tiêu đề và được bỏ qua; các cột lần lượt là: số thứ tự, mã sản phẩm, tên kích thước, tên màu sắc, tên chất liệu, số lượng, giá, giá gốc, mã tiền tệ ISO (ví dụ `VND`, `USD`). Số có dấu phẩy ngăn cách hàng nghìn (`90,000`) vẫn được đọc đúng.
3. Bấm **Gửi đi** để lưu. Góc màn hình hiện **Lưu thành công** và danh sách sản phẩm tải lại với giá mới.

Mỗi dòng được khớp với sản phẩm theo **mã sản phẩm**:

- Dòng để trống kích thước, màu sắc và chất liệu cập nhật giá chung của sản phẩm.
- Dòng có kích thước, màu sắc hoặc chất liệu cập nhật giá của biến thể tương ứng của sản phẩm.
- Có **Giá gốc** lớn hơn **Giá**, hệ thống tự tính phần trăm chiết khấu. Ví dụ dòng `banh-kem` ở trên có giá 90,000 và giá gốc 120,000 nên Bánh kem hiện chiết khấu 25%. Để trống **Giá gốc** thì sản phẩm không còn giá gốc và chiết khấu về 0%.

![Nhập giá các sản phẩm từ file Excel](/api/v1/media/dea90e6367ec85505e96eb786ba94fb1321ff51d3941641a88632e60f1bbd206.png)

Hộp thoại nhập từ Excel có cùng các cột, khác ở chỗ:

1. **Tải xuống tập tin mẫu** để lấy file Excel mẫu có sẵn tiêu đề cột và vài dòng ví dụ. File mẫu này có thể thay bằng file riêng ở mục **Mẫu danh sách giá sản phẩm để nhập** trong trang [cài đặt](/market/items/ecommerce/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-cai-dat).
2. **Chọn tập tin Excel** (`.xls` hoặc `.xlsx`) sau khi đã xoá các dòng ví dụ và điền giá của bạn. Cột được nhận theo tên tiêu đề ở hàng đầu, nên giữ nguyên các tiêu đề của file mẫu.
3. Bảng xem trước hiện dữ liệu đọc được. Kiểm tra rồi bấm **Gửi đi**.

## Nhập số lượng từ file CSV hoặc Excel

Hai hành động **Nhập số lượng sản phẩm từ tệp CSV** và **Nhập số lượng sản phẩm từ tệp Excel** chỉ có ở trang **Các sản phẩm**, dùng sau khi kiểm kho để cập nhật số lượng còn lại và đã bán của nhiều sản phẩm.

![Nhập số lượng sản phẩm từ file CSV](/api/v1/media/25c94edaa00801ce1d6e8b1d740ddd1520ec05e0fd24334e7293f1ed7f9a3f99.png)

1. Bảng mẫu trong hộp thoại cho thấy thứ tự cột: số thứ tự, mã sản phẩm, tên kích thước, tên màu sắc, tên chất liệu, số lượng, số lượng đã bán. Cũng như khi nhập giá, hàng đầu tiên là tiêu đề, sản phẩm được khớp theo mã và các cột kích thước, màu sắc, chất liệu dùng để chỉ ra biến thể cần cập nhật.

Chọn file, kiểm tra bảng xem trước rồi bấm **Gửi đi**.

## Xuất các sản phẩm ra file

Hành động **Xuất các sản phẩm ra tập tin** tải về máy một file Excel `.xlsx` chứa các sản phẩm đã chọn, mỗi sản phẩm một dòng. Tên file mặc định có dạng `products-<ngày giờ>-<số sản phẩm>.xlsx` và có thể đổi trong trang [cài đặt](/market/items/ecommerce/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-cai-dat). File này tiện để sửa giá trên Excel rồi nhập lại bằng hành động nhập giá ở trên.

## Giảm giá và huỷ giảm giá

**Giảm giá các sản phẩm** hạ giá bán của các sản phẩm đã chọn theo một phần trăm, dùng cho các đợt khuyến mãi áp dụng ngay.

![Hộp thoại giảm giá các sản phẩm](/api/v1/media/7579077f219ee6cca1cabff4bdacb2693732ca0a3b8fb8d1154aac813afc6ec5.png)

1. **Phần trăm chiết khấu**: số từ 0 đến 100, ví dụ `20` là giảm 20%. Nhấn **Enter** cũng gửi đi như bấm nút.
2. **Cập nhật cả giá của màu sắc, kích thước, chất liệu**: tích ô này để giảm cả giá của các biến thể. Không tích thì chỉ giá chung của sản phẩm thay đổi.
3. Bấm **Gửi đi** để áp dụng.

Hệ thống lấy **giá hiện tại** của từng sản phẩm làm giá gốc, tính giá mới bằng giá gốc trừ đi phần trăm chiết khấu và lưu lại số tiền được giảm. Sản phẩm có giá bằng 0 được bỏ qua.

![Giá của Bánh kem và Bánh Nâu sau khi giảm 20%](/api/v1/media/839187845535f99a9a2af51e2d2023f05de029b0a5e9d9be9c8f9bd6bc6c229b.png)

1. Sau khi giảm 20%, Bánh kem và Bánh Nâu có **Giá** 80,000 VND, **Giá gốc** 100,000 VND và **Phần trăm chiết khấu** 20%. Bánh Ngọt không được chọn nên giữ nguyên 100,000 VND.

Mỗi lần giảm giá hàng loạt, hệ thống còn tự tạo một bảng giá "Bulk Discount" ở trạng thái **Đã áp dụng** cho cửa hàng của các sản phẩm, lưu giá trước và sau khi giảm để tra cứu ở trang **Các bảng giá** (xem bài [quản lý các bảng giá](/market/items/ecommerce/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-cac-bang-gia)).

**Huỷ giảm giá các sản phẩm** trả các sản phẩm đã chọn về giá gốc, xoá giá gốc và đưa chiết khấu về 0%, cho cả giá chung và giá biến thể. Hệ thống hỏi xác nhận trước khi thực hiện; sản phẩm không có giá gốc được giữ nguyên giá.

Vì giá gốc là giá ngay trước lần giảm, giảm giá hai lần liên tiếp sẽ cộng dồn: giảm 20% từ 100,000 còn 80,000, giảm tiếp 10% còn 72,000 với giá gốc 80,000, và huỷ giảm giá lúc này chỉ trả về 80,000. Muốn đổi mức giảm, hãy huỷ giảm giá trước rồi mới giảm giá với mức mới.

## Đổi trạng thái sản phẩm

Trạng thái quyết định sản phẩm có hiện trên website hay không. Các hành động dưới đây chuyển tất cả sản phẩm đã chọn sang một trạng thái, sau khi bạn bấm **Xác nhận** trong hộp thoại hỏi lại:

![Hộp thoại xác nhận trước khi đổi trạng thái](/api/v1/media/62d30d19632cb718810d223923a0d975726111698e417ee47a4707679649bb12.png)

| Hành động | Trạng thái mới | Trên website (mặc định) |
|---|---|---|
| **Xuất bản các sản phẩm** | Đã xuất bản | Hiển thị và bán bình thường |
| **Sắp ra mắt các sản phẩm** | Sắp ra mắt | Vẫn hiển thị |
| **Ngừng kinh doanh các sản phẩm** | Ngừng kinh doanh | Vẫn hiển thị |
| **Nháp các sản phẩm** | Nháp | Ẩn |
| **Lưu trữ các sản phẩm** | Đã lưu trữ | Ẩn |
| **Xoá các sản phẩm** | Đã xoá | Ẩn |

Cột cuối là hành vi mặc định. Những trạng thái được hiển thị trên website do mục **Các trạng thái sản phẩm có thể hiển thị** trong trang [cài đặt](/market/items/ecommerce/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-cai-dat) quyết định (mặc định gồm Sắp ra mắt, Đã xuất bản, Nổi bật, Đã hết hàng, Ngừng kinh doanh). Ví dụ bỏ `COMING_SOON` khỏi danh sách này thì các sản phẩm sắp ra mắt sẽ bị ẩn.

**Xoá các sản phẩm** không xoá hẳn dữ liệu mà chuyển sản phẩm sang trạng thái **Đã xoá**: lịch sử giá, đơn hàng cũ vẫn giữ nguyên, và có thể đưa sản phẩm trở lại bằng **Cập nhận trạng thái các sản phẩm** bên dưới.

Với các trạng thái không có hành động riêng (Nổi bật, Đã hết hàng...), dùng **Cập nhận trạng thái các sản phẩm**:

![Hộp thoại cập nhật trạng thái các sản phẩm](/api/v1/media/71aa54c0dc25fb838ec405c64266fdd121159c7f31b7d12fd1d3489eda882f53.png)

1. Chọn trạng thái trong ô **Trạng thái** rồi bấm **Gửi đi**. Danh sách gồm mọi trạng thái sản phẩm hệ thống hỗ trợ, kể cả trạng thái do plugin khác thêm vào.

Kết quả hiện ngay ở cột **Trạng thái** của danh sách:

![Trạng thái các sản phẩm sau khi thực thi](/api/v1/media/aef998a5f828b07bb9cf2b9bc875a5104fc01b72c8f84dd18be37ec32a7eb6d7.png)

1. Bánh kem chuyển sang **Sắp ra mắt**, Bánh Nâu sang **Ngừng kinh doanh** và Bánh Ngọt sang **Đã hết hàng**, mỗi sản phẩm bằng một lần thực thi.

## Cập nhật loại sản phẩm

**Cập nhật loại các sản phẩm** mở hộp thoại có ô **Kiểu** để chọn loại mới cho các sản phẩm đã chọn, ví dụ **Đơn lẻ** hoặc **Kết hợp**, cùng các loại do plugin khác đăng ký. Bấm **Gửi đi** để lưu. Loại sản phẩm quyết định cách sản phẩm được hiển thị và xử lý, nên chỉ đổi khi bạn biết rõ loại mới dùng để làm gì.

# Xoá nhiều thẻ

Trang **E-Commerce > Các thẻ** có một hành động hàng loạt là **Xoá các thẻ**, dùng để dọn các thẻ không còn dùng (xem thêm bài [quản lý các thẻ](/market/items/ecommerce/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-cac-the)).

![Chọn và xoá nhiều thẻ](/api/v1/media/bb8892724f4f5da8b6b02a96b1376224db2404666c85d5150de7a3ac0709ec36.png)

1. Tích chọn các thẻ cần xoá, dòng **Đã chọn N thẻ** hiện phía trên.
2. Chọn **Xoá các thẻ**, bấm **Thực thi** rồi bấm **Xoá** trong hộp thoại xác nhận.

Khác với xoá sản phẩm, xoá thẻ là xoá hẳn: thẻ bị xoá khỏi hệ thống và được gỡ khỏi mọi sản phẩm đang gắn thẻ đó. Các sản phẩm vẫn giữ nguyên.

# Xuất nhiều đơn hàng ra Excel

Trang **E-Commerce > Các đơn hàng** có hành động **Xuất các đơn hàng ra Excel**, dùng để đối soát hoặc gửi cho bộ phận kế toán.

![Xuất các đơn hàng ra Excel](/api/v1/media/722ffb9dd0d409d07c15a59fa4711467b0e8b604c9c5a557522cc21cb107d766.png)

1. Tích chọn các đơn hàng cần xuất, chọn **Xuất các đơn hàng ra Excel** rồi bấm **Thực thi**.

Hệ thống tải dữ liệu theo từng đợt 300 đơn cho tới hết rồi tải về máy file `.xlsx`, mỗi đơn hàng một dòng. Tên file mặc định có dạng `orders-<ngày giờ>-<số đơn>.xlsx` và có thể đổi trong trang [cài đặt](/market/items/ecommerce/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-cai-dat).

# Lưu ý

- Thao tác hàng loạt không có nút hoàn tác. Trước khi bấm **Thực thi**, kiểm tra lại dòng **Đã chọn N sản phẩm** và dùng bộ lọc để chắc chắn chỉ những mục cần thao tác được chọn.
- Trước khi nhập giá hoặc số lượng từ file, nên dùng **Xuất các sản phẩm ra tập tin** để giữ một bản sao dữ liệu hiện tại.
- Mỗi thay đổi giá do giảm giá, huỷ giảm giá hoặc nhập giá đều được hệ thống ghi vào lịch sử giá của sản phẩm.
- Quyền thực hiện từng hành động đi theo quyền của vai trò quản trị viên. Chỉ cấp quyền cập nhật, xoá sản phẩm cho những người cần dùng.
