# Ezyblog 0.1.0→0.1.1 parent artifact cross-check — 2026-12-10

Status: PARENT-ONLY due independent lane quota suspension. Artifact facts are direct zip/javap/template inspection; they are not independent verification.

## Decisive artifact facts

- 0.1.0 zip sha256 `f1f6507fed70119feb053475583937e4721d0fe1a33132103e1de8b2d7096d53`, size 1,095,051.
- 0.1.1 zip sha256 `013628fd9a8514e7f4527e7975b16a2f9e9a1cfd97fb783a0eb9f28a6eca7ff4`, size 1,095,078.
- All 13 class SHA-256 values identical between versions; no behavior-bearing bytecode delta.
- Diff is limited to dependency/version metadata, Vietnamese label text, language-switch data-attribute hardening and Maven metadata.
- Zero SQL files; zero plugin-owned migration scripts.
- `module.properties` declares `type=theme`, `dependencies=ezyarticle`; 0.1.1 `dependencies.xml` pins ezyarticle 1.5.8.
- Zero references to `ezymail`, `ezysupport` or `ezychat` in jar/resources.

## Security-relevant template facts

- `posts/details.html` uses `th:utext` for post content.
- `pages/details.html` uses `th:utext` for page content.
- `fragments/comments.html` concatenates `comment.content` and author display fallback into `.html()` output.
- `fragments/footer.html` concatenates post title/slug and recent comment author/post fields into `.html()` output.
- `pages/details.html` concatenates menu `customLink`/`linkText` into `menuList.innerHTML`.
- Footer search omits `encodeURIComponent`; navbar search uses it.
- Guest author name/email/url are written to localStorage when save is checked.
- External CDN CSS/JS/fonts have no visible SRI.

## Exact template-literal correction

Strings like `${post.slug}` and `${post.title}` in delivered HTML are intentional JavaScript template literals inside footer scripts. They are not automatically unresolved Thymeleaf markers; runtime DOM population is required and was performed separately.

## Inherited activation inventory

See the deep-dive route table. The theme classes are mostly empty `@Controller`/`@Api` subclasses. Behavior is inherited from ezyarticle/core, and authorization/validation defects in ezyarticle remain reachable when the theme activates those surfaces.
