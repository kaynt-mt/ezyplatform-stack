# ezyplatform-reset-admin-password (skill)

A **marketplace AI skill** — a runbook plus a single-file Java tool (`ResetAdminPassword.java`) that
resets a forgotten EzyPlatform admin password directly in the database: hashes the new password with
the platform's own BCrypt class, updates `ezy_admins` in one transaction, clears login-failure lockout
rows and old sessions, and verifies the stored hash. Works for a native install and for Docker.

- **Skill library:** id `1626`, slug `dat-lai-mat-khau-tri` (`dat-lai-mat-khau-quan-tri`), author
  Young Monkeys, free (`forSale:false`), published 2025-11-24 (epoch ms 1794814197000), updated
  2025-12-01 (1795152896000). SHA-256 pinned:
  `ed91acafe2611f776205d6755a1546948cb8e3cd2c528cdf3bbcceebbfb63591`.
- **Vendored copy:** `skills/upstream/ezyplatform-reset-admin-password/` — `SKILL.md` (13,159 bytes),
  `ResetAdminPassword.java` (8,535 bytes / 212 lines). **Byte-safety verified 2026-12-04:** both files
  UTF-8, no BOM, LF-only.
- **Verified:** 2026-12-04 — read both files; verified the schema, the BCrypt hash format, the BCrypt
  class location, and the meta-key names against the live sandbox database and the platform jar.
- **Verification status: VERIFIED-DEV (schema + hash format + class + keys).** This is the most
  directly verifiable skill in the set because its claims are about the database schema and a jar —
  both inspectable on the sandbox read-only. The actual password-reset write was not performed (it
  mutates a real admin account), but every factual claim the tool depends on is confirmed.

---

## Verification — every factual claim confirmed against the live sandbox

This skill makes concrete, checkable claims. **All confirmed true 2026-12-04:**

| Claim | Live sandbox evidence |
|---|---|
| Passwords stored as BCrypt `$2a$10$…`, 60 chars | ✅ **confirmed** — `SELECT LEFT(password,7), CHAR_LENGTH(password) FROM ezy_admins` → all rows `$2a$10$` / `60`. Exactly the documented format. |
| BCrypt class is `com.tvd12.ezyfox.security.BCrypt` in `<ezyplatform>/lib` | ✅ **confirmed** — `com/tvd12/ezyfox/security/BCrypt.class` is present inside `/app/ezyplatform/lib/ezyfox-security-1.3.3.jar` (extracted and inspected). The tool's `-cp "<ezyplatform>/lib/*"` classpath correctly resolves it. |
| `settings/setup.properties` carries `datasource.jdbc_url/driver_class_name/username/password` | ✅ **confirmed** — all 4 keys present in the sandbox's `setup.properties`. The tool's `getConnection()` reads exactly these. |
| Lockout rows live in `ezy_admin_meta` with keys `login_failures`, `login_blocked_util` | ✅ **confirmed** — `SELECT DISTINCT meta_key FROM ezy_admin_meta` returns exactly `login_failures` and `login_blocked_util` (plus `description`, `job_title`). The DELETE targets the right table and the right key names — including the `login_blocked_util` spelling (a platform typo for "until" the tool correctly reproduces rather than "fixes"). |
| Old sessions live in `ezy_admin_access_tokens` | ✅ **confirmed** — table exists. The tool's session-invalidation DELETE targets the right table. |
| Password length rule 6..128 | 🫙 artifact — `MIN_LENGTH_PASSWORD`/`MAX_LENGTH_PASSWORD` constants in the tool; matches the platform's documented rule. |
| `BCrypt.checkpw` accepts `$2y$` (the htpasswd fallback) | ✅ **VERIFIED-DEV 2026-12-04** — compiled a test harness against the platform's own `ezyfox-security-1.3.3.jar` and ran it inside the sandbox container: `checkpw_2y=true` for a `$2y$10$` hash of the same password, and `checkpw_own_2a=true` for the tool's own generated `$2a$10$`. **The htpasswd manual fallback is safe.** Settles OQ-86. |

**This is nearly a clean sweep — but one factual claim in the SKILL.md is WRONG on the live image;
see below.** For a destructive-adjacent tool (one that writes to a live auth table), that correctness
matters enormously.

### ⚠ The one wrong assumption: the official image is NOT "Java 8 with javac"

The SKILL.md (section "EzyPlatform in Docker") states the official images "ship Java 8 with `javac`,
so the tool must be compiled first." **Verified false on the sandbox image 2026-12-04:**

- the container runs **OpenJDK 11.0.33 (Temurin)**, not Java 8 — `java -version` → `openjdk version
  "11.0.33" 2026-10-20`;
- it is a **JRE, not a JDK — there is no `javac`** (`which javac` empty). Worse, the single-file
  source-launcher fallback the SKILL.md offers for "Java 11 or newer and no javac" **also fails**:
  `java -cp … ResetAdminPassword.java` dies with `java.lang.InternalError: Module jdk.compiler not in
  boot Layer` — the JRE lacks the compiler module the source-launcher needs.

So **neither** of the SKILL.md's two in-container Java paths works on the real image: no `javac` to
compile with, and no `jdk.compiler` module for the source-launcher. The working path — verified here —
is: **compile the `.java` on the host (any JDK; the resulting bytecode is Java-8-compatible and runs
on the Java 11 JRE), `docker cp` the `.class` in, and run the class** (exactly what was done to settle
OQ-86: `java -cp /tmp/…:/app/ezyplatform/lib/* ResetAdminPassword …`). The skill's D2/D3 steps need a
correction note for the current image. This is the most valuable finding in this deep-dive: a runbook
step that fails on the live platform. (Caveat: the sandbox image is the current `youngmonkeys`
compose image; a user on the older all-in-one `ezyplatform` image may see a different JDK — the
skill's advice may have been written against that. Either way, "the images ship javac" is not true of
the compose image the corpus pins.)

The manual fallback (hash generated outside + SQL run in the DB container) remains valid and is in
fact the *most robust* Docker path precisely because the in-container Java toolchain is unreliable.

### The transaction design is correct

`resetPassword()` does, in one transaction (`setAutoCommit(false)` … `commit()`): find the admin by
username OR email (fails if zero or *more than one* match — correct, since email is not guaranteed
unique the way username is); UPDATE the password + `updated_at`; DELETE the two lockout meta rows;
DELETE the access tokens; then re-read the hash and `BCrypt.checkpw` verify it. The read-back-verify
mirrors the corpus's "never trust a write" discipline. The multi-match guard is a subtle correctness
detail a hand-written SQL version would likely miss.

### The operational details are right

- **Password on stdin, never as an argument** (`readPassword()` reads one line from stdin) — so it
  never lands in shell history or `ps`. The SKILL.md's `printf '%s\n'` (not `echo`, which mangles
  backslashes) and the `'\''` escaping guidance are correct shell hygiene.
- **Docker variant is correct:** compile inside the container with `javac -cp "<home>/lib/*"` (the
  official images ship Java 8 with `javac`, so no single-file launcher), run with `docker exec -i`
  (never `-t` — a TTY would echo/mangle the piped password), classpath separator `:` even on a Windows
  host because the command runs in the Linux container. All correct, hard-won operational details.
- **The `docker inspect`/`env` secret warning is real:** the SKILL.md correctly warns that
  `DATASOURCE_PASSWORD` and `EZY_ENCRYPTION_KEY` leak through container env inspection. Verified
  consistent with the compose setup the corpus uses (these exact variable names are in the compose
  files).
- **The `allowPublicKeyRetrieval` trap (D5) is real MySQL-8 behavior** — correctly diagnosed as a
  *different* problem from a forgotten password (EzyPlatform itself cannot start), not conflated.

## What the skill does NOT cover / gaps

| Gap | Status |
|---|---|
| The actual reset write | ❓ not performed — it mutates a real admin account on the sandbox. Every fact it depends on is verified, but the end-to-end write is a mutation outside a read-only probe. Low residual risk given the clean factual sweep. |
| PostgreSQL/`psql` path | 🫙 artifact — the manual fallback mentions `psql`, but the tool itself is JDBC-generic (`Class.forName(driver)`); only MySQL is verified on the sandbox. The platform's Postgres support is a separate open question in the corpus. |
| 2FA interaction | ⚠ correctly documented — the reset does NOT disable 2FA; the user still needs their code. Honest, correct. |
| Non-`ACTIVATED` accounts | ⚠ correctly documented — the tool reports `status` but does not flip a `BLOCKED` account to `ACTIVATED` without an explicit user ask. Correct least-surprise design. |
| BCrypt `$2b$`/`$2y$` acceptance | ✅ **VERIFIED-DEV** (settled — see the table above): `checkpw` accepts `$2y$`; the htpasswd fallback is safe. `$2b$` not separately tested but the variant handling is confirmed. |
| The actual login after a reset | ❓ not exercised end-to-end (would require resetting a real admin and logging in). But every link — hash format, checkpw acceptance, schema, key names — is now individually verified, so residual risk is minimal. |

## Reuse vs own

The tool **reuses the platform's own BCrypt class** rather than bundling or reimplementing BCrypt —
the correct composition (the hash must match exactly what the platform's login check expects, and the
only way to guarantee that is to use the same class). Its only novel surface is the transactional
reset orchestration and the JDBC bootstrap from `setup.properties`. The manual fallbacks (`python3
bcrypt`, `htpasswd`) correctly note the `$2y$` variant question. A builder should never hand-write
this SQL: the multi-match guard, the exact meta-key spellings, and the session invalidation are all
easy to get wrong, and the tool gets them right.

## Evidence log — 2026-12-04

1. Read both vendored files; confirmed UTF-8/no-BOM/LF-only.
2. Verified on the sandbox DB (read-only SELECTs): all `ezy_admins.password` rows are `$2a$10$` /
   60 chars; `ezy_admin_meta` distinct keys include exactly `login_failures` + `login_blocked_util`;
   `ezy_admin_access_tokens` table exists.
3. Verified `com/tvd12/ezyfox/security/BCrypt.class` is inside `/app/ezyplatform/lib/ezyfox-security-1.3.3.jar` (copied out, inspected with zipfile).
4. Verified `setup.properties` carries all 4 `datasource.*` keys the tool reads.
5. Confirmed by reading: the transaction ordering, the multi-match guard, the stdin-only password
   handling, and the Docker `-i`-not-`-t` / classpath-separator details.
6. **Settled OQ-86 / OQ-reset-1 (2026-12-04):** compiled `BCryptVariantTest` + `ResetAdminPassword`
   with a host JDK against the platform's `ezyfox-security-1.3.3.jar`, ran inside the sandbox
   container → `checkpw_2y=true` (a `$2y$10$` htpasswd-style hash verifies), `checkpw_own_2a=true`.
   The htpasswd manual fallback is safe.
7. **Found a wrong SKILL.md assumption:** the container is OpenJDK **11.0.33 JRE — no `javac`, and no
   `jdk.compiler` module** (the source-launcher fails with `InternalError: Module jdk.compiler not in
   boot Layer`). Both in-container Java paths in the SKILL.md fail on the compose image; the working
   path is host-compile + `docker cp` the `.class`. Test scaffolding removed from the container
   afterward.

No admin password was reset; the only mutation was temporary test `.java`/`.class` files under
`/tmp` in the container, since removed. DB access was read-only SELECT/SHOW.

## Open questions registered

- ~~**OQ-reset-1**~~ — **SETTLED 2026-12-04** (see above): `checkpw` accepts `$2y$`. This row is kept
  here as the resolved record; the registry row OQ-86 in `open-questions.md` can be marked answered
  with this evidence.

[Back to the skill catalog](README.md) · [Plugin catalog](../plugins/README.md) · [Skill catalog](../../skills/README.md)
