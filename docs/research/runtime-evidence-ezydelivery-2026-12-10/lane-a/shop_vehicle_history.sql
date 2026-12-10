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

CREATE TABLE IF NOT EXISTS ezydelivery_shop_vehicle_histories (
    `id` bigint unsigned NOT NULL AUTO_INCREMENT,
    `shop_vehicle_id` bigint unsigned NOT NULL DEFAULT 0,
    `do_action` varchar(50) COLLATE utf8mb4_unicode_520_ci NOT NULL,
    `shop_id` bigint unsigned NOT NULL DEFAULT 0,
    `agency_id` bigint unsigned NOT NULL DEFAULT 0,
    `warehouse_id` bigint unsigned NOT NULL DEFAULT 0,
    `owner_user_id` bigint unsigned NOT NULL DEFAULT 0,
    `owner_admin_id` bigint unsigned NOT NULL DEFAULT 0,
    `owner_name` varchar(120) COLLATE utf8mb4_unicode_520_ci,
    `owner_email` varchar(120) COLLATE utf8mb4_unicode_520_ci,
    `owner_phone_number` varchar(20) COLLATE utf8mb4_unicode_520_ci,
    `owner_address` varchar(300) COLLATE utf8mb4_unicode_520_ci,
    `owner_identifier` varchar(120) COLLATE utf8mb4_unicode_520_ci,
    `license_plate_number` varchar(12) COLLATE utf8mb4_unicode_520_ci NOT NULL,
    `display_name` varchar(120) COLLATE utf8mb4_unicode_520_ci,
    `driver_name` varchar(120) COLLATE utf8mb4_unicode_520_ci,
    `driver_email` varchar(120) COLLATE utf8mb4_unicode_520_ci,
    `driver_phone_number` varchar(20) COLLATE utf8mb4_unicode_520_ci,
    `driver_identifier` varchar(120) COLLATE utf8mb4_unicode_520_ci,
    `driver_address` varchar(300) COLLATE utf8mb4_unicode_520_ci,
    `renter_user_id` bigint unsigned NOT NULL DEFAULT 0,
    `renter_admin_id` bigint unsigned NOT NULL DEFAULT 0,
    `renter_name` varchar(120) COLLATE utf8mb4_unicode_520_ci,
    `renter_email` varchar(120) COLLATE utf8mb4_unicode_520_ci,
    `renter_phone_number` varchar(20) COLLATE utf8mb4_unicode_520_ci,
    `renter_address` varchar(300) COLLATE utf8mb4_unicode_520_ci,
    `renter_identifier` varchar(120) COLLATE utf8mb4_unicode_520_ci,
    `from_border_gate_id` bigint unsigned NOT NULL DEFAULT 0,
    `to_border_gate_id` bigint unsigned NOT NULL DEFAULT 0,
    `by_admin_id` bigint unsigned NOT NULL DEFAULT 0,
    `by_user_id` bigint unsigned NOT NULL DEFAULT 0,
    `main_driver_admin_id` bigint unsigned NOT NULL DEFAULT 0,
    `main_driver_user_id` bigint unsigned NOT NULL DEFAULT 0,
    `packing_country_id` bigint unsigned NOT NULL DEFAULT 0,
    `packing_province_id` bigint unsigned NOT NULL DEFAULT 0,
    `packing_district_id` bigint unsigned NOT NULL DEFAULT 0,
    `packing_ward_id` bigint unsigned NOT NULL DEFAULT 0,
    `packing_address_number` varchar(120) COLLATE utf8mb4_unicode_520_ci,
    `packing_address` varchar(300) COLLATE utf8mb4_unicode_520_ci,
    `vehicle_type` varchar(120) COLLATE utf8mb4_unicode_520_ci NOT NULL,
    `cargo_type` varchar(120) COLLATE utf8mb4_unicode_520_ci,
    `load_capacity_in_kg` bigint unsigned NOT NULL DEFAULT 0,
    `number_of_seats` bigint unsigned NOT NULL DEFAULT 0,
    `inspection_expiry_months` bigint unsigned NOT NULL DEFAULT 0,
    `media_id` bigint unsigned NOT NULL DEFAULT 0,
    `status` varchar(50) COLLATE utf8mb4_unicode_520_ci NOT NULL,
    `detailed_status` varchar(120) COLLATE utf8mb4_unicode_520_ci,
    `notes` mediumtext COLLATE utf8mb4_unicode_520_ci,
    `last_inspection_at` datetime,
    `next_inspection_at` datetime,
    `created_at` datetime NOT NULL,
    PRIMARY KEY (`id`),
    INDEX `index_shop_vehicle_id_do_action_id` (`shop_vehicle_id`, `do_action`, `id`),
    INDEX `index_do_action` (`do_action`)
) ENGINE=InnoDB AUTO_INCREMENT=1 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_520_ci;
