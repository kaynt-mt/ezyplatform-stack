# Deep integration — EzyLogin + EzyAccount (identity)

How to reuse and extend the identity layer when building your own plugin. This
covers **both directions**: integrating *into* your plugin (inward) and extending/
customizing the plugins themselves (outward). Distilled from the marketplace docs
cross-checked against the JAR-level evidence in the stack. **2026-12-11 correction:** the current deep-dives are [ezylogin 0.4.9](../../research/ezylogin-deep-dive-2026-12-10.md) and [ezyaccount 0.2.4](../../research/ezyaccount-deep-dive-2026-12-11.md). Where this older integration guide conflicts with those evidence reports, the deep-dives control.

> Verify signatures on your pinned runtime — the docs are point-in-time and the
> marketplace does not guarantee API stability for internals.

---

## Part 1 — EzyLogin: who is the user?

### What it gives you

The complete authentication lifecycle: registration + email activation, login by
username/email/phone + password, password reset, social login (Google/Facebook/
generic OAuth2), SSO as **both provider and consumer**, 2FA (TOTP + email), CLI/
agent login (OAuth2 + PKCE), concurrent-session policies, per-session revocation.
Everything configurable from admin UI without code.

### Depend on it

```
dependencies=ezylogin
```
(`ezymail` + `ezyarticle` are transitive — do not redeclare them.)

### Reuse it in your plugin (inward)

**The single most important fact:** CLI-login tokens, browser-login tokens, social
login, and SSO all resolve to the **same standard access token**. When your API is
`@Authenticated`, it doesn't matter how the user authenticated — you just get
`@UserId`:

```java
@Api
@Authenticated
@Controller("/api/v1")
public class ApiMyController {
    @DoPost("/action")
    public ResponseEntity doAction(@UserId long userId, ...) { ... }
}
```

**Protect web pages** by extending the authentication interceptor:

```java
@Interceptor
public class AuthenticationInterceptor extends WebAuthenticationInterceptor {
    @Override
    protected Set<String> getCanBeUseUserIdUris() {
        return Sets.newHashSet("/", "/public-page");
    }
}
```

**Read configuration** — inject `EzyLoginSettingService` (or core `SettingService`
with keys like `ezylogin_allow_user_cli_login`).

**Access OAuth/session data** — injectable repositories include
`Oauth20ClientIdRedirectUriRepository`; entities `Oauth20User`,
`Oauth20UserAccessToken`, `Oauth20UserRefreshToken`, `UserSession` are in the SDK.

**Key rules:**
- Admin cookies do **not** authenticate web routes (and vice versa) — two separate
  identity systems. `@UserId` = web member, `@AdminId` = admin.
- `@EzyFeature` is a permission flag, **not** resource ownership — you still
  authorize your business data.
- Web does not require login by default — you must add the interceptor.

### Extend/customize it (outward)

1. **Login/register/2FA/forgot-password UI** — override the page fragments. The CLI
   approval screen fragment is `cli_approval_screen` (section `content`). Templates
   include `ezylogin/login.html`, `register.html`, `forgot-password.html`,
   `activation.html`, `cli-consent.html`, `oauth20-approval.html`.
2. **Custom OAuth2 providers** — the "other OAuth2.0" admin settings screen adds any
   provider (authorization/token endpoints, credentials, icon) with **no code**.
3. **Lifecycle event handlers** — hook `WebCreateAnonymousUserEventHandler`,
   `WebSetUserAccessTokenCookiesEventHandler`, `WebEzyLoginExceptionHandler`; register
   additional handlers via `EventHandlerManager`.
4. **View decoration** — extend `WebViewDecorator` to inject per-user data into views.

### Mechanisms you should understand

> **2026-12-11 security correction:** treat this subsection as protocol-shape evidence, not proof that the browser OIDC implementation is production-safe. The ezylogin 0.4.9 deep-dive runtime-proves persistent/replayable plaintext browser authorization codes, plaintext access/refresh tokens, missing PKCE, non-rotating refresh tokens and broken PAR. Read [the ezylogin deep-dive](../../research/ezylogin-deep-dive-2026-12-10.md) before relying on the security properties described below.

**OAuth 2.0 (authorization):** Authorization Code flow only (`authorization_code` +
`refresh_token` grants). `/oauth2/auth` → consent → code → `/v1/oauth2/token` →
Bearer access token → `/v1/oauth2/user`. Strict validation: active client, verified
secret, pre-registered redirect_uri, scope bounded by client grant.

**SSO (OIDC on top of OAuth2):** adds `id_token` (RS256 JWT with `iss`, `sub`, `aud`,
`iat`, `exp`, `nonce`, `sid`), discovery at `.well-known/openid-configuration`, JWKS,
userinfo, introspection, revocation, PAR, and end-session logout. `sub` is a per-
user-client SSO id, **not** the raw user id.

**CLI login (for tools/agents):** Authorization Code + **PKCE S256** + loopback
redirect (RFC 8252/7636), like GitHub/Google CLIs. No pre-registered client — the
one-time `code_verifier` is the credential. Loopback-only (`127.0.0.1`/`localhost`/
`[::1]`), S256-only, single-use 2-minute codes (SHA-256 stored), token type is the
standard access token. Feature-flagged **off by default**
(`ezylogin_allow_user_cli_login`, `ezylogin_allow_admin_cli_login`). No refresh token.

### Gotchas

- **No browser routes for `GET /login`/`GET /register`** — the theme must render
  them (templates/fragments are building blocks around the JSON APIs).
- Authorization Code only — no implicit/client-credentials/password grant.
- Admin ≠ web identity; CLI admin tokens only work for admin APIs.
- JWT key rotation invalidates all issued ID tokens.
- Concurrent-session limits apply at login time, not retroactively.
- ezymail must run before ezylogin activates (transitive dependency).

### Version notes

Latest analyzed **0.4.9** — see [the runtime/artifact deep-dive](../../research/ezylogin-deep-dive-2026-12-10.md) for current security boundaries. The older 0.4.8 note (Thymeleaf compatibility) is historical context, not the current verification baseline.

---

## Part 2 — EzyAccount: what can the user see and do?

### Corrected stock reality (2026-12-11)

EzyAccount 0.2.4 is useful, but **not as the immediately live account-area UI
this guide previously described**. Runtime evidence shows:

- its own `/account`, `/account/edit`, `/account/inbox`, `/account/members` and
  inbox-letter HTML pages are **not mounted** in stock because `AccountController`
  lacks `@Controller`; template paths also mismatch the shipped
  `templates/ezyaccount/*` resources;
- its JSON APIs are live and much broader than the six ezyaccount-prefixed routes:
  annotated subclasses activate core account/password/avatar, media, letter and
  notification endpoints under `/api/v1`;
- member management is **stock-nonfunctional** because the in-memory member-role
  registry is empty unless custom integrator code registers role names;
- member rows do **not** automatically authorize resources. The permission
  evaluator is an SPI and no ezyaccount controller calls it;
- sparse profile/settings writes are destructive; never use partial PUT bodies;
- with ezycrm installed, profile reads/writes become a CRM integration boundary:
  arbitrary caller-selected metadata keys can be returned for the authenticated
  user, and updates create/update CRM customer plus credential-bearing history
  rows.

Read [the ezyaccount deep-dive](../../research/ezyaccount-deep-dive-2026-12-11.md)
before relying on any behavior in this section.

### What it usefully gives you in stock

- Authenticated self-account JSON at `GET /ezyaccount/api/v1/account` and combined
  profile update at `PUT /ezyaccount/api/v1/account/update` (send complete objects).
- Activation of core self-service account, media, inbox/letter and notification
  APIs. Runtime positive controls include password-change token invalidation,
  avatar/cover ownership checks, owner-scoped media operations in tested controls,
  and recipient-scoped letter/notification reads.
- Admin-configured profile field visibility data — but the stock HTML profile UI
  that consumes those settings is dormant until fixed/activated.
- An orphaned `two-factor.html` template wired to real ezylogin endpoints, usable
  only if your theme/integration deliberately includes it.

### Depend on it

```
dependencies=ezyaccount
```

Module metadata declares only `ezyarticle`. Ecommerce geography, ezycrm customer
data and ezylogin two-factor behavior are optional event/template integrations,
not hard bytecode dependencies.

### Reuse it (inward)

- Treat the JSON account/profile endpoints as the stable surface, not the dormant
  HTML shell.
- Use `GET /api/v1/media/settings` for media configuration if your UI needs it.
- If you need multi-user accounts, you must provide the missing integration:
  register member role names, enforce `WebAccountMemberPermissionControllerService`
  or your own authorization at every resource boundary, and rehearse grant/revoke
  semantics. Artifact evidence shows a latent trap in the stock add path: once a
  registry exists it grants all registered `ezy_users` role names globally, not
  just selected roles, and removal does not revoke those globals.
- If you write activity rows, treat `parameters` as sensitive plaintext: the helper
  serializes full request parameters into `mediumtext` with no redaction/retention
  worker.

### Extend/customize it (outward)

1. **Fix/mount the HTML shell deliberately** — subclass or replace the controller,
  reconcile `account/*` vs `templates/ezyaccount/*`, and then rehearse inbox raw
  HTML (`th:utext`), notification deep links, entity URL schemes and cookie flags.
2. **Replace UI sections through page fragments only after the shell is live.**
  Fragment registration covers profile/profile-edit/inbox/media/notification-style
  fragments; `account_members` is not registered and the controller is dormant in
  stock.
3. **Add profile validation/post-processing** through the documented event names
  `ezyaccount_validate_user_update` and `ezyaccount_update_user`. Remember that the
  flow is not transactional across core user, user-meta and downstream event writes.
4. **Do not use phone verification as proof.** The stock flow is a self-asserted
  cookie comparison, belongs to the dormant HTML shell, and does not protect the
  JSON API.

### Gotchas

- Very thin admin API surface: settings PUT only; no machine-readable settings GET.
- All account APIs need auth — `/ezyaccount/api/v1/account` is 401 without login.
- Public `dateOfBirth` persists under the misspelled user-meta key `dateOfBird`.
- Company email/phone formats are not server-validated; active HTML description is
  stored raw although the stock profile template escapes it.
- The settings/profile PUTs are not merge-safe patches. Send complete objects.
- The ezycrm integration is security/privacy-sensitive: arbitrary self meta reads
  and CRM history side effects are runtime-confirmed.

### Version notes

Latest analyzed **0.2.4** (2026-11-07 artifact line): Arabic/css/notification
resource maintenance; normalized Java class bytes are unchanged across 0.2.1→0.2.4.
0.2.3 added the orphaned two-factor template; 0.2.1 introduced member schema/UI.

---

## The shared boundary — how they fit together

```
EzyLogin  = who are you?   (auth, sessions, tokens, OAuth/SSO, 2FA verify)
EzyAccount = authenticated self-service composition (profile JSON, media/inbox/notification APIs; member/UI SPIs are incomplete)
```

Standard pairing for any member-facing site: `dependencies=ezylogin,ezyaccount`.

**Profile-update extension flow:**
```
User submits profile form (EzyAccount)
  → PUT /ezyaccount/api/v1/account/update
    → EzyAccountValidateUserUpdateEventHandler (validation)
    → [your handler can add rules here]
    → profile saved
    → [your handler can post-process here]
```

**2FA flow crosses both:** ezyaccount ships only an orphaned setup template; EzyLogin
provides the real endpoints plus `/2fa` verification during login/lockout logic. A theme must deliberately include the ezyaccount template for setup UI.
