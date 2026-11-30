<!--
Mirrored from official marketplace documentation.
Source: https://ezyplatform.com/market/items/ezyarticle/docs/khac-phuc-loi-khong-the-xem-truoc-preview-duoc-bai-viet-hoac-trang
API: https://ezyplatform.com/api/v1/projects/ezyarticle/docs/khac-phuc-loi-khong-the-xem-truoc-preview-duoc-bai-viet-hoac-trang/markdown?lang=vi
Plugin: ezyarticle | Fetched: 2026-11-30 | Lang: vi
Do not edit by hand — rerun target/mirror_official_docs.py to refresh.
-->

# Khắc phục lỗi không thể xem trước (preview) được bài viết hoặc trang

Khi xem trước một trang hay một bài viết, bạn có thể gặp lỗi sau:

![z8065648226258_b5110ee495fdcdcd5359dfdc82edd7bc.jpg](/api/v1/media/ded3cea13185ab1e6d0f7ebb4d23fae39f765bb1e328dcc41bbd64df4b6fbb9a.jpg)

Nguyên nhân là do bạn chưa cấu hình cấu hình các tên miền được phép chia sẻ access token.

# Giải thích

Vì lý do bảo mật, EzyPlatform không chia sẻ bừa bãi `Access token` giữa các tên miền. Điều này đôi khi gây ra vấn đề trên các tên miền có nhiều thành phần — ví dụ tên miền `ezyplatform.com` thì không sao, nhưng `ezyplatform.io.vn` lại bị lỗi khi xem trước (preview) bài viết hoặc trang. 

# Cách khắc phục:

Để khắc phục, hãy nhấn vào menu `Cài đặt → Thông thường` hoặc truy cập trực tiếp đường dẫn `{đường-dẫn-admin-của-bạn}/settings/regular`, sau đó khai báo các tên miền được phép chia sẻ access token theo cú pháp tên-miền:tên-miền-được-chia-sẻ, mỗi cặp một dòng:

```
localhost:localhost
my.domain.name:.domain.name
my-admin.domain.name:.domain.name
```

Ví dụ:

```
localhost:localhost
1576647199.interdata.io.vn:.interdata.io.vn
1576647199-admin.interdata.io.vn:.interdata.io.vn
```

![cai-dat-cac-ten-mien-duoc-chia-se-access-token.png](/api/v1/media/73ad206254c7ada433f3cea7f6277f2e2b02d5d64fb971bc25ad671f052652b2.png)