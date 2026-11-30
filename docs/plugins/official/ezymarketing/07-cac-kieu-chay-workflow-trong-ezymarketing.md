<!--
Mirrored from official marketplace documentation.
Source: https://ezyplatform.com/market/items/ezymarketing/docs/cac-kieu-chay-workflow-trong-ezymarketing
API: https://ezyplatform.com/api/v1/projects/ezymarketing/docs/cac-kieu-chay-workflow-trong-ezymarketing/markdown?lang=vi
Plugin: ezymarketing | Fetched: 2026-11-30 | Lang: vi
Do not edit by hand — rerun target/mirror_official_docs.py to refresh.
-->

# Các kiểu chạy workflow trong EzyMarketing

Khi tạo một **lần chạy luồng công việc** trong EzyMarketing, bạn cần trả lời hai câu hỏi:

1. **Chạy luồng công việc nào, cho nhóm khách hàng nào?** Ví dụ: luồng "Gửi email chào mừng" cho nhóm "Khách hàng mới đăng ký".
2. **Chạy theo cách nào?** Chỉ một lần, lặp lại định kỳ cho cả nhóm, hay định kỳ nhưng chỉ cho những người mới?

Câu hỏi thứ hai chính là ô **Loại chạy luồng công việc**. Có ba lựa chọn:

| Loại chạy | Hiểu đơn giản | Ví dụ phù hợp |
|---|---|---|
| **Một lần** | Chạy đúng một lần rồi dừng | Gửi email thông báo khuyến mãi Black Friday |
| **Lặp** | Định kỳ chạy lại cho **toàn bộ** nhóm | Gửi bản tin hằng tuần cho tất cả khách hàng |
| **Tiếp tục** | Định kỳ chạy, nhưng **chỉ cho người mới** vào nhóm | Gửi email chào mừng cho người vừa đăng ký |

# Hệ thống chạy như thế nào?

Bạn không cần ngồi canh. Sau khi bạn lưu và kích hoạt, hệ thống sẽ tự kiểm tra liên tục, và khi đến giờ hẹn thì:

1. Lấy danh sách khách hàng trong nhóm đối tượng bạn đã chọn.
2. Thực hiện các bước của luồng công việc cho từng người (ví dụ: gửi email).
3. Ghi nhớ đã xử lý tới người nào, để không bị sót hay làm trùng.
4. Tùy loại chạy, hoặc là **dừng hẳn**, hoặc là **hẹn giờ cho lần chạy kế tiếp**.

Với nhóm lớn, hệ thống sẽ chia thành từng đợt nhỏ để xử lý dần, nên có thể mất một khoảng thời gian mới xong cả nhóm.

Bạn có thể theo dõi tiến độ qua các thông tin trên màn hình:

- **Số lần chạy**: đã chạy xong bao nhiêu vòng.
- **Thời gian chạy tiếp**: khi nào hệ thống sẽ chạy lần kế tiếp.
- **Trạng thái**: đang hoạt động hay đã hoàn thành.

# Một lần

Luồng công việc chạy **đúng một lần** vào thời điểm bạn chọn. Khi đã xử lý xong tất cả khách hàng trong nhóm, lần chạy sẽ chuyển sang trạng thái **Hoàn thành** và không chạy lại nữa.

**Khi nào nên dùng:**

- Gửi email thông báo một sự kiện, một đợt khuyến mãi.
- Gửi thư xin lỗi, thư thông báo thay đổi chính sách.
- Bất cứ việc gì chỉ cần làm một lần cho một nhóm khách hàng.

**Cách cài đặt:** chọn ngày và giờ muốn chạy. Ở màn hình tạo chiến dịch từ mẫu thư, nếu bạn để trống thời gian thì hệ thống sẽ chạy ngay.

# Lặp

Luồng công việc chạy **lặp lại theo lịch** bạn đặt (mỗi ngày, mỗi tuần, mỗi tháng...). Mỗi lần đến lịch, hệ thống sẽ xử lý lại **toàn bộ** nhóm khách hàng từ đầu đến cuối.

**Ví dụ:** Nhóm "Khách hàng thân thiết" có 1.000 người, bạn đặt lịch mỗi thứ Hai.

- Thứ Hai tuần 1: gửi cho cả 1.000 người.
- Thứ Hai tuần 2: lại gửi cho cả 1.000 người (cộng thêm người mới vào nhóm, nếu có).
- Cứ thế tiếp tục cho đến khi chiến dịch kết thúc.

**Khi nào nên dùng:**

- Gửi bản tin định kỳ cho tất cả khách hàng.
- Nhắc nhở định kỳ, ví dụ nhắc gia hạn mỗi tháng.

**Lưu ý:** cùng một người sẽ nhận nội dung **nhiều lần**, mỗi vòng một lần. Nếu bạn chỉ muốn mỗi người nhận một lần duy nhất, hãy dùng **Tiếp tục**.

# Tiếp tục

Luồng công việc cũng chạy **lặp lại theo lịch**, nhưng hệ thống **nhớ đã xử lý tới đâu** và mỗi lần chỉ xử lý **những người mới** được thêm vào nhóm kể từ lần trước. Ai đã được xử lý rồi sẽ không bị xử lý lại.

**Ví dụ:** Nhóm "Người mới đăng ký", bạn đặt lịch mỗi giờ.

- 9 giờ: nhóm có 50 người, gửi email chào mừng cho cả 50 người.
- 10 giờ: có thêm 8 người đăng ký, chỉ gửi cho 8 người này.
- 11 giờ: không có ai mới, hệ thống không gửi gì và chờ lần sau.

**Khi nào nên dùng:**

- Gửi email chào mừng cho khách hàng mới.
- Gửi quà tặng, mã giảm giá cho người vừa tham gia chương trình.
- Bất cứ việc gì cần làm **một lần cho mỗi người**, nhưng người mới thì cứ liên tục xuất hiện.

# Cài đặt lịch chạy

Trên màn hình cài đặt, hệ thống có sẵn công cụ giúp bạn chọn lịch, không cần biết viết "biểu thức cron":

- Với **Một lần**: chọn ngày và giờ cụ thể.
- Với **Lặp** và **Tiếp tục**: chọn chu kỳ lặp, ví dụ mỗi phút, mỗi giờ, mỗi ngày, mỗi tuần, mỗi tháng hoặc mỗi năm, kèm giờ chạy.

Sau khi chọn, ô **Biểu thức cron** sẽ được tự động điền. Bạn không cần sửa ô này, trừ khi muốn một lịch đặc biệt mà công cụ chưa hỗ trợ.

**Khi nào lần chạy tự dừng?** Với **Lặp** và **Tiếp tục**, hệ thống sẽ tự dừng khi lần chạy tiếp theo rơi vào sau thời gian kết thúc của chiến dịch. Vì vậy, hãy nhớ đặt thời gian kết thúc cho chiến dịch nếu bạn không muốn nó chạy mãi.

# Chọn loại nào?

Bạn có thể tự hỏi theo thứ tự sau:

1. **Việc này chỉ cần làm một lần?** Chọn **Một lần**.
2. **Mỗi lần chạy, có muốn tất cả mọi người trong nhóm đều nhận lại không?**
   - Có: chọn **Lặp**.
   - Không, chỉ người mới thôi: chọn **Tiếp tục**.

# Câu hỏi thường gặp

**Tôi chọn "Lặp" nhưng chỉ muốn gửi cho người mới, có sao không?**
Có. Người cũ sẽ nhận lại nội dung ở mỗi vòng, dễ gây phiền và có thể khiến họ hủy đăng ký. Hãy đổi sang **Tiếp tục**.

**Tôi chọn "Tiếp tục" nhưng nhóm chưa có ai mới, hệ thống có báo lỗi không?**
Không. Hệ thống chỉ đơn giản là không làm gì và chờ đến lần chạy kế tiếp.

**Tôi thấy trong danh sách có loại chạy khác ngoài ba loại trên?**
Đó có thể là loại do đội kỹ thuật bổ sung riêng cho hệ thống của bạn. Hãy hỏi đội kỹ thuật trước khi sử dụng để biết chính xác nó hoạt động thế nào.