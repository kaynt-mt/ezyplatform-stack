<!--
Mirrored from official marketplace documentation.
Source: https://ezyplatform.com/market/items/markdown/docs/syntax
API: https://ezyplatform.com/api/v1/projects/markdown/docs/syntax/markdown?lang=vi
Plugin: markdown | Fetched: 2026-11-30 | Lang: vi
Do not edit by hand — rerun target/mirror_official_docs.py to refresh.
-->

# Syntax

Markdown là một ngôn ngữ đánh dấu (markup language) đơn giản giúp bạn định dạng văn bản nhanh chóng mà không cần dùng HTML phức tạp. Markdown thường được sử dụng trong:

* GitHub
* Blog
* Documentation
* CMS
* README files
* Static site generators

Bài viết này tổng hợp **toàn bộ cú pháp Markdown phổ biến nhất**.

---

# Heading (Tiêu đề)

Markdown hỗ trợ 6 cấp tiêu đề.

```markdown
# Heading 1
## Heading 2
### Heading 3
#### Heading 4
##### Heading 5
###### Heading 6
```

Hiển thị:

# Heading 1

## Heading 2

### Heading 3

#### Heading 4

##### Heading 5

###### Heading 6

---

# Paragraph (Đoạn văn)

Chỉ cần viết văn bản bình thường.

```markdown
Đây là một đoạn văn bản.

Đây là đoạn văn khác.
```

---

# Line Break (Xuống dòng)

Xuống dòng bằng cách thêm **2 dấu cách** cuối dòng.

```markdown
Dòng 1  
Dòng 2
```

---

# Bold (In đậm)

```markdown
**Chữ in đậm**

__Chữ in đậm__
```

Hiển thị:

**Chữ in đậm**

---

# Italic (In nghiêng)

```markdown
*Chữ in nghiêng*

_Chữ in nghiêng_
```

Hiển thị:

*Chữ in nghiêng*

---

# Bold + Italic

```markdown
***Đậm và nghiêng***
```

Hiển thị:

***Đậm và nghiêng***

---

# Strikethrough (Gạch ngang)

```markdown
~~Văn bản bị gạch ngang~~
```

Hiển thị:

~~Văn bản bị gạch ngang~~

---

# Blockquote (Trích dẫn)

```markdown
> Đây là blockquote
```

Hiển thị:

> Đây là blockquote

Blockquote nhiều cấp:

```markdown
> Level 1
>> Level 2
>>> Level 3
```

---

# Unordered List (Danh sách không thứ tự)

```markdown
- Item 1
- Item 2
- Item 3
```

Hoặc:

```markdown
* Item 1
* Item 2
* Item 3
```

Hiển thị:

* Item 1
* Item 2
* Item 3

---

# Ordered List (Danh sách có thứ tự)

```markdown
1. Item 1
2. Item 2
3. Item 3
```

Hiển thị:

1. Item 1
2. Item 2
3. Item 3

---

# Nested List (Danh sách lồng nhau)

```markdown
1. Item 1
   - Sub item
   - Sub item
2. Item 2
```

Hiển thị:

1. Item 1

   * Sub item
   * Sub item
2. Item 2

---

# Code Inline

```markdown
Sử dụng `code inline`
```

Hiển thị:

Sử dụng `code inline`

---

# Code Block

````markdown
```
console.log("Hello Markdown")
```
````

Hiển thị:

```
console.log("Hello Markdown")
```

---

# Code Block với Syntax Highlight

````markdown
```javascript
function hello() {
  console.log("Hello world");
}
```
````

```javascript
function hello() {
  console.log("Hello world");
}
```

---

# Link

```markdown
[Google](https://google.com)
```

Hiển thị:

[Google](https://google.com)

---

# Link Reference

```markdown
[Google][1]

[1]: https://google.com
```

---

# Image

```markdown
![Alt text](image-url.jpg)
```

Ví dụ:

```markdown
![Logo](https://example.com/logo.png)
```

---

# Image có Link

```markdown
[![Alt](image.jpg)](https://example.com)
```

---

# Horizontal Line

```markdown
---
```

Hoặc

```markdown
***
```

Hiển thị:

---

---

# Table (Bảng)

```markdown
| Name | Age | Job |
|------|-----|-----|
| John | 25  | Dev |
| Anna | 22  | Design |
```

Hiển thị:

| Name | Age | Job    |
| ---- | --- | ------ |
| John | 25  | Dev    |
| Anna | 22  | Design |

---

# Table Alignment

```markdown
| Name | Age | Job |
|:-----|:---:|----:|
| John | 25  | Dev |
```

Giải thích:

| Syntax | Meaning |
| ------ | ------- |
| :---   | left    |
| :---:  | center  |
| ---:   | right   |

---

# Ký tự | trong ô của bảng

Ký tự `|` dùng để ngăn cách các ô. Muốn hiển thị dấu `|` bên trong một ô, hãy viết `\|`.

```markdown
| Nền tảng | Graphics API |
|----------|--------------|
| Xbox Series X\\|S | Direct3D 12 |
| Windows | Direct3D 12, Vulkan |
```

Hiển thị:

| Nền tảng | Graphics API |
| -------- | ------------ |
| Xbox Series X\|S | Direct3D 12 |
| Windows | Direct3D 12, Vulkan |

---

# Dòng thiếu hoặc thừa ô

Số cột của bảng do dòng tiêu đề quyết định. Dòng có ít ô hơn sẽ được bù thêm ô trống, dòng có nhiều ô hơn sẽ bị bỏ các ô thừa, nhờ vậy phần còn lại của bảng vẫn hiển thị bình thường.

```markdown
| Name | Age | Job |
|------|-----|-----|
| John | 25 |
| Anna | 22 | Design | Extra |
```

Hiển thị:

| Name | Age | Job |
| ---- | --- | --- |
| John | 25 |
| Anna | 22 | Design | Extra |

---

# Task List (Checklist)

Bắt đầu một mục danh sách bằng `[ ]` cho việc chưa làm, hoặc `[x]` (hay `[X]`) cho việc đã xong. Mỗi mục được hiển thị thành một ô checkbox chỉ để xem, được đánh dấu khi là `[x]`. Cần có dấu cách sau `]`.

```markdown
- [x] Done
- [ ] Not done
```

Hiển thị:

- [x] Done
- [ ] Not done

---

# Escape Characters

```markdown
\\*Không in nghiêng\\*
```

Hiển thị:

\*Không in nghiêng\*

---

# HTML trong Markdown

Markdown hỗ trợ HTML trực tiếp.

```markdown
<b>Bold bằng HTML</b>
```

<b>Bold bằng HTML</b>

---

# Footnotes

```markdown
Đây là footnote[^1]

[^1]: Nội dung chú thích
```

---

# Definition List

```markdown
Markdown
: Ngôn ngữ markup đơn giản
```

---

# Emoji

```markdown
:smile:
:rocket:
:fire:
```

Hiển thị:

😄 🚀 🔥

---

# Automatic URL

```markdown
<https://google.com>
```

Hiển thị:

[https://google.com](https://google.com)

---

# Highlight

Một số Markdown hỗ trợ:

```markdown
==highlight==
```

---

# Subscript / Superscript

```markdown
H~2~O

X^2^
```

---

# Mathematical Formula (MathJax)

```markdown
$$
E = mc^2
$$
```

---

# Diagram (Mermaid)

GitHub hỗ trợ Mermaid.

````markdown
```mermaid
graph TD
A[Start] --> B[Process]
B --> C[End]
```
````