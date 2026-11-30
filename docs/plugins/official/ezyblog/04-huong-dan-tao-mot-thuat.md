<!--
Mirrored from official marketplace documentation.
Source: https://ezyplatform.com/market/items/ezyblog/docs/huong-dan-tao-mot-thuat-ngu
API: https://ezyplatform.com/api/v1/projects/ezyblog/docs/huong-dan-tao-mot-thuat-ngu/markdown?lang=vi
Plugin: ezyblog | Fetched: 2026-11-30 | Lang: vi
Do not edit by hand — rerun target/mirror_official_docs.py to refresh.
-->

# Hướng dẫn tạo một thuật ngữ

Một "Thuật ngữ" (Term) là một phương tiện để nhóm các bài viết lại với nhau, thường được sử dụng như danh mục (category) hoặc thẻ (tag), tùy thuộc vào giao diện bạn đang sử dụng. Hãy truy cập vào bảng điều khiển quản trị và đi đến Bài viết > Thuật ngữ (Posts > Terms). Bạn sẽ thấy giao diện như sau:
![Screenshot 2025-04-10 144209.png](/api/v1/media/6c9d007a449682a0060a298512bb2fb94990a17e75469f9a355e0ebe787c4dbf.png)
#Bước 1: Tạo loại thuật ngữ mới 
Hiện tại, chưa có thuật ngữ nào và mặc định có một loại thuật ngữ gọi là "Danh mục" (Category).
Bạn có thể nhập thông tin để tạo danh mục `Bài viết liên quan` như sau:

- Tại giao diện "Các thuật ngữ", nhấp vào nút "Thêm mới".​
- Nhập thông tin cho loại thuật ngữ mới: Thuật ngữ, Cuối đường dẫn, Mô tả,...
- Lưu loại thuật ngữ mới: Nhấp vào nút "Lưu" (Save) để tạo loại thuật ngữ mới.​

#Bước 2: Tạo thuật ngữ mới

Chọn loại thuật ngữ: Trong giao diện "Thuật ngữ", chọn loại thuật ngữ mà bạn muốn thêm thuật ngữ mới, ví dụ: "Danh mục" (Category) hoặc "Thẻ" (Tag).​
Nhập thông tin cho thuật ngữ mới:
- Tên thuật ngữ: Nhập tên cho thuật ngữ, ví dụ: "Bài viết liên quan".​
- Đường dẫn tĩnh (Slug): Nhập đường dẫn tĩnh cho thuật ngữ, thường là phiên bản viết thường và không dấu của tên, ví dụ: "bai-viet-lien-quan".​
Thêm thuật ngữ mới: Nhấp vào nút "Thêm thuật ngữ" (Add Term) để lưu thuật ngữ mới.​
![Screenshot 2025-04-10 145341.png](/api/v1/media/ee9259455e47301f94c9c69a36d844249f6a56fcf5fe12d29aaf5f61123c7e34.png)

Sau đó, quay lại trang web của bạn, ở cuối trang, phần "Danh mục" (Categories) sẽ hiển thị hai mục: Bài viết nổi bật và Bài viết liên quan.
![Screenshot 2025-04-10 150004.png](/api/v1/media/bddf7606859726ad70336e6d32297d4f4e4cf7c5f99f995ba9ae678ff9a81ea0.png)
#Bước 3: Gán bài viết vào thuật ngữ
Sau khi tạo thuật ngữ, bạn cần gán các bài viết vào thuật ngữ đó để chúng hiển thị đúng cách:​

- Truy cập vào danh sách bài viết: Từ menu bên trái, chọn "Bài viết" (Posts), sau đó chọn "Danh sách" (All Posts).​
- Chọn bài viết cần gán thuật ngữ: Nhấp vào tiêu đề của bài viết mà bạn muốn gán thuật ngữ.​
- Gán thuật ngữ: Trong phần "Thuật ngữ" (Terms) ở bên phải, chọn thuật ngữ mà bạn muốn gán cho bài viết này.​
- Lưu bài viết: Nhấp vào nút "Cập nhật" (Update) để lưu thay đổi.​
![Screenshot 2025-04-10 150640.png](/api/v1/media/810db708e5170e9e4b57d014977edafbf39702e60ce6c602f873071eb2169864.png)
#Bước 4: Kiểm tra hiển thị trên trang web
Sau khi gán bài viết vào thuật ngữ, bạn có thể kiểm tra xem chúng hiển thị như mong đợi trên trang web:​

- Truy cập trang chủ: Đi đến trang chủ của trang web.​
- Kiểm tra phần "Danh mục" hoặc "Thẻ": Ở phần danh mục hoặc thẻ, bạn sẽ thấy các thuật ngữ mới được tạo.​
- Nhấp vào thuật ngữ: Nhấp vào một thuật ngữ để xem các bài viết được gán vào đó.
![Screenshot 2025-04-10 150858.png](/api/v1/media/68a21aadeddf34d7b800caecc413dad0b910834fcb48c4175b469315a843c7a1.png)