/*
 * Copyright 2026 youngmonkeys.org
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

ALTER TABLE `ezydelivery_shop_vehicle_product_packages`
DROP PRIMARY KEY,
ADD COLUMN `id` bigint unsigned NOT NULL AUTO_INCREMENT FIRST,
ADD PRIMARY KEY (`id`),
ADD UNIQUE KEY `key_vehicle_id_package_id` (`vehicle_id`, `package_id`);

ALTER TABLE `ezydelivery_user_shipping_rates`
DROP PRIMARY KEY,
ADD COLUMN `id` bigint unsigned NOT NULL AUTO_INCREMENT FIRST,
ADD PRIMARY KEY (`id`),
ADD UNIQUE KEY `key_user_id_currency_id` (`user_id`, `currency_id`);

ALTER TABLE `ezydelivery_delivery_order_shipping_rates`
DROP PRIMARY KEY,
ADD COLUMN `id` bigint unsigned NOT NULL AUTO_INCREMENT FIRST,
ADD PRIMARY KEY (`id`),
ADD UNIQUE KEY `key_delivery_order_id_currency_id` (`delivery_order_id`, `currency_id`);
