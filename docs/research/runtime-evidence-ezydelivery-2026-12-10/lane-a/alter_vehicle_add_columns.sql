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

ALTER TABLE ezydelivery_shop_vehicles
MODIFY COLUMN `shop_id` bigint unsigned NOT NULL DEFAULT 0;

ALTER TABLE ezydelivery_shop_vehicles
ADD COLUMN `agency_id` bigint unsigned NOT NULL DEFAULT 0 AFTER `shop_id`;

ALTER TABLE ezydelivery_shop_vehicles
ADD COLUMN `warehouse_id` bigint unsigned NOT NULL DEFAULT 0 AFTER `agency_id`;

ALTER TABLE ezydelivery_shop_vehicles
ADD COLUMN `owner_user_id` bigint unsigned NOT NULL DEFAULT 0 AFTER `warehouse_id`;

ALTER TABLE ezydelivery_shop_vehicles
ADD COLUMN `owner_admin_id` bigint unsigned NOT NULL DEFAULT 0 AFTER `owner_user_id`;

ALTER TABLE ezydelivery_shop_vehicles
ADD COLUMN `owner_name` varchar(120) COLLATE utf8mb4_unicode_520_ci AFTER `owner_admin_id`;

ALTER TABLE ezydelivery_shop_vehicles
ADD COLUMN `owner_email` varchar(120) COLLATE utf8mb4_unicode_520_ci AFTER `owner_name`;

ALTER TABLE ezydelivery_shop_vehicles
ADD COLUMN `owner_phone_number` varchar(20) COLLATE utf8mb4_unicode_520_ci AFTER `owner_email`;

ALTER TABLE ezydelivery_shop_vehicles
ADD COLUMN `owner_address` varchar(300) COLLATE utf8mb4_unicode_520_ci AFTER `owner_phone_number`;

ALTER TABLE ezydelivery_shop_vehicles
ADD COLUMN `owner_identifier` varchar(120) COLLATE utf8mb4_unicode_520_ci AFTER `owner_address`;

ALTER TABLE ezydelivery_shop_vehicles
MODIFY COLUMN `driver_name` varchar(120) COLLATE utf8mb4_unicode_520_ci;

ALTER TABLE ezydelivery_shop_vehicles
ADD COLUMN `driver_email` varchar(120) COLLATE utf8mb4_unicode_520_ci AFTER `driver_name`;

ALTER TABLE ezydelivery_shop_vehicles
ADD COLUMN `driver_identifier` varchar(120) COLLATE utf8mb4_unicode_520_ci AFTER `driver_phone_number`;

ALTER TABLE ezydelivery_shop_vehicles
ADD COLUMN `driver_address` varchar(300) COLLATE utf8mb4_unicode_520_ci AFTER `driver_identifier`;

ALTER TABLE ezydelivery_shop_vehicles
ADD COLUMN `renter_user_id` bigint unsigned NOT NULL DEFAULT 0 AFTER `driver_address`;

ALTER TABLE ezydelivery_shop_vehicles
ADD COLUMN `renter_admin_id` bigint unsigned NOT NULL DEFAULT 0 AFTER `renter_user_id`;

ALTER TABLE ezydelivery_shop_vehicles
ADD COLUMN `renter_name` varchar(120) COLLATE utf8mb4_unicode_520_ci AFTER `renter_admin_id`;

ALTER TABLE ezydelivery_shop_vehicles
ADD COLUMN `renter_email` varchar(120) COLLATE utf8mb4_unicode_520_ci AFTER `renter_name`;

ALTER TABLE ezydelivery_shop_vehicles
ADD COLUMN `renter_phone_number` varchar(20) COLLATE utf8mb4_unicode_520_ci AFTER `renter_email`;

ALTER TABLE ezydelivery_shop_vehicles
ADD COLUMN `renter_address` varchar(300) COLLATE utf8mb4_unicode_520_ci AFTER `renter_phone_number`;

ALTER TABLE ezydelivery_shop_vehicles
ADD COLUMN `renter_identifier` varchar(120) COLLATE utf8mb4_unicode_520_ci AFTER `renter_address`;

ALTER TABLE ezydelivery_shop_vehicles
ADD COLUMN `from_border_gate_id` bigint unsigned NOT NULL DEFAULT 0 AFTER `renter_identifier`;

ALTER TABLE ezydelivery_shop_vehicles
ADD COLUMN `to_border_gate_id` bigint unsigned NOT NULL DEFAULT 0 AFTER `from_border_gate_id`;

ALTER TABLE ezydelivery_shop_vehicles
MODIFY COLUMN `vehicle_type` varchar(120) COLLATE utf8mb4_unicode_520_ci NOT NULL;

ALTER TABLE ezydelivery_shop_vehicles
ADD COLUMN `cargo_type` varchar(120) COLLATE utf8mb4_unicode_520_ci AFTER `vehicle_type`;

ALTER TABLE ezydelivery_shop_vehicles
MODIFY COLUMN `load_capacity_in_kg` bigint unsigned NOT NULL DEFAULT 0;

ALTER TABLE ezydelivery_shop_vehicles
MODIFY COLUMN `inspection_expiry_months` bigint unsigned NOT NULL DEFAULT 0;
