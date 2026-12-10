/*
 * Copyright 2025 youngmonkeys.org
 * 
 * Licensed under the ezyplatform, Version 1.0.0 (the "License");
 * you may not use this file except in compliance with the License.
 * You may obtain a copy of the License at
 * 
 *     https://youngmonkeys.org/licenses/ezyplatform-1.0.0.txt
 * 
 * Unless required by applicable law or agreed to in writing, software
 * distributed under the License is distributed on an "AS IS" BASIS,
 * WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
 * See the License for the specific language governing permissions and
 * limitations under the License.
*/

ALTER TABLE `ecommerce_shop_warehouse_products`
ADD COLUMN `size_id` bigint unsigned NOT NULL DEFAULT 0 AFTER `product_id`,
ADD COLUMN `color_id` bigint unsigned NOT NULL DEFAULT 0 AFTER `size_id`,
ADD COLUMN `material_id` bigint unsigned NOT NULL DEFAULT 0 AFTER `color_id`,
MODIFY COLUMN remaining_amount BIGINT NOT NULL,
ADD UNIQUE KEY `key_warehouse_product` (`warehouse_id`, `product_id`, `size_id`, `color_id`, `material_id`),
ADD INDEX `index_pagination_warehouse_product` (`warehouse_id`, `product_id`, `size_id`, `color_id`, `material_id`, `remaining_amount`, `id`);

DROP TABLE IF EXISTS ecommerce_shop_warehouse_product_size_colors;

DROP TABLE IF EXISTS ecommerce_warehouse_product_import_histories;

DROP TABLE IF EXISTS ecommerce_warehouse_product_export_histories;

ALTER TABLE `ecommerce_shop_warehouse_products`
DROP INDEX key_warehouse_id_product_id;

ALTER TABLE `ecommerce_shop_warehouse_products`
DROP INDEX index_remaining_amount;
