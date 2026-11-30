# ezyarticle

Articles, content pages, taxonomy, and publishing.

- **Marketplace version on core 1.6.1:** `1.5.8`.
- **Verified modules:** `admin-plugin`, `web-plugin`, `socket-plugin`.
- **Installation:** Passed on core 1.6.1. See the environment and general limitations in the [test report](test-report.md).

## Module map

| Lane / directory | Declared package | Declared runtime dependencies |
|---|---|---|
| `admin-plugin` — `admin/plugins/ezyarticle` | `org.youngmonkeys.ezyarticle` | Not declared |
| `web-plugin` — `web/plugins/ezyarticle` | `org.youngmonkeys.ezyarticle` | Not declared |
| `socket-plugin` — `socket/plugins/ezyarticle` | `org.youngmonkeys.ezyarticle.socket.plugin` | Not declared |

## HTTP, UI, and resources

The paths below come from annotations in the JAR. Mount prefixes and access permissions may differ by lane; the URLs that were actually called are listed in the testing section.

**admin-plugin** — 166 method/URI combinations identified; representative sample:

| Annotation HTTP | Class |
|---|---|
| `GET /api/v1/posts` | `ApiPostController` |
| `GET /api/v1/post-by-slug/{slug}` | `ApiPostController` |
| `GET /api/v1/post-by-slug/{slug}/terms` | `ApiPostTermController` |
| `GET /api/v1/comments` | `ApiCommentController` |
| `GET /api/v1/menus` | `ApiMenuController` |
| `GET /api/v1/pages/fragments` | `ApiPageFragmentController` |
| `GET /api/v1/personalized-contents` | `ApiPersonalizedContentController` |
| `POST /api/v1/posts/save-simply` | `ApiPostController` |
| `POST /api/v1/posts/add` | `ApiPostController` |
| `POST /api/v1/convert-content` | `ApiContentController` |
| `POST /api/v1/menus/add` | `ApiMenuController` |
| `POST /api/v1/editorjs-json-to-html` | `ApiEditorJsController` |
| `PUT /api/v1/posts/type` | `ApiPostController` |
| `PUT /api/v1/posts/status` | `ApiPostController` |
| `PUT /api/v1/settings` | `ApiEzyArticleSettingController` |
| `PUT /api/v1/posts/publish` | `ApiPostController` |
| `DELETE /api/v1/posts` | `ApiPostController` |
| `DELETE /api/v1/posts/trash` | `ApiPostController` |
| `DELETE /api/v1/comments` | `ApiCommentController` |

**web-plugin** — 47 method/URI combinations identified; representative sample:

| Annotation HTTP | Class |
|---|---|
| `GET /posts` | `ApiPostController` |
| `GET /notification-posts` | `ApiNotificationPostController` |
| `GET /pages/{slug}/preview` | `PageManagementController` |
| `GET /` | `HomeController` |
| `GET /blog` | `ApiBlogController` |
| `GET /news` | `ApiNewsController` |
| `GET /terms` | `ApiTermController` |
| `GET /personalized-feed` | `ApiPersonalizedFeedController` |
| `GET /search` | `SearchController` |
| `POST /posts/{id}/schedule` | `ApiPostScheduleController` |
| `POST /posts/{id}/authenticate` | `ApCommonAuthenticationController` |
| `POST /api/v1/convert-content` | `ApiContentController` |
| `POST /api/v1/editorjs-json-to-html` | `ApiEditorJsController` |
| `POST /posts/{postId}/comments/add` | `ApiCommentController` |
| `DELETE /posts/{id}/schedule` | `ApiPostScheduleController` |
| `DELETE /posts/{postId}/comments/{commentId}` | `ApiCommentController` |

**socket-plugin** — 1 method/URI combination identified; representative sample:

| Annotation HTTP | Class |
|---|---|
| `POST /posts/{id}/authenticate` | `ApCommonAuthenticationController` |

- **admin-plugin – Menus (final keys and paths in menus.properties):** `posts: /post-menus`, `list: /posts`, `create: /posts/create`, `trash: /posts/trash`, `post_details: ~/posts/{id}`, `edit_post: ~/posts/{id}/edit` (+21).

- **admin-plugin – Template:** `ezyarticle/comments/edit.html`, `ezyarticle/comments/list.html`, `ezyarticle/comments/scripts.html`, `ezyarticle/fragments/add-user-author-modal.html`, `ezyarticle/fragments/data-mappings-from.html`, `ezyarticle/fragments/data-mappings-to.html`, `ezyarticle/fragments/data-mappings.html` (+50).

- **admin-plugin – Static resources:** `ezyarticle/css/post-diff.css`, `ezyarticle/css/right-toolbar-comment.css`, `ezyarticle/css/style.css`, `ezyarticle/editorjs/editorjs.js` (+237).

- **web-plugin – Template:** `ezyarticle/comment-preview.html`, `ezyarticle/ezyarticle-template.html`, `ezyarticle/image-modal.html`, `ezyarticle/page-preview.html`, `ezyarticle/personalized-feed.html`, `ezyarticle/post-authentication.html`, `ezyarticle/post-preview.html` (+1).

- **web-plugin – Static resources:** `ezyarticle/css/editorjs.css`, `ezyarticle/css/style.css`, `ezyarticle/editorjs/editorjs.js`, `ezyarticle/editorjs/i18n.js` (+160).

## Data and migrations

- **Table in the DDL packaging (14):** `ezyarticle_comments`, `ezyarticle_menu_items`, `ezyarticle_menus`, `ezyarticle_personalized_contents`, `ezyarticle_personalized_feeds`, `ezyarticle_post_histories`, `ezyarticle_post_medias`, `ezyarticle_post_meta`, `ezyarticle_post_schedules`, `ezyarticle_post_terms`, `ezyarticle_posts`, `ezyarticle_posts_i18n`, `ezyarticle_term_medias`, `ezyarticle_terms`.
- **SQL admin-plugin (43 files):** `resources/scripts/post_schedule.sql`, `resources/scripts/scripts.sql`, `resources/scripts/alter_menu_item_indexes.sql`, `resources/scripts/alter_post_type_status.sql`, `resources/scripts/alter_post_term_index_pagination.sql`, `resources/scripts/alter_post_history.sql` (+37).

## JARs, configuration, and extension points

### admin-plugin

- **JARs inspected:** `ezyarticle-admin-plugin-1.5.8.jar`, `ezyarticle-sdk-1.5.8.jar`; 688 top-level classes after deduplicating by package and class name within the lane. The SDK can appear in multiple lanes.
- **Notable packages:** `org.youngmonkeys.ezyarticle.admin.controller`, `org.youngmonkeys.ezyarticle.admin.service`, `org.youngmonkeys.ezyarticle.sdk.pagination` (+46).
- **Other library JARs:** `jsoup-1.18.3.jar`.
- **Controllers, services, and repositories (sample):** `AbstractPostService`, `AdminApiEzyArticleDataMappingController`, `AdminApiEzyArticleDataMetaController`, `AdminCommentControllerService`, `AdminCommentRepository`, `AdminCommentService`, `AdminCustomLinkService`, `AdminCustomLinkValidator`, `AdminDataMetaControllerService`.
- **Configuration and permission classes (sample):** `AdminEzyArticleMenuPostConfig`, `AdminEzyArticleMessageTemplateConfig`, `AdminEzyArticlePageFragmentConfig`, `AdminEzyArticleSettingPostConfig`, `AdminEzyArticleViewMetadataConfig`, `EzyArticlePageFragmentConfig`.
- **Potential extension points based on class names:** `AdminEzyArticleExceptionHandler`, `AdminGetLogoInQrCodeUrlEzyFunctionEventHandler`, `EzyArticleExceptionHandler`.

### web-plugin

- **JARs inspected:** `ezyarticle-sdk-1.5.8.jar`, `ezyarticle-web-plugin-1.5.8.jar`; 608 top-level classes after deduplicating by package and class name within the lane. The SDK can appear in multiple lanes.
- **Notable packages:** `org.youngmonkeys.ezyarticle.sdk.controller`, `org.youngmonkeys.ezyarticle.sdk.pagination`, `org.youngmonkeys.ezyarticle.web.event` (+42).
- **Other library JARs:** `jsoup-1.18.3.jar`.
- **Controllers, services, and repositories (sample):** `AbstractPostService`, `AnswerControllerService`, `AnswerService`, `AnswerValidator`, `ApCommonAuthenticationController`, `ApiAuthenticationController`, `ApiBlogController`, `ApiCommentController`, `ApiContentController`.
- **Configuration and permission classes (sample):** `EzyArticlePageFragmentConfig`, `WebEzyArticlePageFragmentConfig`, `WebRegisterPageUriPatternHandlersConfig`.
- **Potential extension points based on class names:** `EzyArticleExceptionHandler`, `WebEzyArticleExceptionHandler`, `WebGetActivatedTermBySlugEzyFunctionEventHandler`, `WebGetLatestPublishedPostsByTermIdEzyFunctionEventHandler`, `WebGetPostAuthorsByIdOrSlugEzyFunctionEventHandler` (+24).

### socket-plugin

- **JARs inspected:** `ezyarticle-sdk-1.5.8.jar`, `ezyarticle-socket-plugin-1.5.8.jar`; 361 top-level classes after deduplicating by package and class name within the lane. The SDK can appear in multiple lanes.
- **Notable packages:** `org.youngmonkeys.ezyarticle.sdk.pagination`, `org.youngmonkeys.ezyarticle.sdk.model`, `org.youngmonkeys.ezyarticle.sdk.service` (+23).
- **Other library JARs:** `jsoup-1.18.3.jar`.
- **Controllers, services, and repositories (sample):** `AbstractPostService`, `AnswerControllerService`, `AnswerService`, `AnswerValidator`, `ApCommonAuthenticationController`, `CommentRepository`, `CommentService`, `DefaultPostMetaService`, `ExtractUrlControllerService`.
- **Configuration and permission classes (sample):** `EzyArticlePageFragmentConfig`.
- **Potential extension points based on class names:** `EzyArticleExceptionHandler`, `PluginEntryLoader`.
- **Entry loader:** `org.youngmonkeys.ezyarticle.socket.plugin.PluginEntryLoader`.
- **Controller, handler, event, and request classes (sample):** `CheckPostExistsByIdEventHandler`, `EzyArticleExceptionHandler`, `EzyArticleFunctionEventHandler`, `GetPageFragmentMapEventHandler`, `GetPostByIdEventHandler`, `PostsActionEventHandler` (+2).

Classes and resources show that extension points are packaged; they do not establish API stability or confirm that every handler path has run.

## Sandbox observations

Runtime-verified on core **1.6.1** in the isolated QA sandbox: installed and activated as part of the `meeting` and `ezyblog` QA runs. A post was created through the Admin API `/ezyarticle/api/v1/posts/add`, published, and rendered on the Web over HTTP 200 (including `/posts/qa-smoke-ezyblog-post` under the `ezyblog` theme) with zero Thymeleaf 3.1.7 errors.

**Runtime census 2026-11-30 (full-install extraction):** 656 route lines total across lanes, **135 admin API routes** — the second-largest admin API surface (after ecommerce's 341; ahead of task 119, ezydelivery 115). ezyarticle is not a blog plugin, it is the platform's content operating system: posts with i18n (`posts_i18n` table), scheduling (`post_schedules` + appenders), taxonomy (terms + post_terms), menus, page fragments, personalized feeds, comments with moderation, post-level authentication (protected content), QR-code integration hooks, EditorJS as the authoring surface, jsoup-powered content processing on all three lanes. **14 tables + 43 migration files** — the most-migrated plugin, reflecting its foundational age.

Key structural facts for composers:
- `posts` + `posts_i18n` split — multi-language content is row-based per language, not JSON blobs; translations are first-class.
- `post_histories` — full content versioning exists at the data layer.
- `personalized_contents`/`personalized_feeds` + the `ezyarticle_personalized_shared_feed_refill` appender (one of the few ON by default) — a personalization engine ships in the CMS.
- Event-handler extension points in bulk (`WebGetLatestPublishedPostsByTermId...` ×24+) — themes/plugins inject content query behavior through the platform's function-event mechanism; this is THE canonical example of that pattern.
- Socket lane exists with content event handlers (`CheckPostExistsById`, `GetPostById`, `GetPageFragmentMap`) — content is realtime-accessible to socket-zone consumers (chat bots, AI tools).

See module-loading and TCP port evidence in the [Socket checks](test-report.md#installable-packages-and-http-tests). Socket communication was not verified with a client.

## Integration notes

Consider this module for content pages and documentation. Use a known fixture to check routes and permissions for reading, previews, and media. Do not use CMS articles in place of separate business entities.

[Back to the plugin index](README.md)
