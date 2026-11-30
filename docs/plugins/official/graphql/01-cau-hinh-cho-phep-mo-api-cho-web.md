<!--
Mirrored from official marketplace documentation.
Source: https://ezyplatform.com/market/items/graphql/docs/cau-hinh-cho-phep-mo-api-cho-web
API: https://ezyplatform.com/api/v1/projects/graphql/docs/cau-hinh-cho-phep-mo-api-cho-web/markdown?lang=vi
Plugin: graphql | Fetched: 2026-11-30 | Lang: vi
Do not edit by hand — rerun target/mirror_official_docs.py to refresh.
-->

# Cấu hình cho phép mở API cho web

Mặc định thì GraphQL sẽ không mở các API cho web để tránh ghi đè các API có sẵn, để mở được API bạn sẽ cần làm theo các bước sau.

# Cấu hình các gói được scan

Bạn có thể truy cập vào trang admin `/graphql/settings`. Mặc định thì GraphQL sẽ để ở dạng comment:

```properties
#graphql.packages_to_scan=org.youngmonkeys.ezyarticle.web.controller.api, \
org.youngmonkeys.ecommerce.web.controller.view, \
org.youngmonkeys.ecommerce.web.controller.api
```

Bạn có thể bỏ comment bẳng cách bỏ dấu `#` đi, ngoài ra bạn cũng có thể bổ sung thêm các gói bạn muốn scan để mởi API, ví dụ:

```properties
graphql.packages_to_scan=org.youngmonkeys.ezyarticle.web.controller.api, \
org.youngmonkeys.ecommerce.web.controller.view, \
org.youngmonkeys.ecommerce.web.controller.api, \
com.your_company.your_plugin
```

# Khởi động lại máy chủ

Sau khi cấu hình xong bạn có thể truy cập vào trang admin `/dashboard/web` sau đó nhấn nút khởi động lại web.

# Cho phép truy cập vào file swagger từ web

Mặc định GraphQL sẽ không cho truy cập file swagger từ web, nếu bạn muốn bạn và người dùng đều truy cập được file swagger bạn có thể tích vào ô `Enable Rest API Docs` sau đó lưu lại cài đặt mà không cần khởi động lại EzyPlatform.

![Screenshot 2026-03-23 at 07.54.23.png](/api/v1/media/06e1a36f6b90444aecd8a291da308559b1ba56c091f5122a4901f2037bddbb75.png)