# EzyPlatform admin APIs for the migration

Call them with the ezylogin-cli skill (`python3 -I <ezylogin>/scripts/ezylogin.py call METHOD PATH --base-url <admin> --json-file body.json`, `upload FILE`), or from the tool with `Authorization: Bearer <token>` read from `~/.ezyplatform/credentials.json` (never print it). Core APIs are `/api/v1/...`; EzyArticle admin APIs are `/ezyarticle/api/v1/...` (without the prefix the admin answers its HTML page with 200). Request field names below come from the request classes; for anything not listed, read the request class in the plugin jar (`unzip -p <jar> <Class>.class | javap`-style decompile, or `ezydev decompile` from ezyplatform-develop) or watch the admin UI's network calls. Never guess field names for writes. To read a class without a decompiler, use the JDK that ships with the install: `<dir>/jdk/Contents/Home/bin/javap -p -cp <jar> <class>` (macOS; `<dir>/jdk/bin/javap` elsewhere).

## Plugins and theme

| Request | Result |
|---|---|
| `GET /api/v1/projects/<name>` | installed `{name, version}`, `404` not installed |
| `GET https://ezyplatform.com/api/v1/released-projects/<name>` | `latestVersion.name`, `price`, `includeModuleTypes` |
| `POST /api/v1/projects/<name>/<version>/install?marketUrl=https://ezyplatform.com` | download and install |
| `GET /api/v1/projects/<name>/module-types` | module types to activate (`["theme","admin-plugin"]` for freestyle) |
| `POST /api/v1/projects/<name>/activate` `{"moduleTypes":[...],"restart":true}` | activate; `403 projectMissingDependencies / projectInactiveDependencies / projectNeedToUpdateDependencies` → handle those first; use `"restart":false` for all but the last |

Names: `ezylogin`, `ezyarticle`, `freestyle`, `ezyseo`, `ezysupport`, `ezymail`, `ecommerce`. Activating a theme replaces the look of the whole site: ask first if the site is live.

## Site

`GET /api/v1/admins/me`, `GET /api/v1/settings/web-url`, `GET /api/v1/settings` (`web_languages`, `web_default_language`), `GET /api/v1/settings/current-server-urls`.

## Media

| Request | Result |
|---|---|
| `GET /api/v1/media/<name>/contains` | `{contains}` |
| `POST /api/v1/media/add?notPublic=false` multipart `file` | the media (`id`, `name`, `originalName`, `url`...); `400 {"fileType":"invalid"}` type not accepted |
| `POST /api/v1/media/<name>/replace-by-name` multipart `file` | replace content |
| public | `<web>/api/v1/media/<name>` (the stored hash name and the original name both serve) |

## Terms (EzyArticle)

| Request | Body / result |
|---|---|
| `GET /ezyarticle/api/v1/terms?...` | list (filters by type, keyword) |
| `POST /ezyarticle/api/v1/terms/add` | `{name, slug, type:"CATEGORY"|"TAG"|..., parentId, featuredImageId, featureImageName, description, displayOrder, status:"ACTIVATED"}` |
| `PUT /ezyarticle/api/v1/terms/{id}` | same body |
| `PUT /ezyarticle/api/v1/terms/{id}/languages/{language}` | `{name, description}` translation |

## Posts and pages (EzyArticle)

| Request | Body / result |
|---|---|
| `GET /ezyarticle/api/v1/post-by-slug/{slug}[?i18n_lang=xx]` | the post, `404` none |
| `POST /ezyarticle/api/v1/posts/save-simply[?publish=true]` | create or update by `slug`: `{slug, title, summary, content, contentType:"HTML"|"THYMELEAF", additionalHead, additionalFoot, pageFragmentPageName, pageFragmentName, postType, featuredImageId, featuredImageName, priority, publishedAt (epoch ms), password, language, status, metadata:{...}, terms:[...]}`. Updating a `PUBLISHED` post without `?publish=true` only stores a revision. |
| `POST /ezyarticle/api/v1/posts/add` | full form: `{title, content, contentType, summary, additionalHead, additionalFoot, pageFragmentPageName, pageFragmentName, featuredImageId, faviconImageId, parentId, menuId, language, termIds:[ids], priority, slug, password, postType, actualAuthorAdminId, actualAuthorUserId, commentStatus:"OPEN"|"CLOSE", status, publishedAt (epoch ms), metadata:{...}}` |
| `PUT /ezyarticle/api/v1/posts/{id}` | same body as add |
| `GET /ezyarticle/api/v1/posts/{id}/web-uri` | public URI of a post |
| `GET /ezyarticle/api/v1/posts/slug-histories` | old slugs that redirect |
| `GET /ezyarticle/api/v1/posts/uri-patterns`, `PUT /ezyarticle/api/v1/posts/uri-patterns/{id}` `{postId, metaValue}` | URI patterns of pages (`uri_pattern` post meta; web restart to apply) |

Use `posts/add` (with `termIds`, author, `commentStatus`, `publishedAt`) for migrated posts, `save-simply` for pages and fragments you write. Check the terms field of `save-simply` (`terms`: slugs or names) by reading back one post before using it in bulk.

## Page fragments

| Request | Result |
|---|---|
| `GET /ezyarticle/api/v1/pages/fragments` | the page names with fragments (`home`, `posts`, `post_details`, `page_details`, `post_search`, `error`, `blog_list`, ...) |
| `GET /ezyarticle/api/v1/pages/{pageName}/fragments/{fragmentName}` | the template and the view variables available to that fragment (`content`, `container`) |

A fragment is saved with `save-simply` as `postType:"FRAGMENT"`, `contentType:"THYMELEAF"`, `pageFragmentPageName`, `pageFragmentName`.

## Menus (EzyArticle)

| Request | Body |
|---|---|
| `GET /ezyarticle/api/v1/menus`, `GET /ezyarticle/api/v1/menus/{id}` | menus with items |
| `POST /ezyarticle/api/v1/menus/add` | `{name, menuType, menuItems:[...]}` (item fields: read `GET /menus/{id}` of a menu made in the admin) |
| `PUT /ezyarticle/api/v1/menus/{id}` | same |
| `PUT /ezyarticle/api/v1/menus/{id}/data` | `{name, displayName, menuType, parentId, displayOrder, status}` |

## Users

`POST /api/v1/users/add` `{username, displayName, email, phone, password, website, address, roleIds, roleNames}`; `GET /api/v1/users?keyword=` to check existing ones. Admins: `POST /api/v1/admins/add` `{username, email, displayName, password, phone, jobTitle, description, website, roleIds}` (create the roles first, e.g. a full admin and an "Editor" role limited to EzyArticle and media). Passwords are random (users reset them); no API keeps a WordPress password hash or creation date: use direct SQL for that, or accept new dates and a password reset.

## Comments

No admin API creates a comment with another author or date. Web API `POST /api/v1/posts/{postId}/comments/add` on the web site: `{content, authorName, authorEmail, authorUrl, parentId}`; without a token it works when **EzyArticle → Settings → must authenticate to comment** is off (error `403 {"postComment":"mustAuthenticate"}` otherwise). See mapping "Comments".
