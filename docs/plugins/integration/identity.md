# Deep integration — EzyLogin + EzyAccount (identity)

How to reuse and extend the identity layer when building your own plugin. This
covers **both directions**: integrating *into* your plugin (inward) and extending/
customizing the plugins themselves (outward). Distilled from the marketplace docs
cross-checked against the JAR-level evidence in the stack (ezylogin 0.4.8,
ezyaccount 0.2.4 on core 1.6.1).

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

Latest **0.4.8** (2026-11-26): Thymeleaf 3.1.7 compatibility fix. 0.4.7 view
decorator update; 0.4.5 core compat; 0.4.4 NPE fix. **Actively maintained.**

---

## Part 2 — EzyAccount: what can the user see and do?

### What it gives you

Member-facing account: profile view/edit (avatar, cover, password), notification
inbox with read/unread, private message inbox (letters) with pagination, media
library popup, account-member management (roles + activity history), admin-
configurable profile field visibility. VI + EN, Bootstrap 4 + 5.

### Depend on it

```
dependencies=ezyaccount
```
(lighter closure than ezylogin — only needs ezyarticle.)

### Reuse it (inward)

- **Account pages are live immediately** at `/account` — sidebar (My Profile,
  Inbox, Logout) renders automatically; admin controls field visibility from
  `/ezyaccount/settings` with no code.
- **Notifications/letters** — EzyAccount reads core `ezy_letters`/notification
  tables. Push via core `WebNotificationService`/`WebLetterService` and they appear
  in the EzyAccount UI automatically.
- **Media config** — `GET /api/v1/media/settings` exposes the media configuration.
- **Multi-user accounts** — inject `AccountMemberEntityService` +
  `AccountMemberEntityRoleManager` if you need several users managing one account
  (business accounts), with roles and activity history.

### Extend/customize it (outward)

1. **Replace UI sections** — override page fragments for profile, edit-profile,
   inbox, notifications, password change, media selection. This is the documented
   customization path — fragments include `ezyaccount/account-members.html`,
   `common-profile.html`, `edit-password-modal.html`, `inbox-letter.html`,
   `notification.html`, `media-modal.html`.
2. **Add profile validation** — register your own event handler alongside
   `EzyAccountValidateUserUpdateEventHandler` to enforce extra rules or post-process
   profile changes (the documented extension point).
3. **Custom member permissions** — subclass/replace `AccountMemberEntityRoleManager`
   / `WebAccountMemberEntityRoleManager`.

### Gotchas

- Very thin admin surface (just settings) — nearly everything is web-facing.
- No formal API spec — endpoint knowledge comes from JAR annotations, not docs.
- All account APIs need auth — `/ezyaccount/api/v1/account` is 401 without login.
- **2FA setup UI lives here** but the login-time verification page is EzyLogin's
  `/2fa` — you need **both** plugins for the full 2FA flow.
- Account-member features are recent (0.2.1, 2026-10) — API surface may evolve.

### Version notes

Latest **0.2.4** (2026-11-07): core compat. 0.2.3 2FA integration; 0.2.1 **major** —
account members + roles + activity history; 0.2.0 media modal update.

---

## The shared boundary — how they fit together

```
EzyLogin  = who are you?   (auth, sessions, tokens, OAuth/SSO, 2FA verify)
EzyAccount = what can you see/do?  (profile, inbox, notifications, media, members)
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

**2FA flow crosses both:** EzyAccount provides setup UI in `/account`; EzyLogin
provides `/2fa` verification during login + lockout logic. Both must be installed.
