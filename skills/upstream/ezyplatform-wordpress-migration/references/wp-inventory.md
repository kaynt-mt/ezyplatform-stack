# Inventory queries (read-only)

Replace `wp_` with the real prefix. Run through `mysql --batch` or `pymysql`; write results into `migration/inventory.md` as small tables, never paste raw rows of content into the chat.

```sql
-- versions and settings
SELECT option_name, LEFT(option_value, 300) FROM wp_options WHERE option_name IN
 ('siteurl','home','blogname','blogdescription','db_version','permalink_structure','category_base','tag_base',
  'show_on_front','page_on_front','page_for_posts','posts_per_page','template','stylesheet','WPLANG',
  'timezone_string','gmt_offset','date_format','time_format','site_icon','active_plugins','sidebars_widgets');

-- content per type and status
SELECT post_type, post_status, COUNT(*) FROM wp_posts GROUP BY post_type, post_status ORDER BY 3 DESC;

-- taxonomies
SELECT taxonomy, COUNT(*) terms, SUM(count) uses FROM wp_term_taxonomy GROUP BY taxonomy;
SELECT tt.term_taxonomy_id, t.term_id, t.name, t.slug, tt.parent, tt.count FROM wp_terms t
 JOIN wp_term_taxonomy tt ON tt.term_id = t.term_id WHERE tt.taxonomy = 'category' ORDER BY tt.parent, t.name;
SELECT COUNT(*) FROM wp_term_taxonomy WHERE term_taxonomy_id <> term_id;   -- > 0: never mix the two ids

-- users per role
SELECT meta_value AS caps, COUNT(*) FROM wp_usermeta WHERE meta_key = 'wp_capabilities' GROUP BY meta_value;
SELECT LEFT(user_pass, 4) AS hash_kind, COUNT(*) FROM wp_users GROUP BY 1;          -- $P$B phpass, $wp$ 6.8+, $2y$ bcrypt
SELECT user_email, COUNT(*) FROM wp_users GROUP BY user_email HAVING COUNT(*) > 1;  -- duplicates break the unique key

-- comments
SELECT comment_type, comment_approved, COUNT(*) FROM wp_comments GROUP BY 1, 2;

-- menus and locations
SELECT t.term_id, t.name, t.slug, tt.count FROM wp_terms t JOIN wp_term_taxonomy tt ON tt.term_id = t.term_id
 WHERE tt.taxonomy = 'nav_menu';
SELECT option_value FROM wp_options WHERE option_name = CONCAT('theme_mods_', (SELECT option_value FROM wp_options WHERE option_name = 'stylesheet'));

-- media
SELECT COUNT(*), SUM(post_mime_type LIKE 'image/%'), SUM(post_mime_type = 'image/svg+xml') FROM wp_posts WHERE post_type = 'attachment';
SELECT post_mime_type, COUNT(*) FROM wp_posts WHERE post_type = 'attachment' GROUP BY 1 ORDER BY 2 DESC;

-- editors, builders, SEO, multilingual
SELECT SUM(post_content LIKE '%<!-- wp:%') gutenberg, SUM(post_content NOT LIKE '%<!-- wp:%') classic
 FROM wp_posts WHERE post_type IN ('post','page') AND post_status = 'publish';
SELECT meta_key, COUNT(*) FROM wp_postmeta WHERE meta_key IN
 ('_elementor_data','_fl_builder_data','_wpb_vc_js_status','_et_pb_use_builder','_yoast_wpseo_title',
  '_yoast_wpseo_metadesc','rank_math_title','rank_math_description','_wp_page_template','_thumbnail_id') GROUP BY 1;
SHOW TABLES LIKE 'wp_icl_translations';                                  -- WPML
SELECT COUNT(*) FROM wp_term_taxonomy WHERE taxonomy IN ('language','post_translations');   -- Polylang
SHOW TABLES LIKE 'wp_woocommerce%';                                      -- WooCommerce

-- page templates in use
SELECT meta_value, COUNT(*) FROM wp_postmeta WHERE meta_key = '_wp_page_template' GROUP BY 1;

-- sizes
SELECT table_name, ROUND((data_length + index_length) / 1048576, 1) mb FROM information_schema.tables
 WHERE table_schema = DATABASE() ORDER BY mb DESC LIMIT 15;
```

Shortcodes and blocks are counted in code, not SQL: read published `post_content` in batches and count `\[([a-zA-Z0-9_-]+)` (only names that are real shortcodes: skip `[1]`, `[x]` text) and `<!-- wp:([a-z0-9/-]+)`. Write the top names with counts and one sample post id each.

Active plugins: `active_plugins` is a serialized PHP array; decode it (`phpserialize` or a small parser) and list each plugin with what it does on this site and how much data it holds (its own tables, options, custom post types). Matching them with EzyPlatform market plugins is step 4b (`references/plugin-matching.md`).

Uploads size: `du -sh wp-content/uploads` (or the HTTP download plan) and the number of original files (exclude `-NNNxNNN.` resized copies).
