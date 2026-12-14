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

ALTER TABLE `ezydelivery_user_shipping_requests`
ADD COLUMN `for_entity_type` varchar(120) COLLATE utf8mb4_unicode_520_ci,
ADD COLUMN `for_entity_id` bigint unsigned NOT NULL DEFAULT 0,
ADD INDEX `index_shop_pagination` (`shop_id`, `creator_admin_id`, `creator_user_id`, `for_entity_type`, `for_entity_id`, `delivery_method`, `status`, `id`),
ADD INDEX `index_creator_user_pagination` (`creator_user_id`, `for_entity_type`, `for_entity_id`, `delivery_method`, `status`, `id`),
ADD INDEX `index_for_entity_pagination` (`for_entity_type`, `for_entity_id`, `delivery_method`, `status`, `id`),
ADD INDEX `index_delivery_method_pagination` (`delivery_method`, `status`, `id`)
