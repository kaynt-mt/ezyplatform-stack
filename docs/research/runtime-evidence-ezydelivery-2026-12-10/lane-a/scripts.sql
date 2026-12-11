/*
 * Copyright 2024 youngmonkeys.org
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

CREATE TABLE IF NOT EXISTS ezydelivery_shop_vehicles (
    `id` bigint unsigned NOT NULL AUTO_INCREMENT,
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
    `added_by_admin_id` bigint unsigned NOT NULL DEFAULT 0,
    `added_by_user_id` bigint unsigned NOT NULL DEFAULT 0,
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
    `status` varchar(50) COLLATE utf8mb4_unicode_520_ci NOT NULL,
    `detailed_status` varchar(120) COLLATE utf8mb4_unicode_520_ci,
    `last_inspection_at` datetime,
    `next_inspection_at` datetime,
    `created_at` datetime NOT NULL,
    `updated_at` datetime NOT NULL,
    PRIMARY KEY (`id`),
    INDEX `index_license_plate_number` (`license_plate_number`),
    INDEX `index_shop_id` (`shop_id`),
    INDEX `index_driver_phone_number` (`driver_phone_number`),
    INDEX `index_main_driver_admin_id` (`main_driver_admin_id`),
    INDEX `index_main_driver_user_id` (`main_driver_user_id`),
    INDEX `index_packing_country_id` (`packing_country_id`),
    INDEX `index_vehicle_type` (`vehicle_type`),
    INDEX `index_status` (`status`),
    INDEX `index_created_at` (`created_at`),
    INDEX `index_updated_at` (`updated_at`)
) ENGINE=InnoDB AUTO_INCREMENT=1 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_520_ci;

CREATE TABLE IF NOT EXISTS ezydelivery_shop_vehicle_product_packages (
    `id` bigint unsigned NOT NULL AUTO_INCREMENT,
    `vehicle_id` bigint unsigned NOT NULL,
    `package_id` bigint unsigned NOT NULL,
    `added_by_admin_id` bigint unsigned NOT NULL DEFAULT 0,
    `added_by_user_id` bigint unsigned NOT NULL DEFAULT 0,
    `updated_by_admin_id` bigint unsigned NOT NULL DEFAULT 0,
    `updated_by_user_id` bigint unsigned NOT NULL DEFAULT 0,
    `status` varchar(50) COLLATE utf8mb4_unicode_520_ci NOT NULL,
    `created_at` datetime NOT NULL,
    `updated_at` datetime NOT NULL,
    PRIMARY KEY (`id`),
    UNIQUE KEY `key_vehicle_id_package_id` (`vehicle_id`, `package_id`),
    INDEX `index_vehicle_id` (`vehicle_id`),
    INDEX `index_package_id` (`package_id`),
    INDEX `index_added_by_admin_id` (`added_by_admin_id`),
    INDEX `index_added_by_user_id` (`added_by_user_id`),
    INDEX `index_updated_by_admin_id` (`updated_by_admin_id`),
    INDEX `index_updated_by_user_id` (`updated_by_user_id`),
    INDEX `index_status` (`status`),
    INDEX `index_created_at` (`created_at`),
    INDEX `index_updated_at` (`updated_at`)
) ENGINE=InnoDB AUTO_INCREMENT=1 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_520_ci;
