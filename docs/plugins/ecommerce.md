# ecommerce

Catalog, stores, shopping carts, orders, and checkout.

- **Marketplace version on core 1.6.1:** `1.5.9`.
- **Verified modules:** `admin-plugin`, `web-plugin`, `socket-plugin`.
- **Installation:** Passed. See the environment and general limitations in the [test report](test-report.md).

## Module map

| Lane / directory | Declared package | Declared runtime dependencies |
|---|---|---|
| `admin-plugin` — `admin/plugins/ecommerce` | `org.youngmonkeys.ecommerce` | Not declared |
| `web-plugin` — `web/plugins/ecommerce` | `org.youngmonkeys.ecommerce` | Not declared |
| `socket-plugin` — `socket/plugins/ecommerce` | `org.youngmonkeys.ecommerce` | Not declared |

## HTTP, UI, and resources

The paths below come from annotations in the JAR. Mount prefixes and access permissions may differ by lane; the URLs that were actually called are listed in the testing section.

**admin-plugin** — 413 method/URI combinations identified; representative sample:

| Annotation HTTP | Class |
|---|---|
| `GET /api/v1/banks` | `AdminApiBankController` |
| `GET /api/v1/shops` | `AdminApiShopController` |
| `GET /api/v1/orders` | `AdminApiOrderController` |
| `GET /api/v1/sellers` | `AdminApiShopSellerController` |
| `GET /api/v1/shop-agencies` | `AdminApiShopAgencyController` |
| `GET /api/v1/products` | `AdminApiProductController` |
| `GET /api/v1/exchange-rates` | `AdminApExchangeRateController` |
| `POST /api/v1/qr-code` | `AdminApiQrCodeController` |
| `POST /api/v1/banks/add` | `AdminApiBankController` |
| `POST /api/v1/shops/add` | `AdminApiShopController` |
| `POST /api/v1/products/add` | `AdminApiProductController` |
| `POST /api/v1/affiliate-tokens/add` | `AdminApiAffiliateTokenController` |
| `PUT /api/v1/settings` | `AdminApiEcommerceSettingController` |
| `PUT /api/v1/products/draft` | `AdminApiProductController` |
| `PUT /api/v1/products/prices` | `AdminApiProductController` |
| `PUT /api/v1/products/archive` | `AdminApiProductController` |
| `DELETE /api/v1/products` | `AdminApiProductController` |
| `DELETE /api/v1/product-tags` | `AdminApiProductTagController` |
| `DELETE /api/v1/shop-agencies` | `AdminApiShopAgencyController` |

**web-plugin** — 83 method/URI combinations identified; representative sample:

| Annotation HTTP | Class |
|---|---|
| `GET /orders` | `WebApiOrderController` |
| `GET /products` | `WebApiProductController` |
| `GET /referral` | `WebAffiliateController` |
| `GET /product-categories` | `WebApiCategoryController` |
| `GET /countries` | `WebApiCountryController` |
| `GET /commissions/{year}` | `WebApiCommissionController` |
| `GET /shopping-cart` | `WebApiShoppingCartController` |
| `POST /qr-code` | `WebApiQrCodeController` |
| `POST /checkout` | `WebApiCheckoutController` |
| `POST /orders/create` | `WebApiOrderController` |
| `POST /products/checkout` | `WebApiProductCheckoutController` |
| `PUT /orders/{id}/waiting-to-confirm` | `WebApiOrderController` |
| `PUT /checkout/shopping-cart-products/{id}` | `WebApiCheckoutController` |
| `DELETE /checkout/shopping-cart-products/{id}` | `WebApiCheckoutController` |
| `GET /ecommerce/products/{code}` | `WebProductController` |
| `GET /checkout/shopping-cart` | `WebCheckoutController` |

- **admin-plugin – Menus (final keys and paths in menus.properties):** `ecommerce: /`, `orders: /orders`, `orders_create: ~/orders/create`, `orders_details: ~/orders/{id}`, `orders_edit: ~/orders/{id}/edit`, `orders_history_details: ~/orders/{id}/histories/{historyId}` (+76).

- **admin-plugin – Template:** `ecommerce/affiliate-token/add-target.html`, `ecommerce/affiliate-token/add.html`, `ecommerce/affiliate-token/details.html`, `ecommerce/affiliate-token/edit.html`, `ecommerce/affiliate-token/list.html`, `ecommerce/affiliate-token/scripts.html`, `ecommerce/affiliate-token/target-list.html` (+197).

- **admin-plugin – Static resources:** `ecommerce/css/style.css`, `ecommerce/editors/text.js`, `ecommerce/files/import-product-price-list-template.xlsx`, `ecommerce/js/JsBarcode.all.min.js` (+5).

- **web-plugin – Template:** `checkout/shopping-cart-empty.html`, `checkout/shopping-cart.html`, `ecommerce/address/scripts.html`, `ecommerce/affiliate/affiliate-token-details.html`, `ecommerce/affiliate/affiliate-token-list.html`, `ecommerce/affiliate/affiliate.html`, `ecommerce/affiliate/voucher-details.html` (+13).

- **web-plugin – Static resources:** `ecommerce/css/style.css`, `ecommerce/js/main.js`, `ecommerce/js/qrcode.min.js`.

## Data and migrations

- **Table in DDL packaging (98):** `ecommerce_administrative_units`, `ecommerce_affiliate_token_targets`, `ecommerce_affiliate_token_usage_histories`, `ecommerce_affiliate_token_usages`, `ecommerce_affiliate_token_user_usages`, `ecommerce_affiliate_tokens`, `ecommerce_banks`, `ecommerce_countries`, `ecommerce_deliverable_products`, `ecommerce_delivery_order_histories`, `ecommerce_delivery_order_products`, `ecommerce_delivery_orders`, `ecommerce_delivery_service_settings`, `ecommerce_districts`, `ecommerce_exchange_rates`, `ecommerce_invoice_orders`, `ecommerce_invoice_products`, `ecommerce_nearby_districts`, `ecommerce_order_histories`, `ecommerce_order_product_children`, `ecommerce_order_products`, `ecommerce_order_recipients`, `ecommerce_orders`, `ecommerce_payment_histories`, `ecommerce_payment_service_settings`, `ecommerce_process_delivery_orders`, `ecommerce_product_bonuses`, `ecommerce_product_books`, `ecommerce_product_categories`, `ecommerce_product_categories_i18n`, `ecommerce_product_category_medias`, `ecommerce_product_category_parents`, `ecommerce_product_category_product_medias`, `ecommerce_product_category_products`, `ecommerce_product_color_medias`, `ecommerce_product_colors`, `ecommerce_product_currencies`, `ecommerce_product_descriptions`, `ecommerce_product_descriptions_i18n`, `ecommerce_product_histories`, `ecommerce_product_import_price_histories`, `ecommerce_product_material_medias`, `ecommerce_product_materials`, `ecommerce_product_medias`, `ecommerce_product_meta`, `ecommerce_product_package_histories`, `ecommerce_product_package_products`, `ecommerce_product_packages`, `ecommerce_product_price_histories`, `ecommerce_product_prices`, `ecommerce_product_size_color_price_histories`, `ecommerce_product_size_color_prices`, `ecommerce_product_size_color_quantities`, `ecommerce_product_sizes`, `ecommerce_product_tag_products`, `ecommerce_product_tags`, `ecommerce_products`, `ecommerce_provinces`, `ecommerce_set_products`, `ecommerce_shop_agencies`, `ecommerce_shop_agency_members`, `ecommerce_shop_agency_products`, `ecommerce_shop_bank_accounts`, `ecommerce_shop_branch_details`, `ecommerce_shop_branches`, `ecommerce_shop_commission_rate_histories`, `ecommerce_shop_commission_rates`, `ecommerce_shop_details`, `ecommerce_shop_product_colors`, `ecommerce_shop_product_materials`, `ecommerce_shop_product_price_list_histories`, `ecommerce_shop_product_price_list_product_prices`, `ecommerce_shop_product_price_list_products`, `ecommerce_shop_product_price_list_targets`, `ecommerce_shop_product_price_lists`, `ecommerce_shop_seller_commission_histories`, `ecommerce_shop_seller_customer_commissions`, `ecommerce_shop_seller_customers`, `ecommerce_shop_seller_monthly_commissions`, `ecommerce_shop_sellers`, `ecommerce_shop_tax_setting_histories`, `ecommerce_shop_tax_settings`, `ecommerce_shop_warehouse_products`, `ecommerce_shop_warehouses`, `ecommerce_shopping_cart_products`, `ecommerce_shopping_carts`, `ecommerce_shops`, `ecommerce_upsell_products`, `ecommerce_user_balance_histories`, `ecommerce_user_balances`, `ecommerce_user_order_statuses`, `ecommerce_voucher_targets`, `ecommerce_voucher_usage_histories`, `ecommerce_voucher_usages`, `ecommerce_voucher_user_usages`, `ecommerce_vouchers`, `ecommerce_wards`, `ecommerce_warehouse_product_operation_histories`.
- **SQL admin-plugin (141 files):** `resources/scripts/administrative.sql`, `resources/scripts/affiliate.sql`, `resources/scripts/delivery.sql`, `resources/scripts/product_category_product_medias.sql`, `resources/scripts/alter_order_indexes.sql`, `resources/scripts/alter_delivery_indexes.sql`, `resources/scripts/alter_tables_10.sql` (+134).

## JARs, configuration, and extension points

### admin-plugin

- **JARs inspected:** `ecommerce-admin-plugin-1.5.9.jar`, `ecommerce-sdk-1.5.9.jar`; 2166 top-level classes after deduplicating by package and class name within the lane. The SDK can appear in multiple lanes.
- **Notable packages:** `org.youngmonkeys.ecommerce.admin.controller.api`, `org.youngmonkeys.ecommerce.admin.controller.service`, `org.youngmonkeys.ecommerce.pagination` (+39).
- **Other library JARs:** `core-3.5.3.jar`, `jai-imageio-core-1.4.0.jar`, `javase-3.5.3.jar`, `jcommander-1.82.jar`.
- **Controllers, services, and repositories (sample):** `AddressService`, `AdminAddressService`, `AdminAdministrativeUnitControllerService`, `AdminAdministrativeUnitRepository`, `AdminAdministrativeUnitService`, `AdminAdministrativeUnitValidator`, `AdminAffiliateTokenController`, `AdminAffiliateTokenControllerService`, `AdminAffiliateTokenRepository`.
- **Configuration and permission classes (sample):** `AdminEcommerceAdminRoleConfig`, `AdminEcommerceConfig`, `AdminEcommerceDataAppenderConfig`, `AdminEcommerceInvoiceGenerationScriptConfig`, `AdminEcommerceLetterConfig`, `AdminEcommerceMailConfig`, `AdminEcommerceNotificationConfig` (+9).
- **Potential extension points based on class names:** `AdminCreateProductEventHandler`, `AdminFetchActivatedCountriesEventHandler`, `AdminFetchDeliveryOptionDescriptionEventHandler`, `AdminFetchProductCategoryStatusDescriptionEventHandler`, `OrderActionEventHandler`.

### web-plugin

- **JARs inspected:** `ecommerce-sdk-1.5.9.jar`, `ecommerce-web-plugin-1.5.9.jar`; 1846 top-level classes after deduplicating by package and class name within the lane. The SDK can appear in multiple lanes.
- **Notable packages:** `org.youngmonkeys.ecommerce.controller.api`, `org.youngmonkeys.ecommerce.controller.service`, `org.youngmonkeys.ecommerce.pagination` (+36).
- **Other library JARs:** `core-3.5.3.jar`, `jai-imageio-core-1.4.0.jar`, `javase-3.5.3.jar`, `jcommander-1.82.jar`.
- **Controllers, services, and repositories (sample):** `AddressService`, `AdministrativeUnitRepository`, `AdministrativeUnitService`, `AffiliateTokenControllerService`, `AffiliateTokenRepository`, `AffiliateTokenService`, `AffiliateTokenTargetRepository`, `AffiliateTokenTargetService`, `AffiliateTokenTargetValidator`.
- **Configuration and permission classes (sample):** `DeliveryServiceSetting`, `EcommercePageFragmentConfig`, `PaymentServiceSetting`, `ShopTaxSetting`, `WebEcommerceConfig`, `WebEcommercePageFragmentConfig`.
- **Potential extension points based on class names:** `WebGetProductCategoryDetailsEzyFunctionEventHandler`, `WebGetProductCategoryPaginationEzyFunctionEventHandler`, `WebGetProductDetailsEzyFunctionEventHandler`, `WebGetProductPaginationEzyFunctionEventHandler`.

### socket-plugin

- **JARs inspected:** `ecommerce-sdk-1.5.9.jar`, `ecommerce-socket-plugin-1.5.9.jar`; 1304 top-level classes after deduplicating by package and class name within the lane. The SDK can appear in multiple lanes.
- **Notable packages:** `org.youngmonkeys.ecommerce.controller.api`, `org.youngmonkeys.ecommerce.controller.service`, `org.youngmonkeys.ecommerce.pagination` (+19).
- **Controllers, services, and repositories (sample):** `AddressService`, `AdministrativeUnitRepository`, `AdministrativeUnitService`, `AffiliateTokenControllerService`, `AffiliateTokenRepository`, `AffiliateTokenService`, `AffiliateTokenTargetRepository`, `AffiliateTokenTargetService`, `AffiliateTokenTargetValidator`.
- **Configuration and permission classes (sample):** `DeliveryServiceSetting`, `EcommercePageFragmentConfig`, `PaymentServiceSetting`, `ShopTaxSetting`.
- **Potential extension points based on class names:** `PluginEntryLoader`.
- **Entry loader:** `org.youngmonkeys.ecommerce.socket.plugin.PluginEntryLoader`.
- **Controller, handler, event, and request classes (sample):** `CreateProductEventHandler`, `FetchActivatedCountriesEventHandler`, `FetchAddressTextEventHandler`, `FetchProvincesByCountryIdEventHandler`, `FetchWardsByDistrictIdEventHandler`, `OrderActionEventHandler` (+5).

Classes and resources show that extension points are packaged; they do not establish API stability or confirm that every handler path has run.

## Sandbox observations

Runtime-installed and activated on core **1.6.1** as part of the `meeting` transitive dependency closure; the module loaded and activated cleanly. The detailed route observations below are carried forward from the 1.5.9 sandbox run and were not re-run on 1.6.1: Admin `/ecommerce/orders`, `/ecommerce/products` → 200; the Web page `/products` is not available in Freestyle. No real orders or payments were tested.

See module-loading and TCP port evidence in the [Socket checks](test-report.md#installable-packages-and-http-tests). Socket communication was not verified with a client.

## Integration notes

Orders illustrate business identifiers, filtering and pagination, and state transitions. Add the Ecommerce dependency only if the application needs this module's behavior.

[Back to the plugin index](README.md)
