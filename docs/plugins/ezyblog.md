# ezyblog

Standalone blog theme rendering EzyArticle posts, pages, comments, menus and search. It is not an independent blog application: most behavior is inherited from [ezyarticle](ezyarticle.md) once ezyblog's concrete controller subclasses activate it.

- **Marketplace version:** `0.1.1`.
- **Verified modules:** `theme`.
- **Deep evidence:** [ezyblog deep dive](../research/ezyblog-deep-dive-2026-12-10.md).
- **Runtime matrix:** core 1.6.3 + ezyarticle 1.5.8 + ezyblog 0.1.1 in an isolated disposable sandbox.

> **Security correction:** earlier corpus language treated raw `${post.slug}`/`${post.title}` in view-source as possible unresolved Thymeleaf markers. Runtime evidence refutes that interpretation for ezyblog: they are intentional JavaScript template literals inside footer scripts and the recent-post DOM populates with real values.

## Module map

| Lane / directory | Declared package | Declared runtime dependencies |
|---|---|---|
| `theme` — `web/themes/ezyblog` | `org.youngmonkeys.ezyblog` | [ezyarticle](ezyarticle.md) |

## Runtime-verified high-risk boundaries

1. **Trusted post/page content is active.** Raw HTML script fixtures executed in browser for posts and pages; exact inherited `JAVASCRIPT`/`THYMELEAF` fixtures produced server-side output `43`. Treat publishing/contentType control as trusted-code-adjacent.
2. **Enabled anonymous comments are dangerous.** Commenters control `contentType`; exact `JAVASCRIPT`/`THYMELEAF` arithmetic source persisted raw but returned output `43`. `MOZILLA_RHINO_JAVASCRIPT` stayed literal in the tested path.
3. **Comment DOM XSS is runtime-confirmed** when anonymous comments are enabled: guest comment content and guest `authorName` both execute benign `img/onerror` markers through client-side `.html()` insertion.
4. **Footer recent posts/comments are DOM-XSS sinks.** A persisted active post title executed in `#recentPostList` while the server-rendered main card escaped it; a guest author marker executed in `#recentCommentList`.
5. **Menu custom links are exploitable in ezyblog.** A persisted `javascript:` `customLink` rendered verbatim and executed after a real browser click. Menu `linkText` active HTML also executed during rendering. This resolves the ezyblog portion of the custom-link question, not other themes.
6. **Unknown single-segment paths return HTTP 200** with a Not found/404 page body.
7. **Footer search omits `encodeURIComponent`** unlike navbar search; runtime input containing `&` split the query string.

## Artifact/release facts

`0.1.0 → 0.1.1` is narrow: ezyarticle pin 1.5.5→1.5.8, Vietnamese label change, language-switch data-attribute hardening, Maven metadata. All 13 class hashes are identical. Ezyblog owns zero SQL files/tables and has no artifact references to EzySupport/EzyMail/EzyChat despite marketplace integration copy.

External CDN CSS/JS/fonts load without visible SRI. Guest author name/email/url are stored in browser localStorage when the save checkbox is checked.

## Operational verdict

**Not safe to expose with anonymous comments or low-trust content/menu authors without compensating controls.** It can be acceptable for a small trusted authoring team if publishing/menu management is tightly scoped, comments remain disabled or authenticated+moderated, dangerous custom-link schemes are blocked externally, and operators understand that post/page content is active trusted content rather than sanitized rich text.

[Back to the plugin index](README.md)
