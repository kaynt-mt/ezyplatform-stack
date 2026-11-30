<!--
Mirrored from official marketplace documentation.
Source: https://ezyplatform.com/market/items/ezyocr/docs/huong-dan-cau-hinh-lat-anh-trong-ung-dung-ezyocr
API: https://ezyplatform.com/api/v1/projects/ezyocr/docs/huong-dan-cau-hinh-lat-anh-trong-ung-dung-ezyocr/markdown?lang=vi
Plugin: ezyocr | Fetched: 2026-11-30 | Lang: vi
Do not edit by hand — rerun target/mirror_official_docs.py to refresh.
-->

# Hướng dẫn cấu hình lật ảnh trong ứng dụng EzyOCR

Ứng dụng EzyOCR đọc barcode và chữ trên nhãn hàng từ camera của trạm. Để đọc được chữ, ảnh camera gửi vào phải có chữ đúng chiều như khi người nhìn thẳng vào nhãn. Tuỳ loại camera và cách lắp, ảnh có thể bị ngược gương hoặc lộn ngược. Mục **Lật ảnh** trong cài đặt trạm giúp bạn đưa ảnh về đúng chiều mà không phải tháo lắp lại camera.

Tài liệu này giải thích vì sao ảnh camera bị ngược, cách nhận biết ảnh đang bị ngược kiểu nào và cách chọn giá trị **Lật ảnh** phù hợp.

# Vì sao cần lật ảnh

Ảnh camera thường bị ngược vì một trong các lý do sau:

- **Camera bị lắp xoay ngược**: camera treo trên giá phía trên bàn đóng gói và chĩa xuống, nhưng thân camera bị xoay nửa vòng so với hướng nhân viên đứng. Khi đó cả nhãn hiện ngược đầu.
- **Camera hoặc phần mềm điều khiển camera lật ảnh như gương**: nhiều webcam được thiết kế cho gọi video nên trả về ảnh ngược gương giống khi soi gương.
- **Camera nhìn nhãn qua gương hoặc từ phía dưới mặt kính**: ví dụ trạm đặt camera dưới mặt bàn kính để đọc nhãn dán ở đáy kiện hàng. Ảnh thu được là mặt sau của chữ nên bị ngược.

Barcode thẳng đôi khi vẫn đọc được khi ảnh bị ngược, nhưng chữ thì không. Kết quả là trạm đọc được mã vận đơn mà thiếu mã khách, hoặc không đọc được gì khi nhãn không có barcode. Lật ảnh về đúng chiều giúp nhận diện chữ chính xác trở lại.

# Nhận biết ảnh đang bị ngược kiểu nào

Để biết camera đang trả về ảnh thế nào, chọn **Trạm → Xem camera nhận diện** để mở cửa sổ camera, rồi đặt một nhãn có chữ dưới camera theo đúng cách nhân viên vẫn đặt hàng khi làm việc. So sánh chữ trên màn hình với bốn trường hợp dưới đây:

![Bốn trường hợp ảnh camera và lựa chọn tương ứng](/api/v1/media/1a82fdfcb298be12069b8c1a5365b59c68c015c8e32670e9919dca7cd489c0fc.png)

| Chữ trên màn hình | Giá trị Lật ảnh cần chọn |
|---|---|
| Đọc bình thường, từ trái sang phải, đúng chiều | **Không lật** |
| Đúng chiều trên dưới nhưng ngược như soi gương (chữ chạy từ phải sang trái) | **Lật trái-phải (ngược gương)** |
| Lộn ngược đầu và ngược gương (dòng đầu tiên của nhãn nằm dưới cùng, chữ chạy từ trái sang phải nhưng các ký tự bị lộn) | **Lật trên-dưới** |
| Cả nhãn bị xoay ngược đầu (dòng đầu tiên nằm dưới cùng, chữ chạy từ phải sang trái) | **Xoay 180°** |

Mẹo: nếu khó phân biệt, hãy viết tay chữ **ABC** lên một tờ giấy và đặt dưới camera. Chữ **B** và **C** là ngược gương khi phần cong của chúng quay sang trái.

# Cấu hình lật ảnh

Sau khi biết ảnh bị ngược kiểu nào, bạn đổi cài đặt **Lật ảnh** của trạm. Mỗi máy trạm có cài đặt riêng, nên cần làm trên từng máy có camera bị ngược.

1. Trên thanh menu của ứng dụng, chọn **Trạm → Cài đặt trạm…**.
2. Trong phần **Trạm**, chọn giá trị phù hợp ở mục **Lật ảnh** (số 1 trong hình):

   ![Mục Lật ảnh trong Cài đặt trạm](/api/v1/media/67189db9c57daf22731bdae1ad24c8e1999fab54495664e15a9d57d35eac8481.png)

3. Bấm **Lưu và mở trang làm việc** ở cuối trang.

Cài đặt có hiệu lực ngay sau khi lưu: camera tự khởi động lại với chiều ảnh mới mà không cần mở lại ứng dụng. Cài đặt được áp dụng cho mọi khung hình của camera, gồm hình trong cửa sổ camera, ảnh dùng để nhận diện và ảnh chụp lưu trên máy hoặc gửi lên máy chủ.

# Kiểm tra lại sau khi cấu hình

Mở lại **Trạm → Xem camera nhận diện** và đặt nhãn dưới camera. Chữ trên màn hình phải đọc được bình thường. Khi nhãn đứng yên, ứng dụng tự nhận diện và hiện mã vận đơn, mã khách trong phần kết quả.

Nếu chữ vẫn chưa đúng chiều, đừng đối chiếu bảng với hình đang lật, vì bảng mô tả ảnh gốc của camera. Hãy chọn lại **Không lật** và lưu, xem ảnh gốc trong cửa sổ camera, đối chiếu với bảng ở trên rồi chọn lại giá trị phù hợp.

**Lật ảnh** sửa chiều ảnh do camera gây ra và áp dụng giống nhau cho mọi kiện hàng. Nó không xoay theo từng kiện, nên nhân viên vẫn cần đặt nhãn theo một chiều thống nhất dưới camera. Nếu sau này bạn xoay hoặc lắp lại camera, hãy kiểm tra lại mục này.
