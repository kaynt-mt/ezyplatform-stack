# Plan: <tính năng>

Trạng thái: <đã chốt gì, bước nào xong, giai đoạn test nào đạt, còn gì>. SQL mới: <file CREATE riêng cho bảng mới / file ALTER cho bảng đã release>.

## 1. Bối cảnh

<code hiện tại chạy thế nào (bảng, lớp, ai cập nhật), lỗi / thiếu sót đánh số>

## 2. Quyết định đã chốt

1. <quyết định người dùng đã xác nhận>

## 3. Mô hình nghiệp vụ

<nguyên tắc, chứng từ / hành động và tác động, enum + giá trị>

## 4. Settings

| Key | Kiểu | Mặc định | Ý nghĩa |
|---|---|---|---|

## 5. Dữ liệu

<bảng theo nhóm, cột quan trọng, unique key, index khớp truy vấn>

## 6. Engine, điểm mở rộng, tích hợp

## 7. Màn hình

<menu, danh sách màn, filter, hành động; là input cho spec generator>

## 8. Các bước thực hiện

### 8.1 Dựng khung (làm một lần cho mọi bảng / màn, sinh bằng script, chưa test)

| Bước | Việc | Cách làm |
|---|---|---|
| 1 | <tạo bảng> | <skill / generator> |

### 8.2 Nghiệp vụ

| Bước | Nội dung |
|---|---|

## 9. Kiểm thử

<quy ước: thư mục e2e, tiền tố dữ liệu test, unit test ở đâu, kiểm DB / giao diện, chỉ chạy lại case liên quan khi sửa>

| Giai đoạn | Phạm vi (bước) | Nội dung kiểm | Đạt khi |
|---|---|---|---|

### T0. Build và môi trường

- T0.1 <case>: <thao tác> -> <kết quả mong đợi>

## 10. Hàng đợi việc

<!-- runner: - [ ] todo, [~] đang chạy, [x] xong, [!] bị chặn. Định dạng: - [ ] <ID> | scaffold|code|test|fix | <mô tả, ref: mục ...> -->

- [ ] B1 | scaffold | Tạo toàn bộ bảng, ref: mục 5, 8.1
- [ ] B2 | scaffold | Sinh entity/model/repo/service bằng generator, ref: 8.1
- [ ] B6.1 | code | <phần 1 của bước 6>, ref: mục 3, 4
- [ ] T0 | test | Build, chạy SQL, khởi động, ref: 9 T0
- [ ] T1 | test | <giai đoạn 1>, ref: 9 T1

## 11. Quyết định thêm

## 12. Ghi chú khi làm
