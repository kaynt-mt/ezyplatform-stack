<!--
Mirrored from official marketplace documentation.
Source: https://ezyplatform.com/market/items/ezysupport/docs/mo-ta-chi-tiet-tinh-nang-cai-dat-dau-trang-va-cuoi-trang-bo-sung-cho-admin
API: https://ezyplatform.com/api/v1/projects/ezysupport/docs/mo-ta-chi-tiet-tinh-nang-cai-dat-dau-trang-va-cuoi-trang-bo-sung-cho-admin/markdown?lang=vi
Plugin: ezysupport | Fetched: 2026-11-30 | Lang: vi
Do not edit by hand — rerun target/mirror_official_docs.py to refresh.
-->

# Mô tả chi tiết tính năng cài đặt đầu trang và cuối trang bổ sung cho admin

Tính năng **Bổ sung đầu trang cho admin** và **Bổ sung cuối trang cho admin** của EzySupport cho phép bạn chèn thêm mã HTML, CSS hoặc JavaScript vào mọi trang của khu vực quản trị mà không cần sửa giao diện hay cài lại plugin. Tính năng này hữu ích khi bạn muốn tinh chỉnh nhanh giao diện admin, thêm một đoạn script hỗ trợ nội bộ hoặc gắn mã của một dịch vụ bên thứ ba chỉ dùng cho người quản trị.

Hai mục này chỉ áp dụng cho trang quản trị, không ảnh hưởng tới website của khách truy cập. Để chèn mã cho website, hãy dùng phần **Mã nguồn** trong [Các cài đặt web](/market/items/ezysupport/docs/mo-ta-chi-tiet-tinh-nang-quan-ly-cac-cai-dat-web).

#Mở phần mã nguồn cho admin

Trong trang quản trị, chọn **EzySupport → Cài đặt**, rồi kéo xuống phần **Mã nguồn**.

![Menu Cài đặt trong EzySupport](/api/v1/media/80308afffdb4efd9af335a9c05be16b6f47482b5fdcda8b88af66a5d491e08c9.png)

#Chèn mã vào trang quản trị

Phần **Mã nguồn** có hai ô nhập và một nút **Lưu** riêng.

![Phần mã nguồn cho admin](/api/v1/media/77919bf107234cc98e4ca3b25715524fb3609a1a058d6e514a7a3b7b9f9f7b79.png)

1. **Bổ sung đầu trang cho admin**: mã được thêm vào phần đầu (thẻ `head`) của mọi trang admin. Phù hợp với thẻ `<style>`, `<link>` tới tệp CSS, thẻ `<meta>` hoặc script cần tải sớm.
2. **Bổ sung cuối trang cho admin**: mã được thêm vào cuối phần thân (thẻ `body`) của mọi trang admin. Phù hợp với thẻ `<script>` cần chạy sau khi trang đã hiển thị xong.
3. **Lưu**: lưu cả hai ô. Sau khi thấy thông báo lưu thành công, hãy tải lại trang hoặc mở một trang admin khác để thấy thay đổi.

Ví dụ, để đổi màu nền thanh menu bên trái, bạn nhập vào ô **Bổ sung đầu trang cho admin**:

```html
<style>
    .main-sidebar { background: #1e293b; }
</style>
```

Để gỡ bỏ mã đã chèn, bạn chỉ cần xoá trắng ô tương ứng rồi nhấn **Lưu**.

#Lưu ý khi sử dụng

- EzySupport không kiểm tra cú pháp của mã bạn nhập. Mã sai hoặc CSS áp dụng quá rộng có thể làm giao diện admin hiển thị sai hoặc gây lỗi JavaScript. Nếu gặp sự cố, hãy xoá mã vừa thêm và lưu lại.
- Chỉ chèn mã từ nguồn bạn tin tưởng: mã này chạy trên mọi trang admin, nơi hiển thị và thao tác với dữ liệu quan trọng của website.
- Với những thay đổi lớn, hãy thử trước trên một trang thử nghiệm trước khi áp dụng cho website thật.
