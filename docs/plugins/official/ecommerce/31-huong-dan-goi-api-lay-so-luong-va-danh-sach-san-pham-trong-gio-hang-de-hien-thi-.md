<!--
Mirrored from official marketplace documentation.
Source: https://ezyplatform.com/market/items/ecommerce/docs/huong-dan-goi-api-lay-so-luong-va-danh-sach-san-pham-trong-gio-hang-de-hien-thi-len-giao-dien
API: https://ezyplatform.com/api/v1/projects/ecommerce/docs/huong-dan-goi-api-lay-so-luong-va-danh-sach-san-pham-trong-gio-hang-de-hien-thi-len-giao-dien/markdown?lang=vi
Plugin: ecommerce | Fetched: 2026-11-30 | Lang: vi
Do not edit by hand — rerun target/mirror_official_docs.py to refresh.
-->

# Hướng dẫn gọi API lấy số lượng và danh sách sản phẩm trong giỏ hàng để hiển thị lên giao diện

Giỏ hàng của người dùng được truy xuất qua nhóm API `/api/v1/shopping-cart`. Các API này yêu cầu người dùng đã đăng nhập, vì hệ thống lấy giỏ hàng theo `userId` của phiên hiện tại.

# Lấy Số Lượng Sản Phẩm Trong Giỏ

Dùng API này để hiển thị badge số lượng trên icon giỏ hàng ở header.

```http
GET /api/v1/shopping-cart/product-count
```

Response:

```json
{
  "count": 2
}
```

Lưu ý: `count` là số dòng sản phẩm trong giỏ, không phải tổng quantity. Ví dụ một dòng sản phẩm có `amount = 3` vẫn được tính là `1`. Nếu muốn hiển thị tổng số lượng item thực tế, hãy gọi API lấy giỏ hàng rồi cộng `amount` của từng sản phẩm.

Ví dụ JavaScript:

```js
async function fetchShoppingCartProductCount() {
  const response = await fetch('/api/v1/shopping-cart/product-count');

  if (!response.ok) {
    throw new Error('Can not fetch shopping cart product count');
  }

  const data = await response.json();
  return data.count;
}

fetchShoppingCartProductCount()
  .then(count => {
    document.querySelectorAll('.shopping-cart-product-count')
      .forEach(element => {
        element.textContent = count;
      });
  });
```

# Lấy Danh Sách Sản Phẩm Trong Giỏ

Dùng API này khi cần render dropdown mini-cart, trang giỏ hàng bằng frontend, hoặc đồng bộ lại UI sau khi thêm/xóa/cập nhật sản phẩm.

```http
GET /api/v1/shopping-cart?currencyId={currencyId}
```

Tham số:

| Tên | Kiểu | Ý nghĩa |
|---|---:|---|
| `currencyId` | `long` | ID tiền tệ dùng để format giá sản phẩm và tổng tiền. Nên truyền currency đang được chọn trên giao diện. |

Ví dụ:

```http
GET /api/v1/shopping-cart?currencyId=1
```

Response rút gọn:

```json
{
  "id": 1001,
  "products": [
    {
      "id": 501,
      "product": {
        "id": 12,
        "productName": "Sample Product",
        "productCode": "SP001",
        "iconImage": {
          "id": 10,
          "name": "sample.png"
        },
        "price": "120000",
        "formattedPrice": "120,000",
        "formattedPriceIncludeIsoCode": "120,000 VND",
        "formattedPriceIncludeSymbol": "120,000 ₫",
        "discountPercent": 10,
        "status": "ACTIVATED"
      },
      "amount": 2,
      "totalAmountMoney": 240000,
      "formattedTotalAmountMoney": "240,000",
      "formattedTotalAmountMoneyIncludeIsoCode": "240,000 VND",
      "formattedTotalAmountMoneyIncludeSymbol": "240,000 ₫",
      "size": null,
      "color": null,
      "material": null,
      "deliveryRequired": true
    }
  ],
  "totalAmountMoney": "240000",
  "formattedTotalAmountMoney": "240,000",
  "formattedTotalAmountMoneyIncludeIsoCode": "240,000 VND",
  "formattedTotalAmountMoneyIncludeSymbol": "240,000 ₫",
  "containsDeliveryRequiredProduct": true,
  "createdAt": 1710000000000,
  "updatedAt": 1710000000000
}
```

Các field quan trọng cho giao diện:

| Field | Ý nghĩa |
|---|---|
| `products` | Danh sách dòng sản phẩm trong giỏ. |
| `products[].id` | ID dòng sản phẩm trong giỏ, dùng khi cập nhật/xóa dòng đó. |
| `products[].product` | Thông tin sản phẩm gốc: tên, mã, ảnh, giá, trạng thái. |
| `products[].amount` | Số lượng của dòng sản phẩm. |
| `products[].totalAmountMoney` | Thành tiền của dòng sản phẩm. |
| `products[].size`, `color`, `material` | Biến thể sản phẩm nếu có. |
| `totalAmountMoney` | Tổng tiền giỏ hàng dạng số chuỗi. |
| `formattedTotalAmountMoneyIncludeSymbol` | Tổng tiền đã format kèm ký hiệu tiền tệ, nên dùng để hiển thị. |
| `containsDeliveryRequiredProduct` | Cho biết giỏ hàng có sản phẩm cần giao hàng hay không. |

# Ví Dụ Render Mini Cart

```js
async function fetchShoppingCart(currencyId) {
  const response = await fetch(`/api/v1/shopping-cart?currencyId=${currencyId}`);

  if (!response.ok) {
    throw new Error('Can not fetch shopping cart');
  }

  return response.json();
}

function renderMiniCart(cart) {
  const listElement = document.querySelector('#miniCartProducts');
  const totalElement = document.querySelector('#miniCartTotal');

  listElement.innerHTML = cart.products.map(item => `
    <div class="mini-cart-item">
      <img src="${item.product.iconImage?.url || ''}" alt="">
      <div>
        <div>${item.product.productName}</div>
        <div>${item.amount} x ${item.product.formattedPriceIncludeSymbol}</div>
      </div>
      <strong>${item.formattedTotalAmountMoneyIncludeSymbol}</strong>
    </div>
  `).join('');

  totalElement.textContent = cart.formattedTotalAmountMoneyIncludeSymbol;
}

fetchShoppingCart(1)
  .then(renderMiniCart)
  .catch(() => {
    document.querySelector('#miniCartProducts').innerHTML = '';
    document.querySelector('#miniCartTotal').textContent = '';
  });
```

# Gợi Ý Tích Hợp UI

- Header badge: gọi `/api/v1/shopping-cart/product-count` sau khi trang load và sau mỗi thao tác thêm/xóa sản phẩm.
- Mini-cart hoặc trang giỏ hàng động: gọi `/api/v1/shopping-cart?currencyId=...`.
- Nếu muốn hiển thị tổng quantity thực tế, dùng:

```js
const totalQuantity = cart.products.reduce(
  (sum, item) => sum + Number(item.amount || 0),
  0
);
```

- Nếu API lấy giỏ hàng trả lỗi do chưa có giỏ hàng hiện tại, frontend nên hiển thị trạng thái giỏ hàng rỗng.
- Các giá trị `formatted...IncludeSymbol` phù hợp để hiển thị trực tiếp; các giá trị số như `totalAmountMoney` phù hợp để tính toán.