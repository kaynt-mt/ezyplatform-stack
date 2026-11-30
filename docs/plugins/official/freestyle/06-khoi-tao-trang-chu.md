<!--
Mirrored from official marketplace documentation.
Source: https://ezyplatform.com/market/items/freestyle/docs/khoi-tao-trang-chu
API: https://ezyplatform.com/api/v1/projects/freestyle/docs/khoi-tao-trang-chu/markdown?lang=vi
Plugin: freestyle | Fetched: 2026-11-30 | Lang: vi
Do not edit by hand — rerun target/mirror_official_docs.py to refresh.
-->

# Khởi tạo trang chủ

Mặc định khi bạn mới cài theme freestyle thì nó chưa có gì cả. Để có được giao diện trang chủ, giờ đây bạn không cần dùng đến trình kéo thả GrapeJS nữa mà chỉ cần tạo trang và đưa thẳng mã nguồn vào là đã có ngay một trang chủ hoàn chỉnh.

# Tạo trang chủ bằng mã nguồn

Vào mục `Các trang > Tạo`, đặt tiêu đề là `Home` hoặc `Trang chủ` nếu bạn muốn tiếng Việt, tuy nhiên hãy đảm bảo `Cuối đường dẫn` phải là `home`.

![Screenshot 2026-07-24 123021.png](/api/v1/media/ddbe689482adccbb28c2853ddd0668e34b53c84aaf1110e7c85fdfc6d59b7334.png)

Ở khung nội dung, bạn dán toàn bộ mã nguồn (bao gồm cả phần `<style>` và phần HTML) mà bạn đã chuẩn bị sẵn vào, sau đó nhấn `Publish` để xuất bản. Bạn có thể xem trước qua `Web Link` hoặc `Admin Link` được hiển thị ngay phía trên khung soạn thảo trước khi xuất bản chính thức.

![Screenshot 2026-07-24 123224.png](/api/v1/media/e3e6acbba917ea03abe997f77174a0f6df451a3f1455d5860c7c3804a8ed33fc.png)

Chỉ với bước này, trang chủ của bạn đã lên hình đầy đủ, đúng như thiết kế trong mã nguồn: banner, các section, nút bấm... mà không cần phải kéo thả từng khối như trước.

![Screenshot 2026-07-24 123244.png](/api/v1/media/d37436c928a3cae357ec1f60795f9f7c8542c97d5c73010002190229e571aeb4.png)

# Thêm trang chủ vào menu

Mặc định thì trang chủ sẽ chưa hiển thị ngay, bạn sẽ cần vào menu `main`, lựa chọn từ các trang, tích vào `Home` và sau đó nhấn `Thêm vào menu`.

Sau đó bạn có thể trở lại giao diện web và sẽ thấy có sự thay đổi, trang chủ đã được hiển thị lên.

# Chỉnh sửa lại trang chủ khi cần

Nếu sau này muốn thay đổi nội dung hay giao diện, bạn chỉ cần vào lại trang `Home` trong mục `Các trang`, sửa trực tiếp trên phần mã nguồn đó và nhấn `Update` để lưu lại thay đổi.