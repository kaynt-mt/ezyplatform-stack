# ezyblog

Standalone blog theme rendering EzyArticle posts, pages, and comments.

- **Marketplace version on core 1.6.1:** `0.1.1`.
- **Verified modules:** `theme`.
- **Installation:** Passed on core 1.6.1. See the environment and general limitations in the [test report](test-report.md).

> **Core 1.6.3 live correction:** ezyblog controllers inherit the ezyarticle web/API controller surface rather than defining an independent route inventory. With only ezyblog active, `/` returned HTTP 200 and the full sandbox exposed 930 web routes, but the delivered root HTML contained unresolved `${...}` markers such as `${post.slug}` and `${post.title}`; classify those before treating rendering as clean.

## Module map

| Lane / directory | Declared package | Declared runtime dependencies |
|---|---|---|
| `theme` — `web/themes/ezyblog` | `org.youngmonkeys.ezyblog` | [ezyarticle](ezyarticle.md) |

## HTTP, UI, and resources

The paths below come from annotations in the JAR. Mount prefixes and access permissions may differ by lane; the URLs that were actually called are listed in the testing section.

**theme** — No method/URI combinations identified; the theme overrides Web rendering through its controllers and view classes without declaring additional annotated endpoints.

- **theme – Template:** `fragments/comments.html`, `fragments/footer.html`, `fragments/header.html`, `fragments/posts.html`, `index.html`, `page.html`, `pages/details.html` (+2).

- **theme - Resources:** `css/ezyarticle.css`, `css/styles.css`, `css/styles.rtl.css`, `images/home-bg.jpg` (+3).

## Data and migrations

- No occurrence of `CREATE TABLE` was found in the package’s standalone SQL files; this does not mean the module stores no data or does not use the core schema.

## JARs, configuration, and extension points

### theme

- **JARs inspected:** `ezyblog-theme-0.1.1.jar`; 13 top-level classes after deduplicating by package and class name within the lane. The SDK can appear in multiple lanes.
- **Notable packages:** `org.youngmonkeys.ezyblog.theme.controller`, `org.youngmonkeys.ezyblog.theme.controller.api`, `org.youngmonkeys.ezyblog.theme.controller.view` (+2).
- **Controllers, services, and repositories (sample):** `EzyBlogApiCommentController`, `EzyBlogApiPostController`, `EzyBlogErrorController`, `EzyBlogHomeController`, `EzyBlogPageController`, `EzyBlogPageManagementController`, `EzyBlogPostController`, `EzyBlogPostManagementController`, `EzyBlogSearchController`.
- **Configuration and permission classes (sample):** `EzyBlogPageFragmentConfig`.
- **Potential extension points based on class names:** `ArticleWebGlobalErrorHandler`, `ArticleWebGlobalExceptionHandler`.

Classes and resources show that extension points are packaged; they do not establish API stability or confirm that every handler path has run.

## Sandbox observations

Runtime-verified on core **1.6.1** in the isolated QA sandbox: installed cleanly via `install-plugins.py --only ezyblog` (leaving `welcome` active), then activated with `--theme ezyblog`. `GET /` returned 200 (`<title>Home</title>`), and a published EzyArticle smoke post rendered on both `/` and `/posts/qa-smoke-ezyblog-post` over HTTP 200 with zero Thymeleaf 3.1.7 errors. Switching back with `--theme welcome` cleanly restored the default theme.

## Integration notes

This is a theme-only package with no admin or web plugin lane: content management still runs through the [ezyarticle](ezyarticle.md) runtime dependency. Verify rendering with a fixture post on the activated theme before treating a blog surface as proven.

[Back to the plugin index](README.md)
