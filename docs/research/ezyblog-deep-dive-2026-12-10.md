# Ezyblog 0.1.1 deep dive — artifact, runtime, security/privacy and integration boundary

Date: 2026-12-10  
Status: INTEGRATED-PARENT-EVIDENCE — independent artifact/runtime lanes were launched but suspended for quota before producing final reports; all decisive claims below are parent artifact inspection plus parent isolated-runtime evidence, explicitly not independent cross-checks
Scope: free `ezyblog` theme 0.1.1, compared with 0.1.0, on EzyPlatform core 1.6.3 and the runtime-pinned `ezyarticle` 1.5.8 dependency. This is engineering evidence review, not legal, privacy-certification or secure-deployment advice.

## 1. Executive verdict

Ezyblog is a thin theme activation layer over EzyArticle rather than an independent blog application. Its 13 Java classes are mostly empty concrete subclasses that make inherited EzyArticle web/API controllers scannable; most behavior, validation, persistence, comment execution and management-preview separation are inherited from EzyArticle/core. Ezyblog's own decisive risk is therefore not new server logic — it is how its templates render inherited data.

The highest-confidence findings are:

| Severity | Finding | Evidence class |
|---|---|---|
| Critical/high trust boundary | Published post/page HTML is emitted through `th:utext`; benign script fixtures executed in the browser for both posts and pages. Exact `JAVASCRIPT` and `THYMELEAF` post/page fixtures were rendered/executed server-side by inherited EzyArticle decoration and appeared as output `43`. | runtime-confirmed + artifact-confirmed |
| Critical when comments are enabled | When comments are deliberately enabled and anonymous commenting allowed, anonymous commenters control comment `contentType`. Raw DB source `40+3` became `43` in public responses for exact `JAVASCRIPT` and `THYMELEAF`; `MOZILLA_RHINO_JAVASCRIPT` remained literal. | runtime-confirmed conditional inherited defect |
| High | Ezyblog comment rendering is exploitable stored DOM XSS in the enabled-comment configuration. A benign quoted `img/onerror` in comment content and a benign unquoted `img/onerror` in guest `authorName` both executed after `/api/v1/posts/{id}/comments` data was concatenated into `.html()`. | runtime-confirmed theme-specific defect |
| High | Ezyblog footer recent-post/recent-comment rendering is exploitable stored DOM XSS for persisted active HTML. A post title containing a benign `img/onerror` executed through `#recentPostList` even though the server-rendered main post card escaped the same title; the guest comment author marker also executed through `#recentCommentList`. | runtime-confirmed theme-specific defect |
| High | Ezyblog page-menu rendering makes persisted `javascript:` custom links active browser execution. Runtime menu item stored `customLink=javascript:window.__EZB_MENU_LINK=1`; the rendered anchor retained that exact href and a real browser click set the marker. Programmatic `.click()` did not execute it, so the decisive evidence is the real click. | runtime-confirmed theme-specific exploit chain |
| High | Menu item `linkText` has no meaningful inherited validation and is concatenated into `innerHTML`; the benign `img/onerror` link text executed during page-menu rendering. | runtime-confirmed theme-specific defect |
| Medium | Unknown single-segment web paths render a Not found page with HTTP 200, not 404. `/definitely-not-ezb` returned 200 with `<title>Not found</title>` and a visible 404 panel. | runtime-confirmed error-semantics defect |
| Medium | Footer search concatenates the keyword without `encodeURIComponent` while navbar search encodes it. Runtime input `a&b=<x>` navigated to `/search?keyword=a&b=%3Cx%3E`, splitting the query. This is a search/query-construction defect, not proof of reflected XSS. | runtime-confirmed functional defect |
| Medium | Guest comment author name/email/url are stored in browser `localStorage` when the save checkbox is checked. The theme collects `authorUrl` even though stock rendering does not visibly use it. | artifact-confirmed privacy/data-minimization concern |
| Medium | External CSS/JS/fonts load from cdnjs/jsdelivr/Google Fonts without visible SRI; jQuery 3.4.1, Bootstrap bundle 5.1.3, Moment 2.29.4 and Font Awesome 5.15.4 are aged dependencies. No CVE claim was independently verified. | artifact-confirmed supply-chain/availability boundary |
| Medium/low | Public cards/API expose the admin author's UUID-like identifier as the visible author label when `displayName` is null. Runtime home/search cards displayed a 64-character UUID-like value under “Posted by”. | runtime-observed privacy/UX concern |
| Low | Marketplace copy claiming deep EzySupport/EzyMail/EzyChat integration is not artifact-backed: zero references to those plugin names exist in the 0.1.1 jar/resources. | artifact-negative correction |

Positive controls matter as much as the defects:

- theme activation on core 1.6.3 + ezyarticle 1.5.8 succeeded; `/`, `/posts`, published post details and published page details all rendered HTTP 200;
- unauthenticated `/posts/{slug}/preview` and `/pages/{slug}/preview` redirected to SSO/login with 302 rather than rendering publicly;
- server-rendered main post cards escaped the malicious-looking post title even though the client-side recent-post footer did not;
- exact `MOZILLA_RHINO_JAVASCRIPT` comment content did **not** execute in the tested decorated-comment path;
- raw `${post.slug}`/`${post.title}` strings in view-source are intentional JavaScript template literals inside footer scripts, not unresolved Thymeleaf markers. The populated DOM contained real post titles/links.

## 2. Exact release delta 0.1.0 → 0.1.1

Artifact hashes:

| Artifact | SHA-256 | Size |
|---|---|---:|
| `ezyblog-0.1.0.zip` | `f1f6507fed70119feb053475583937e4721d0fe1a33132103e1de8b2d7096d53` | 1,095,051 |
| `ezyblog-0.1.1.zip` | `013628fd9a8514e7f4527e7975b16a2f9e9a1cfd97fb783a0eb9f28a6eca7ff4` | 1,095,078 |

The release is narrow:

1. `dependencies.xml` pins `ezyarticle.version` 1.5.5 → 1.5.8 and `ezyblog.version` 0.1.0 → 0.1.1.
2. Vietnamese `recent_posts` changes from `Đăng gần đây` to `Bài viết gần đây` (escaped unicode in properties files).
3. `fragments/header.html` moves the language-switch value from inline interpolated JavaScript into `th:data-web-language-code` plus `this.dataset.webLanguageCode`.
4. All 13 class SHA-256 values are identical across 0.1.0 and 0.1.1; only Maven metadata changed inside the jar.
5. There are no SQL files and no database-migration change owned by ezyblog.

Do not describe 0.1.1 as a broad security fix. It is a dependency-alignment plus narrow template-hardening release. The dangerous comment/recent/menu rendering paths below are still present in 0.1.1.

## 3. Architecture and inherited route activation

The theme jar contains exactly 13 top-level classes:

- concrete API subclasses: `EzyBlogApiPostController`, `EzyBlogApiCommentController`;
- concrete view subclasses: home, posts, pages, search, error and management-preview controllers;
- `EzyBlogPageFragmentConfig`;
- `WebEzyBlogThemeViewDecorator`, whose only meaningful override is `includeWebLanguages() == true`;
- empty global error/exception subclasses.

The concrete classes activate inherited EzyArticle surfaces rather than implementing independent blog behavior. Parent artifact spot-check route inventory:

| Surface | Inherited route |
|---|---|
| public views | `GET /`, `/posts`, `/posts/{slug}`, `/search`, `/{slug}` |
| management previews | `/posts/{slug}/preview`, `/pages/{slug}/preview` |
| API | `GET /api/v1/posts/recent`, `GET /api/v1/posts`, `GET /api/v1/posts/{slug}`, `GET /api/v1/posts/{postId}/content`, `GET /api/v1/posts/{postId}/meta/{metaKey}` |
| comments API | `POST /api/v1/posts/{postId}/comments/add`, `GET /api/v1/posts/{postId}/comments`, `GET /api/v1/posts/{postId}/comment-pagination`, comment content/update/delete variants, `GET /api/v1/comments/recent` |

`EzyBlogPageFragmentConfig` registers fragment slots for `common`, `home`, `posts`, `post_details` and `page_details`. It does **not** register `post_search` even though inherited search rendering requests that fragment type. Exact fallback behavior is not fully resolved; treat search-page customization as an open integration gap rather than a proven failure.

## 4. Runtime matrix and evidence

Runtime environment: isolated disposable compose project, core 1.6.3, ezyarticle 1.5.8, ezyblog 0.1.1 active. Ezyblog 0.1.1 declares dependency on ezyarticle 1.5.8; this lane did not claim behavior on ezyarticle 1.5.9. Comments were deliberately enabled and anonymous commenting deliberately allowed only inside the disposable fixture. Generated sandbox credentials were stored outside git and are not reproduced.

| Probe | Exact runtime result | Interpretation |
|---|---|---|
| `GET /` | 200, `<title>Home</title>` | theme activation positive control |
| `GET /posts` | 200 | posts-list positive control |
| published HTML post `/posts/ezb-post-html-script` | 200; script marker executed in browser (`window.__EZB_POST_SCRIPT`) | raw post HTML active in browser |
| published HTML page `/ezb-page-html-script` | 200; script marker executed (`window.__EZB_PAGE_SCRIPT`) | raw page HTML active in browser |
| post/page exact `JAVASCRIPT` `40+3` | browser HTML and API detail contain `43`, not `40+3` | inherited server-side execution reaches ezyblog output |
| post/page exact `THYMELEAF` arithmetic source | output `43` | inherited server-side template rendering reaches ezyblog output |
| anonymous comment exact `JAVASCRIPT` | DB source `40+3`; public response `43` | commenter-controlled server-side execution in enabled-comment config |
| anonymous comment exact `THYMELEAF` | DB template source; public response `43` in this fixture shape | commenter-controlled server-side rendering in enabled-comment config |
| anonymous comment `MOZILLA_RHINO_JAVASCRIPT` | public response literal `40+3` | negative control: Rhino-labelled type does not execute here |
| guest comment HTML content | benign `img/onerror` persisted and executed in DOM | stored DOM XSS in comment rendering |
| guest comment `authorName` | length/blank-only validation chain; benign `img/onerror` persisted and executed in DOM | stored DOM XSS through author display fallback |
| post title active HTML | server-rendered main card escaped it; footer `#recentPostList` inserted raw node and executed marker | sink-specific DOM XSS, not universal server-side failure |
| recent comment `authorName` | raw node inserted into `#recentCommentList`; marker executed | stored DOM XSS on every page using footer recent comments |
| menu item `linkText` active HTML | raw node inserted into `#menuList`; marker executed | menu-management stored XSS precondition confirmed |
| menu item `customLink=javascript:...` | accepted/persisted, rendered verbatim as anchor href, executed after real browser click | ezyblog portion of custom-link exploitability resolved |
| unauthenticated management previews | both 302 to SSO/login, no rendered content | inherited management-preview boundary positive control |
| unknown single-segment path | HTTP 200 with Not found/404 page body | wrong error status semantics |
| footer search input `a&b=<x>` | `/search?keyword=a&b=%3Cx%3E` | missing query encoding splits parameters |
| navbar search artifact | uses `encodeURIComponent(keyword)` | positive comparison control |
| `${post.slug}`/`${post.title}` in source | present only inside JavaScript template literals; recent-post DOM populated with real values | prior “unresolved Thymeleaf marker” concern corrected |

## 5. Browser rendering/XSS mechanism

### Server-rendered post/page content

`posts/details.html` emits content as:

```html
<div class="post-content" dir="auto" th:utext="${post.content}"></div>
```

`pages/details.html` similarly uses `th:utext` for page content. Because EzyArticle has already decorated/executed exact `JAVASCRIPT`/`THYMELEAF` content types before the theme receives the model, ezyblog does not add a second execution primitive; it faithfully exposes the inherited high-trust content boundary. Operators must treat post/page publishing and contentType control as trusted-code-adjacent.

### Client-side comment insertion

`fragments/comments.html` builds strings such as:

```js
<a class="mb-1">${comment.authorUser?.displayName || ''}</a>
...
<p class="small mb-0 mt-4">
    ${comment.content}
</p>
```

and inserts them using `$('#commentList').html(...)`. No output encoding is visible. Runtime DOM contained raw `img onerror` nodes in both positions and both markers executed.

The inherited validator validates comment content only as structurally balanced HTML; it is not an XSS sanitizer. Guest `authorName` receives blank/length validation, not HTML validation. The response decorator falls back to guest `authorName` as `authorUser.displayName`, making the stored browser exploit chain end-to-end when anonymous commenting is enabled.

### Footer recent posts/comments

`fragments/footer.html` builds and inserts:

```js
<a href="/posts/${post.slug}">${post.title}</a>
...
<i href="#">${comment.authorName || ''}</i>
...
<a href="/posts/${comment.post?.slug || ''}">
    ${comment.post?.title || 'Unknown'}
</a>
```

Runtime confirms these are active DOM-XSS sinks. The same malicious-looking post title was escaped in the main server-rendered card but executed after asynchronous footer rendering. This distinction matters: operators cannot rely on the initial HTML looking escaped; the XSS appears after the API-driven footer loads.

### Page menus and `javascript:` custom links

`pages/details.html` renders menu items through `menuList.innerHTML` and:

```js
<a href="${item.customLink}" class="text">${item.linkText}</a>
```

Inherited menu validation only requires menu name and uses URI-syntax validation for custom links. Runtime exact evidence:

1. `javascript:alert(1)` and `javascript:window.__EZB_MENU_LINK=1` were accepted by `/ezyarticle/api/v1/custom-links/add` with 204.
2. A menu item using link id 10 persisted `customLink=javascript:window.__EZB_MENU_LINK=1` and raw active `linkText`.
3. Browser rendering produced `<a href="javascript:window.__EZB_MENU_LINK=1">` and executed the `linkText` image error marker during render.
4. A real browser click on the rendered anchor set `window.__EZB_MENU_LINK=1`.

This resolves the ezyblog portion of the broader custom-link open question. It does **not** prove the same sink in freestyle, consulting or other themes.

One important probe correction: a longer JavaScript URL containing literal quote characters was initially rejected as `customLinkUrl: invalid` in one payload shape, while unquoted accepted values were persisted. The validation is inconsistent/URI-syntax-dependent, not a scheme allowlist. Do not use the first rejection as evidence of protection.

## 6. Comments, privacy and local browser storage

Ezyblog exposes guest fields `authorName`, `authorEmail` and `authorUrl`. When “save” is checked it writes all three plus `commentSaveAuthor` to `localStorage`. This is convenient but means shared-browser guest identity data persists until cleared. `authorUrl` is collected and persisted although the stock ezyblog comment renderer does not visibly render it; that is a data-minimization concern rather than a confirmed breach.

The severe comment results require explicit operator configuration. In a fresh install comments are disabled and authentication is required by inherited EzyArticle defaults. Do not describe anonymous comment execution/XSS as default exploitable. Do describe it as a direct consequence of enabling anonymous comments without adding a sanitization/authentication layer.

Comment author avatar rendering uses `/images/avatar-placeholder.png` for all users instead of actual `authorAvatar`. That is a functional/privacy design simplification, not a confirmed vulnerability.

## 7. Search, navigation and error behavior

The navbar search uses `encodeURIComponent(keyword)`; footer search does not. Runtime confirmed query splitting for `&`. This can silently drop or alter the intended keyword and create inconsistent behavior between two visually similar search boxes. No reflected XSS claim is made from this evidence alone.

Unknown single-segment paths return a Not found page with HTTP 200. This can confuse crawlers, uptime checks and operators because a missing page appears successful at transport level. Exact cause is inherited theme/error-controller behavior; no destructive impact is claimed.

The inherited `/search` surface rendered results in runtime, but ezyblog does not register a `post_search` fragment slot. Whether this is intentional fallback or a customization gap remains unresolved.

## 8. Supply-chain, availability and third-party privacy boundary

`page.html` loads these external dependencies without visible subresource integrity:

- cdnjs Font Awesome 5.15.4 CSS;
- Google Fonts Lora/Open Sans;
- cdnjs jQuery 3.4.1;
- jsdelivr Bootstrap bundle 5.1.3;
- cdnjs Moment.js 2.29.4.

Consequences are artifact-level until separately verified: third-party availability can break rendering/behavior, third-party servers observe visitor requests, and CDN compromise would serve active JS/CSS without SRI protection. No specific CVE or exploit is claimed from version age alone.

## 9. Data, migration and upgrade boundary

Ezyblog owns zero SQL files and zero plugin-specific tables. Runtime information_schema confirmed zero `ezyblog` tables. Database objects used by posts/pages/comments/menus belong to ezyarticle/core. Therefore:

- ezyblog 0.1.0 → 0.1.1 itself has no migration risk;
- ezyblog upgrades can still be affected by the ezyarticle dependency pin and inherited ezyarticle migration behavior;
- backup/rollback must treat ezyarticle content tables as the real data boundary.

Installer note: the first scripted install attempt raced a stale `.downloading` file after a container CLI failure and required deleting only that transient sandbox artifact before retrying. This is an operational sandbox observation, not a product defect claim.

## 10. Integration boundary and marketing-copy correction

`module.properties` declares only `dependencies=ezyarticle`; `dependencies.xml` pins ezyarticle 1.5.8. There are zero artifact references to EzySupport, EzyMail or EzyChat. Treat marketplace claims of deep integration as marketing copy unless separate artifacts/configuration prove them. Ezyblog does not itself send mail, store support tickets, provide chat, or add independent integration APIs.

The strongest integration dependency is inverse: any plugin/theme writing active titles, comments, menu link text or custom links into EzyArticle can become browser-executable when rendered by ezyblog. Content-import tooling, ecommerce product posts and administrative bulk tools therefore inherit the output-encoding risk even if their own write paths are “correct”.

## 11. Operational guidance

Before using ezyblog outside a disposable sandbox:

1. Treat post/page publishing, menu management and comment moderation as high-privilege operations; do not grant them to low-trust authors merely because they are “content” roles.
2. Do not enable anonymous comments unless comment HTML/contentType is sanitized or proxied through a trusted moderation pipeline. The default disabled/auth-required posture is materially safer.
3. Reject or neutralize active HTML in titles, comment author names/content, menu `linkText` and custom links before rendering; output-encode client-side insertions or replace string concatenation with DOM text nodes.
4. Reject non-http(s) custom-link schemes at write time and again at render time.
5. Pin/self-host frontend assets or add SRI/crossorigin attributes after compatibility testing.
6. Correct the Not found path to return HTTP 404 if SEO/monitoring correctness matters.
7. Align footer search with navbar `encodeURIComponent` behavior.
8. Do not rely on the visual presence of escaped server-rendered titles as proof the async footer is safe.

## 12. Open residual questions

The following remain unresolved and are registered in the open-question registry:

- exact `post_search` fallback/customization behavior;
- whether the public UUID-like author label is intentional product design or a fixable privacy/UX defect across themes;
- exact third-party dependency CVE/upgrade matrix (no independent CVE verification performed here);
- language-switch hardening runtime matrix across multiple configured languages;
- whether raw page-fragment slots execute inherited `JAVASCRIPT`/`THYMELEAF` in ezyblog-specific composition;
- whether other themes share the confirmed ezyblog menu/recent/comment sinks.

## 13. Evidence limitations

The independent artifact and runtime child lanes were launched as required but suspended for quota before final reports. This document therefore does **not** claim independent cross-check completion. Decisive runtime claims were directly observed by the parent in browser/HTTP/DB evidence, and artifact claims were directly inspected from the two marketplace zips. Claims not directly proven are either labeled artifact-only or moved to open questions.
