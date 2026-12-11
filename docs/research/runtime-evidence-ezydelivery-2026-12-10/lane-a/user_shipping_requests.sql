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

CREATE TABLE IF NOT EXISTS `ezydelivery_user_shipping_requests` (
    `id` bigint unsigned NOT NULL AUTO_INCREMENT,
    `shop_id` bigint unsigned NOT NULL DEFAULT 0,
    `creator_admin_id` bigint unsigned NOT NULL DEFAULT 0,
    `creator_user_id` bigint unsigned NOT NULL DEFAULT 0,
    `for_entity_type` varchar(120) COLLATE utf8mb4_unicode_520_ci,
    `for_entity_id` bigint unsigned NOT NULL DEFAULT 0,
    `delivery_method` varchar(50) COLLATE utf8mb4_unicode_520_ci NOT NULL,
    `recipient_customer_code` varchar(64) COLLATE utf8mb4_unicode_520_ci,
    `recipient_full_name` varchar(64) COLLATE utf8mb4_unicode_520_ci NOT NULL,
    `recipient_first_name` varchar(64) COLLATE utf8mb4_unicode_520_ci,
    `recipient_last_name` varchar(64) COLLATE utf8mb4_unicode_520_ci,
    `recipient_phone_number` varchar(20) COLLATE utf8mb4_unicode_520_ci NOT NULL,
    `recipient_email` varchar(120) COLLATE utf8mb4_unicode_520_ci,
    `recipient_country_id` bigint unsigned NOT NULL DEFAULT 0,
    `recipient_province_id` bigint unsigned NOT NULL DEFAULT 0,
    `recipient_district_id` bigint unsigned NOT NULL DEFAULT 0,
    `recipient_ward_id` bigint unsigned NOT NULL DEFAULT 0,
    `recipient_country_name` varchar(200) COLLATE utf8mb4_unicode_520_ci,
    `recipient_province_name` varchar(200) COLLATE utf8mb4_unicode_520_ci,
    `recipient_district_name` varchar(200) COLLATE utf8mb4_unicode_520_ci,
    `recipient_ward_name` varchar(200) COLLATE utf8mb4_unicode_520_ci,
    `recipient_city_name` varchar(200) COLLATE utf8mb4_unicode_520_ci,
    `recipient_postal_code` varchar(32) COLLATE utf8mb4_unicode_520_ci,
    `recipient_detailed_address` varchar(300) COLLATE utf8mb4_unicode_520_ci NOT NULL,
    `notes` mediumtext COLLATE utf8mb4_unicode_520_ci,
    `status` varchar(50) COLLATE utf8mb4_unicode_520_ci NOT NULL,
    `created_at` datetime NOT NULL,
    `updated_at` datetime NOT NULL,
    `expected_delivery_time` datetime NOT NULL,
    `processed_at` datetime,
    PRIMARY KEY (`id`),
    INDEX `index_shop_processed_at_status_id` (`shop_id`, `processed_at`, `status`, `id`),
    INDEX `index_shop_expected_delivery_time_status_id` (`shop_id`, `expected_delivery_time`, `status`, `id`),
    INDEX `index_creator_user_id_processed_at_status_id` (`creator_user_id`, `processed_at`, `status`, `id`),
    INDEX `index_processed_at_status_id` (`processed_at`, `status`, `id`),
    INDEX `index_expected_delivery_time_status_id` (`expected_delivery_time`, `status`, `id`),
    INDEX `index_status_id` (`status`, `id`),
    INDEX `index_shop_pagination` (`shop_id`, `creator_admin_id`, `creator_user_id`, `for_entity_type`, `for_entity_id`, `delivery_method`, `status`, `id`),
    INDEX `index_creator_user_pagination` (`creator_user_id`, `for_entity_type`, `for_entity_id`, `delivery_method`, `status`, `id`),
    INDEX `index_for_entity_pagination` (`for_entity_type`, `for_entity_id`, `delivery_method`, `status`, `id`),
    INDEX `index_delivery_method_pagination` (`delivery_method`, `status`, `id`)
) ENGINE=InnoDB AUTO_INCREMENT=1 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_520_ci;
