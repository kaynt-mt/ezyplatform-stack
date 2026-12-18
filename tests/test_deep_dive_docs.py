import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"


class DeepDiveDocsTests(unittest.TestCase):
    def read(self, relative):
        return (DOCS / relative).read_text(encoding="utf-8")

    def test_runtime_runbook_is_indexed_and_keeps_evidence_levels(self):
        index = self.read("README.md")
        runbook = self.read("verification/ezyplatform-1.6.3-runtime-runbook.md")
        self.assertIn("verification/ezyplatform-1.6.3-runtime-runbook.md", index)
        for required in [
            "✅ live-verified",
            "🫙 artifact/bytecode verified",
            "Data appender control plane",
            "Web plugin route/artifact matrix",
            "Theme activation and rendering matrix",
            "Rhino/script execution security posture",
        ]:
            with self.subTest(required=required):
                self.assertIn(required, runbook)

    def test_graphql_regression_correction_is_recorded(self):
        graphql = self.read("plugins/graphql.md")
        open_questions = self.read("open-questions.md")
        self.assertIn("web fetcher execution is functional", graphql)
        self.assertIn("get_user_unread_notification_count", graphql)
        row = next(line for line in open_questions.splitlines() if line.startswith("| 100 |"))
        self.assertIn("ANSWERED 2026-12-04", row)
        self.assertIn("web fetcher execution works", row)

    def test_cross_reviewed_plugin_corrections_are_recorded(self):
        expectations = {
            "plugins/ezydelivery.md": ["`0.7.9`", "ViettelPost", "neither `@Controller` nor `IRequestController`"],
            "plugins/wordpress.md": ["not** admin-only", "WebWpMediaController", "/wp-content/uploads"],
            "plugins/ezyiot.md": ["embedded broker implementation", "websocket/TLS"],
            "plugins/accounting.md": ["automation machinery exists", "accounting_aleadger_entry_*", "Mozilla Rhino"],
            "plugins/ezyai.md": ["six provider adapters", "McpAIChatToolProvider"],
            "plugins/meeting.md": ["differently deep", "AdminJitsiDockerManager"],
        }
        for relative, needles in expectations.items():
            text = self.read(relative)
            for needle in needles:
                with self.subTest(relative=relative, needle=needle):
                    self.assertIn(needle, text)

    def test_theme_evidence_is_not_overclaimed_as_clean_rendering(self):
        runbook = self.read("verification/ezyplatform-1.6.3-runtime-runbook.md")
        self.assertIn("not clean render passes", runbook)
        self.assertIn("Deactivate each theme explicitly", runbook)
        for theme in ["welcome", "freestyle", "consulting", "ezyblog", "lucky-wheel"]:
            with self.subTest(theme=theme):
                self.assertIn(theme, runbook)

    def test_round_two_socket_mqtt_tls_and_security_corrections_are_recorded(self):
        runbook = self.read("verification/ezyplatform-1.6.3-runtime-runbook.md")
        open_questions = self.read("open-questions.md")
        hardening = self.read("security-hardening.md")
        for required in [
            "mqtt server started at: 0.0.0.0:1883",
            "QoS0 subscribe/publish round trip",
            "TLS 1.3 handshake",
            "operator-provided JKS",
            "route counting cannot distinguish shallow scanning",
            "real manual JPA transactions",
            "root-shell-equivalent network surface",
        ]:
            with self.subTest(required=required):
                self.assertIn(required, runbook)
        rows = {
            93: "ANSWERED-ARTIFACT 2026-12-04",
            95: "PARTIALLY-REFUTED-ARTIFACT 2026-12-04",
            98: "PARTIALLY-ANSWERED-LIVE 2026-12-04",
            99: "ANSWERED-RUNTIME 2026-12-11",
        }
        for number, status in rows.items():
            row = next(line for line in open_questions.splitlines() if line.startswith(f"| {number} |"))
            with self.subTest(open_question=number):
                self.assertIn(status, row)
        self.assertIn("Encryption keys are mandatory, not optional", hardening)
        self.assertIn("Treat admin MCP as potentially root-shell-equivalent", hardening)

    def test_ecommerce_deep_dive_records_corrected_runtime_verdicts(self):
        index = self.read("README.md")
        deep_dive = self.read("research/ecommerce-deep-dive-2026-12-10.md")
        plugin = self.read("plugins/ecommerce.md")
        open_questions = self.read("open-questions.md")
        self.assertIn("research/ecommerce-deep-dive-2026-12-10.md", index)
        for required in [
            "Runtime verification confirmed end-to-end victim-order access",
            "quantity 3 at unit price 100000",
            "corrected PAID fixture",
            "artifact-refuted** for 1.6.2",
            "unauthenticated processing rather than a 401/403 boundary",
        ]:
            with self.subTest(required=required):
                self.assertIn(required, deep_dive)
        self.assertIn("unsafe for real customers without compensating controls", plugin)
        row = next(line for line in open_questions.splitlines() if line.startswith("| 175 |"))
        self.assertIn("configured delivery-fee enforcement", row)


    def test_ezypayment_deep_dive_records_corrected_runtime_verdicts(self):
        index = self.read("README.md")
        deep_dive = self.read("research/ezypayment-deep-dive-2026-12-10.md")
        plugin = self.read("plugins/ezypayment.md")
        open_questions = self.read("open-questions.md")
        maintenance = self.read("maintenance-playbook.md")
        self.assertIn("research/ezypayment-deep-dive-2026-12-10.md", index)
        for required in [
            "keyed wrong-amount SePay callback",
            "TOMUser2Order8",
            "CUser2Order8",
            "simple whitespace-only exploit hypothesis was runtime-refuted",
            "payment_request_order_id` remained 0",
            "fully explained by the order no longer being WAITING_FOR_PAYMENT",
            "not a proven invariant",
            "Payment provenance gap",
        ]:
            with self.subTest(required=required):
                self.assertIn(required, deep_dive)
        self.assertIn("Memo prefix is decorative", plugin)
        row181 = next(line for line in open_questions.splitlines() if line.startswith("| 181 |"))
        self.assertIn("PARTIALLY-REFUTED-RUNTIME", row181)
        row182 = next(line for line in open_questions.splitlines() if line.startswith("| 182 |"))
        self.assertIn("PARTIALLY-ANSWERED-RUNTIME", row182)
        self.assertIn("not observed to hot-start within ~70 seconds", maintenance)


    def test_ezydelivery_deep_dive_records_corrected_runtime_verdicts(self):
        index = self.read("README.md")
        deep_dive = self.read("research/ezydelivery-deep-dive-2026-12-10.md")
        plugin = self.read("plugins/ezydelivery.md")
        open_questions = self.read("open-questions.md")
        maintenance = self.read("maintenance-playbook.md")
        self.assertIn("research/ezydelivery-deep-dive-2026-12-10.md", index)
        for required in [
            "rewrote the existing row from order id 9 to a fresh order id 10",
            "zero/unset bypasses the cutoff",
            "prefix fallback queries delivery orders directly",
            "existence lookup logs but does not skip",
            "history duplication/regression evidence is inconclusive",
            "missing controller eligibility",
            "shared-secret equality rather than payload signing",
            "account id `0`",
        ]:
            with self.subTest(required=required):
                self.assertIn(required, deep_dive)
        self.assertIn("unsafe for production-like freight/money use", plugin)
        for number in [189, 190, 191, 192, 193, 194, 195]:
            row = next(line for line in open_questions.splitlines() if line.startswith(f"| {number} |"))
            with self.subTest(open_question=number):
                self.assertIn("OPEN", row)
        row21 = next(line for line in open_questions.splitlines() if line.startswith("| 21 |"))
        self.assertIn("missing controller eligibility", row21)
        self.assertIn("zero/unset bypasses the new stale-prefix cutoff", maintenance)


    def test_ezycrm_deep_dive_records_corrected_runtime_verdicts(self):
        index = self.read("README.md")
        deep_dive = self.read("research/ezycrm-deep-dive-2026-12-10.md")
        plugin = self.read("plugins/ezycrm.md")
        open_questions = self.read("open-questions.md")
        maintenance = self.read("maintenance-playbook.md")
        self.assertIn("research/ezycrm-deep-dive-2026-12-10.md", index)
        for required in [
            "history.setPassword(user.getPassword())",
            "history.setActivationKey(user.getActivationKey())",
            "not** proof of API response exposure",
            "`PUT {}` returned 204",
            "BOGUS_TYPE`, `BOGUS_LEAD`, `BOGUS_LIFE` and `BOGUS_STATUS`",
            "mass-role assignment job",
            "Ten concrete operational appenders",
            "83 unique admin method+URI routes",
            "Web event check-in cannot be treated as a working customer flow",
        ]:
            with self.subTest(required=required):
                self.assertIn(required, deep_dive)
        self.assertIn("unsafe for production-like customer/PII use", plugin)
        row52 = next(line for line in open_questions.splitlines() if line.startswith("| 52 |"))
        self.assertIn("PARTIALLY-CORRECTED-RUNTIME", row52)
        for number in range(196, 204):
            row = next(line for line in open_questions.splitlines() if line.startswith(f"| {number} |"))
            with self.subTest(open_question=number):
                self.assertIn("OPEN", row)
        self.assertIn("Treat `ezycrm_customer_histories` as credential-bearing", maintenance)

    def test_omnichannel_deep_dive_records_corrected_runtime_verdicts(self):
        index = self.read("README.md")
        deep_dive = self.read("research/omnichannel-deep-dive-2026-12-10.md")
        plugin = self.read("plugins/omnichannel.md")
        open_questions = self.read("open-questions.md")
        maintenance = self.read("maintenance-playbook.md")
        self.assertIn("research/omnichannel-deep-dive-2026-12-10.md", index)
        for required in [
            "Facebook and TikTok attribution lookup uses the wrong cookie key",
            "first enablement does not backfill historical rows",
            "no response within 8 seconds twice",
            "not integrated as a proven deadlock",
            "measurementId/apiSecret` rather than exact `ga4MeasurementId/ga4ApiSecret",
            "post-id cursor advances in a `finally` block even if every posting path failed",
            "exactly 16 unique admin API method+URI routes",
            "dead packaging weight removal",
        ]:
            with self.subTest(required=required):
                self.assertIn(required, deep_dive)
        self.assertIn("Facebook Pixel and GA4 put credentials in URL query strings", plugin)
        self.assertIn("Rhino removal is dead packaging cleanup", plugin)
        self.assertIn("unsafe for production-like marketing-data export", plugin)
        for number in range(204, 212):
            row = next(line for line in open_questions.splitlines() if line.startswith(f"| {number} |"))
            with self.subTest(open_question=number):
                self.assertIn("OPEN", row)
        self.assertIn("Treat Facebook/GA4 URLs as secret-bearing", maintenance)
        self.assertIn("Do not casually probe the send-user-action stop/restart endpoints", maintenance)


    def test_ezymarketing_deep_dive_records_corrected_runtime_verdicts(self):
        index = self.read("README.md")
        deep_dive = self.read("research/ezymarketing-deep-dive-2026-12-10.md")
        plugin = self.read("plugins/ezymarketing.md")
        open_questions = self.read("open-questions.md")
        maintenance = self.read("maintenance-playbook.md")
        integration = self.read("integration-surfaces.md")
        self.assertIn("research/ezymarketing-deep-dive-2026-12-10.md", index)
        for required in [
            "arbitrary server-side JPQL/SQL-like read channel",
            "createQuery(...).getResultList()",
            "java_script_worflow_handler",
            "not proof of one universal deadlock mechanism",
            "302` with `Location: javascript:alert(1)` verbatim",
            "row whose status is not a valid lifecycle enum value (`BOGUS`) also redirected",
            "85 unique admin API method+URI routes",
            "19 plugin-owned tables / 286 columns",
            "template escaping hardening plus build dependency metadata alignment",
            "does not claim ezymarketing-specific execution was runtime-proven",
        ]:
            with self.subTest(required=required):
                self.assertIn(required, deep_dive)
        self.assertIn("unsafe for production-like marketing automation use", plugin)
        self.assertIn("follow-up enrollment is trigger/event-driven only", integration)
        row19 = next(line for line in open_questions.splitlines() if line.startswith("| 19 |"))
        self.assertIn("SQL/JPQL-like query text, not Rhino", row19)
        for number in range(212, 227):
            row = next(line for line in open_questions.splitlines() if line.startswith(f"| {number} |"))
            with self.subTest(open_question=number):
                self.assertIn("OPEN", row)
        self.assertIn("Treat `campaigns_management` as database-read-equivalent", maintenance)
        self.assertIn("All 18 ezymarketing background processors are default-off", maintenance)


    def test_ezymail_deep_dive_records_corrected_runtime_verdicts(self):
        index = self.read("README.md")
        deep_dive = self.read("research/ezymail-deep-dive-2026-12-10.md")
        plugin = self.read("plugins/ezymail.md")
        open_questions = self.read("open-questions.md")
        maintenance = self.read("maintenance-playbook.md")
        integration = self.read("integration-surfaces.md")
        self.assertIn("research/ezymail-deep-dive-2026-12-10.md", index)
        for required in [
            "30 admin API routes + 12 admin view routes + 5 web API routes + 1 web view route",
            "JAVASCRIPT` benign arithmetic executes",
            "correctly wrapped benign OGNL static calls execute",
            "Sensitive user properties are template-accessible by canary-only proof",
            "render once using the first recipient",
            "Templated multi-recipient sends have no per-person mode",
            "accepted entries are not persisted until dequeued",
            "(unsubscribed_email, for_template_id)",
            "does provide synchronized `changeEncryptionKey(newKey,reEncrypt,reEncryptors)`",
            "do not treat cross-user attachment exposure as proven",
        ]:
            with self.subTest(required=required):
                self.assertIn(required, deep_dive)
        self.assertIn("unsafe for production-like mail use", plugin)
        self.assertIn("server-side code-execution-equivalent", plugin)
        self.assertIn("Templated multi-recipient sends have no per-person mode", plugin)
        self.assertIn("recipient entity ids/types are metadata-only", integration)
        self.assertIn("compose/template permissions are code-execution-equivalent", integration)
        row16 = next(line for line in open_questions.splitlines() if line.startswith("| 16 |"))
        self.assertIn("ANSWERED-RUNTIME 2026-12-10", row16)
        row33 = next(line for line in open_questions.splitlines() if line.startswith("| 33 |"))
        self.assertIn("PARTIALLY-ANSWERED-RUNTIME 2026-12-10", row33)
        row96 = next(line for line in open_questions.splitlines() if line.startswith("| 96 |"))
        self.assertIn("PARTIALLY-ANSWERED-RUNTIME 2026-12-10", row96)
        for number in range(227, 240):
            row = next(line for line in open_questions.splitlines() if line.startswith(f"| {number} |"))
            with self.subTest(open_question=number):
                self.assertIn("OPEN", row)
        self.assertIn("Treat `mail_compose` and `mail_template_management` as server-code-execution-equivalent", maintenance)
        self.assertIn("Always send explicit `attachmentMediaIds` in API compose", maintenance)

    def test_ezyarticle_deep_dive_records_corrected_runtime_verdicts(self):
        index = self.read("README.md")
        deep_dive = self.read("research/ezyarticle-deep-dive-2026-12-10.md")
        runtime = self.read("research/ezyarticle-1.5.9-runtime-crosscheck-2026-12-10.md")
        artifact = self.read("research/ezyarticle-laneA-artifact-crosscheck-2026-12-10.md")
        plugin = self.read("plugins/ezyarticle.md")
        open_questions = self.read("open-questions.md")
        maintenance = self.read("maintenance-playbook.md")
        integration = self.read("integration-surfaces.md")
        self.assertIn("research/ezyarticle-deep-dive-2026-12-10.md", index)
        for required in [
            "40+2` returned `42",
            "exact `THYMELEAF` renders server-side",
            "Anonymous `authorEmail` matching an existing user",
            "redirect to loopback without revalidating",
            "misspelled `byAminId`",
            "14 plugin-owned tables and 43 plugin migration-history rows",
            "artifact-only conditional",
            "socket jar contains only entry-loader classes",
            "direct socket-client request surface is proven",
        ]:
            with self.subTest(required=required):
                self.assertIn(required, deep_dive)
        self.assertIn("DONE_WITH_CONCERNS", runtime)
        self.assertIn("Registration correction", artifact)
        self.assertIn("Management-preview correction", artifact)
        self.assertIn("ownership-validation-matrix.json", artifact)
        self.assertIn("Block or proxy-deny anonymous access to `POST /api/v1/convert-content`", plugin)
        self.assertIn("not merely a templating endpoint", plugin)
        self.assertIn("artifact-negative corrected", plugin)
        self.assertIn("`byAminId`", integration)
        self.assertIn("`allowRequest=false`", integration)
        for number in range(240, 256):
            row = next(line for line in open_questions.splitlines() if line.startswith(f"| {number} |"))
            with self.subTest(open_question=number):
                if number == 245:
                    self.assertIn("PARTIALLY-ANSWERED-RUNTIME", row)
                else:
                    self.assertIn("OPEN", row)
        self.assertIn("Block or proxy-deny anonymous `POST /api/v1/convert-content` immediately", maintenance)
        self.assertIn("Treat `post_management`, page/template editing, conversion tooling and menu management as high-privilege roles", maintenance)

    def test_ezyblog_deep_dive_records_corrected_runtime_verdicts(self):
        index = self.read("README.md")
        deep_dive = self.read("research/ezyblog-deep-dive-2026-12-10.md")
        runtime = self.read("research/ezyblog-0.1.1-runtime-crosscheck-2026-12-10.md")
        artifact = self.read("research/ezyblog-parent-artifact-crosscheck-2026-12-10.md")
        plugin = self.read("plugins/ezyblog.md")
        open_questions = self.read("open-questions.md")
        maintenance = self.read("maintenance-playbook.md")
        integration = self.read("integration-surfaces.md")
        self.assertIn("research/ezyblog-deep-dive-2026-12-10.md", index)
        for required in [
            "real browser click set the marker",
            "server-rendered main post card escaped the same title",
            "MOZILLA_RHINO_JAVASCRIPT` remained literal",
            "intentional JavaScript template literals",
            "returned 200 with `<title>Not found</title>`",
            "zero references to those plugin names",
            "all decisive claims below are parent artifact inspection plus parent isolated-runtime evidence",
        ]:
            with self.subTest(required=required):
                self.assertIn(required, deep_dive)
        self.assertIn("DONE_WITH_CONCERNS", runtime)
        self.assertIn("PARENT-ONLY", artifact)
        self.assertIn("not safe to expose with anonymous comments", plugin.lower())
        self.assertIn("Ezyblog is an output-encoding boundary", integration)
        row145 = next(line for line in open_questions.splitlines() if line.startswith("| 145 |"))
        self.assertIn("PARTIALLY-ANSWERED-RUNTIME", row145)
        row245 = next(line for line in open_questions.splitlines() if line.startswith("| 245 |"))
        self.assertIn("PARTIALLY-ANSWERED-RUNTIME", row245)
        for number in range(256, 261):
            row = next(line for line in open_questions.splitlines() if line.startswith(f"| {number} |"))
            with self.subTest(open_question=number):
                self.assertIn("OPEN", row)
        self.assertIn("Block non-http(s) menu links", maintenance)
        self.assertIn("Do not enable anonymous comments without sanitization/moderation", maintenance)

    def test_ezyseo_deep_dive_records_corrected_runtime_verdicts(self):
        index = self.read("README.md")
        deep_dive = self.read("research/ezyseo-deep-dive-2026-12-10.md")
        runtime = self.read("research/ezyseo-0.1.2-runtime-crosscheck-2026-12-10.md")
        artifact = self.read("research/ezyseo-parent-artifact-crosscheck-2026-12-10.md")
        plugin = self.read("plugins/ezyseo.md")
        open_questions = self.read("open-questions.md")
        maintenance = self.read("maintenance-playbook.md")
        integration = self.read("integration-surfaces.md")
        self.assertIn("research/ezyseo-deep-dive-2026-12-10.md", index)
        for required in [
            "zero class bytecode",
            "through `AdminJavascriptService.execute`",
            "?seo=43` in public sitemap `<loc>` values",
            "dummy link (`POST`, `/posts/test`, `ecommerce_posts`, source id `1`)",
            "replacement-style",
            "nested `<loc>` markup",
            "confirmed privileged filesystem-write primitive",
            "stale extinct-type files remain public",
            "regenerates every hour after a 3-second delay",
            "not independent cross-checks",
        ]:
            with self.subTest(required=required):
                self.assertIn(required, deep_dive)
        self.assertIn("DONE_WITH_CONCERNS", runtime)
        self.assertIn("PARENT-ONLY", artifact)
        self.assertIn("server-side-code-execution-equivalent through the converter", plugin)
        self.assertIn("Ezyseo turns shared link/settings data into crawler-facing public files", integration)
        for number in range(261, 267):
            row = next(line for line in open_questions.splitlines() if line.startswith(f"| {number} |"))
            with self.subTest(open_question=number):
                if number == 261:
                    self.assertIn("ANSWERED-RUNTIME 2026-12-10", row)
                elif number == 265:
                    self.assertIn("PARTIALLY-ANSWERED-RUNTIME 2026-12-10", row)
                else:
                    self.assertIn("OPEN", row)
        self.assertIn("Treat `seo_management` as server-code-execution-equivalent with filesystem-write impact", maintenance)
        self.assertIn("Never submit sparse settings bodies", maintenance)
        self.assertIn("Block public sitemap traversal immediately", maintenance)


    def test_ezyrating_deep_dive_records_corrected_runtime_verdicts(self):
        index = self.read("README.md")
        deep_dive = self.read("research/ezyrating-deep-dive-2026-12-10.md")
        plugin = self.read("plugins/ezyrating.md")
        open_questions = self.read("open-questions.md")
        maintenance = self.read("maintenance-playbook.md")
        integration = self.read("integration-surfaces.md")
        self.assertIn("research/ezyrating-deep-dive-2026-12-10.md", index)
        for required in [
            "zero normalized class-bytecode differences",
            "48 admin method+URI routes",
            "10 web method+URI routes",
            "point=999",
            "ratingType=BOGUS",
            "ecommerce_products/99999999",
            "document.body.dataset.ezyratingXss=1",
            'victim\'s existing email returned `200 {"addedId":3}`',
            "500 NullPointerException",
            "immediate variants differing only `itemName`",
            'PUT {"allowUserRateItems":true}',
            "partially applied concurrent mutation",
            "browser-side SheetJS fan-out",
            "Non-default currency orders record zero",
            "All 22 ezyrating appenders",
        ]:
            with self.subTest(required=required):
                self.assertIn(required, deep_dive)
        self.assertIn("unsafe for production-like public analytics/review use", plugin)
        self.assertIn("trusted analytics sink for untrusted behavioral input", integration)
        for number in range(267, 275):
            row = next(line for line in open_questions.splitlines() if line.startswith(f"| {number} |"))
            with self.subTest(open_question=number):
                self.assertIn("OPEN", row)
        self.assertIn("Treat rating feedback as stored-XSS-capable", maintenance)
        self.assertIn("Never sparse-PUT ezyrating settings", maintenance)


    def test_ezysupport_deep_dive_records_corrected_runtime_verdicts(self):
        index = self.read("README.md")
        deep_dive = self.read("research/ezysupport-deep-dive-2026-12-10.md")
        runtime = self.read("research/ezysupport-0.6.4-runtime-crosscheck-2026-12-10.md")
        artifact = self.read("research/ezysupport-parent-artifact-crosscheck-2026-12-10.md")
        plugin = self.read("plugins/ezysupport.md")
        open_questions = self.read("open-questions.md")
        maintenance = self.read("maintenance-playbook.md")
        integration = self.read("integration-surfaces.md")
        self.assertIn("research/ezysupport-deep-dive-2026-12-10.md", index)
        for required in [
            "zero behavioral class diffs",
            "93 admin API method+URI routes",
            "42 admin view routes",
            "11 web API routes",
            "4011` is `1337*3",
            "GET /ezysupport/api/v1/nginx/%2E%2E%2Fcanary/configuration",
            'domainName="../delete-canary"',
            "length grew from 44 to 88",
            'PUT {"enableContactUs":true}',
            "window.ezysupportProbe=1",
            "profile_url=javascript:window.ezysupportSocial=1",
            "No independent lane evidence exists",
        ]:
            with self.subTest(required=required):
                self.assertIn(required, deep_dive)
        self.assertIn("DONE_WITH_CONCERNS", runtime)
        self.assertIn("PARENT-ONLY", artifact)
        self.assertIn("double-encrypts", plugin)
        self.assertIn("host-control-plane integration boundary", integration)
        for number in range(275, 283):
            row = next(line for line in open_questions.splitlines() if line.startswith(f"| {number} |"))
            with self.subTest(open_question=number):
                self.assertIn("OPEN", row)
        self.assertIn("Do not edit PASSWORD domain metadata", maintenance)
        self.assertIn("Never sparse-PUT ezysupport settings", maintenance)

    def test_consulting_deep_dive_records_corrected_runtime_verdicts(self):
        index = self.read("README.md")
        deep_dive = self.read("research/consulting-deep-dive-2026-12-10.md")
        runtime = self.read("research/consulting-0.1.7-runtime-crosscheck-2026-12-10.md")
        artifact = self.read("research/consulting-parent-artifact-crosscheck-2026-12-10.md")
        plugin = self.read("plugins/consulting.md")
        open_questions = self.read("open-questions.md")
        maintenance = self.read("maintenance-playbook.md")
        integration = self.read("integration-surfaces.md")
        self.assertIn("research/consulting-deep-dive-2026-12-10.md", index)
        for required in [
            "Zero normalized class-bytecode differences",
            "ezyarticle posts of type `SERVICE`",
            "REGISTER_CONSULTATION",
            "three rows persisted",
            "Cookie: contactPhoneNumber=0999000111",
            "intentional JavaScript template literal",
            "no document-category link",
            "unsandboxed iframe `srcdoc`",
            "no independent lane evidence exists",
        ]:
            with self.subTest(required=required):
                self.assertIn(required, deep_dive)
        self.assertIn("DONE_WITH_CONCERNS", runtime)
        self.assertIn("PARENT-ONLY", artifact)
        self.assertIn("unsafe to expose as-is for sensitive consulting intake", plugin)
        self.assertIn("intake/privacy boundary over shared mail/content/commerce stores", integration)
        row36 = next(line for line in open_questions.splitlines() if line.startswith("| 36 |"))
        self.assertIn("ANSWERED-RUNTIME 2026-12-10", row36)
        for number in range(283, 288):
            row = next(line for line in open_questions.splitlines() if line.startswith(f"| {number} |"))
            with self.subTest(open_question=number):
                self.assertIn("OPEN", row)
        self.assertIn("edge-restrict public consultation-history routes/APIs", maintenance)
        self.assertIn("Rate-limit registration independently of ezysupport contact-us", maintenance)


    def test_lucky_wheel_deep_dive_records_corrected_runtime_verdicts(self):
        index = self.read("README.md")
        deep_dive = self.read("research/lucky-wheel-deep-dive-2026-12-10.md")
        runtime = self.read("research/lucky-wheel-0.0.1-runtime-crosscheck-2026-12-10.md")
        artifact = self.read("research/lucky-wheel-parent-artifact-crosscheck-2026-12-10.md")
        plugin = self.read("plugins/lucky-wheel.md")
        open_questions = self.read("open-questions.md")
        maintenance = self.read("maintenance-playbook.md")
        integration = self.read("integration-surfaces.md")
        self.assertIn("research/lucky-wheel-deep-dive-2026-12-10.md", index)
        for required in [
            "de60d9716ce324ef933fa288e529357958f1f8cf270ecb984782705c11817c20",
            "decrements stock twice",
            "quantity=2",
            "socket/plugins/lucky-wheel/resources",
            "app id `3`",
            "has gotten maximum sessions",
            "Guest / wrong",
            "generated `Guest#N`",
            "120-request burst",
            "ws://127.0.0.1:2208/ws",
            "no independent lane evidence exists",
        ]:
            with self.subTest(required=required):
                self.assertIn(required, deep_dive)
        self.assertIn("DONE_WITH_CONCERNS", runtime)
        self.assertIn("PARENT-ONLY", artifact)
        self.assertIn("not a production-ready promotion engine", plugin)
        self.assertIn("anonymous realtime trust boundary", integration)
        row50 = next(line for line in open_questions.splitlines() if line.startswith("| 50 |"))
        self.assertIn("ANSWERED-RUNTIME 2026-12-10", row50)
        for number in range(288, 293):
            row = next(line for line in open_questions.splitlines() if line.startswith(f"| {number} |"))
            with self.subTest(open_question=number):
                self.assertIn("OPEN", row)
        self.assertIn("Never rely on configured stock", maintenance)
        self.assertIn("Include `socket/plugins/lucky-wheel/resources` exactly", maintenance)

    def test_task_deep_dive_records_corrected_runtime_verdicts(self):
        index = self.read("README.md")
        deep_dive = self.read("research/task-deep-dive-2026-12-10.md")
        runtime = self.read("research/task-0.0.1-runtime-crosscheck-2026-12-10.md")
        artifact = self.read("research/task-parent-artifact-crosscheck-2026-12-10.md")
        plugin = self.read("plugins/task.md")
        open_questions = self.read("open-questions.md")
        maintenance = self.read("maintenance-playbook.md")
        integration = self.read("integration-surfaces.md")
        self.assertIn("research/task-deep-dive-2026-12-10.md", index)
        for required in [
            "b996c35d1440232d4d69d48704e0519d24f6b97601f9c3970afcb27a5584715a",
            "membership is not authorization",
            "ownerId `999999`",
            "targetMin 30",
            "carriedOverValue 7",
            "EMAIL_MARKETING template",
            "ADVERTISING campaign",
            "no independent lane evidence exists",
        ]:
            with self.subTest(required=required):
                self.assertIn(required, deep_dive)
        self.assertIn("DONE_WITH_CONCERNS", runtime)
        self.assertIn("PARENT-ONLY", artifact)
        self.assertIn("project membership is not authorization", plugin)
        self.assertIn("internal work/KPI authority boundary", integration)
        row53 = next(line for line in open_questions.splitlines() if line.startswith("| 53 |"))
        self.assertIn("CORRECTED-RUNTIME 2026-12-10", row53)
        for number in range(294, 298):
            row = next(line for line in open_questions.splitlines() if line.startswith(f"| {number} |"))
            with self.subTest(open_question=number):
                self.assertIn("OPEN", row)
        row293 = next(line for line in open_questions.splitlines() if line.startswith("| 293 |"))
        self.assertIn("PARTIALLY-ANSWERED-RUNTIME 2026-12-13", row293)
        self.assertIn("Do not stay on 0.0.1 in multi-admin environments", maintenance)
        self.assertIn("Rehearse carry-over before relying on it", maintenance)

    def test_task_003_deep_dive_records_release_correction_and_adoption_guardrails(self):
        index = self.read("README.md")
        deep_dive = self.read("research/task-0.0.3-deep-dive-2026-12-13.md")
        runtime_matrix = self.read("research/task-0.0.3-runtime-matrix-2026-12-13.json")
        artifact_matrix = self.read("research/task-0.0.3-parent-artifact-matrix-2026-12-13.json")
        runtime = self.read("research/task-0.0.3-runtime-crosscheck-2026-12-13.md")
        artifact = self.read("research/task-0.0.3-parent-artifact-crosscheck-2026-12-13.md")
        plugin = self.read("plugins/task.md")
        plugins_index = self.read("plugins/README.md")
        open_questions = self.read("open-questions.md")
        maintenance = self.read("maintenance-playbook.md")
        integration = self.read("integration-surfaces.md")
        self.assertIn("research/task-0.0.3-deep-dive-2026-12-13.md", index)
        for required in [
            "137240698b59a4c812dbe8620062f3dfd8f9b3090b0f4921aea936740a2d7e21",
            "zero class-byte changes from 0.0.2",
            "119 to 133",
            "project membership was not authorization in 0.0.1",
            "runtime enforces them in 0.0.3",
            "lead transfer is additive by default",
            "MEMBER as a project operator/planner",
            "duplicate-index migration error on fresh installs",
            "not** claim independent cross-check",
        ]:
            with self.subTest(required=required):
                self.assertIn(required, deep_dive)
        for required in [
            "positive_correction",
            "authorization_design_concern",
            "high_regression_carried_forward",
            "sprintId invalid",
        ]:
            with self.subTest(required=required):
                self.assertIn(required, runtime_matrix)
        for required in [
            "migration_hygiene_defect",
            "authorization_gap",
            "exactly zero in admin/sdk/web jars",
        ]:
            with self.subTest(required=required):
                self.assertIn(required, artifact_matrix)
        self.assertIn("DONE_WITH_CONCERNS (parent-only)", runtime)
        self.assertIn("DONE_WITH_CONCERNS (parent-only)", artifact)
        self.assertIn("Adopt `0.0.3` over `0.0.1`", plugin)
        self.assertIn("`0.0.3`", plugins_index)
        row390 = next(line for line in open_questions.splitlines() if line.startswith("| 390 |"))
        self.assertIn("PARTIALLY-ANSWERED-RUNTIME 2026-12-13", row390)
        row398 = next(line for line in open_questions.splitlines() if line.startswith("| 398 |"))
        self.assertIn("OPEN", row398)
        self.assertIn("Revoke old lead membership after every lead transfer", maintenance)
        self.assertIn("versioned project permissions", integration)

    def test_ezyoa_deep_dive_records_corrected_runtime_verdicts(self):
        index = self.read("README.md")
        deep_dive = self.read("research/ezyoa-deep-dive-2026-12-10.md")
        runtime = self.read("research/ezyoa-0.4.4-runtime-crosscheck-2026-12-10.md")
        artifact = self.read("research/ezyoa-parent-artifact-crosscheck-2026-12-10.md")
        plugin = self.read("plugins/ezyoa.md")
        open_questions = self.read("open-questions.md")
        maintenance = self.read("maintenance-playbook.md")
        integration = self.read("integration-surfaces.md")
        self.assertIn("research/ezyoa-deep-dive-2026-12-10.md", index)
        for required in [
            "e5ed1a37e263454e11c1954b0336f8e15177cc919848297d955eb806f5e2feaf",
            "No enum constant org.youngmonkeys.ezyplatform.constant.SocketUserType.ezyoa_oa_users",
            "400 {\"request\":\"invalid\"}",
            "ecommerce_payment_confirmation_notification",
            "payment_confirmation",
            "java.lang.System.getProperty('java.version')",
            "x<img src=x onerror=alert(1)>",
            "userId 999999",
            "treat lookup as case-sensitive",
            "no independent lane evidence exists",
        ]:
            with self.subTest(required=required):
                self.assertIn(required, deep_dive)
        self.assertIn("DONE_WITH_CONCERNS", runtime)
        self.assertIn("PARENT-ONLY", artifact)
        self.assertIn("not a reliable customer-communication or privacy-compliant notification layer", plugin)
        self.assertIn("external customer-communication trust and privacy boundary", integration)
        for number in range(298, 303):
            row = next(line for line in open_questions.splitlines() if line.startswith(f"| {number} |"))
            with self.subTest(open_question=number):
                self.assertIn("OPEN", row)
        self.assertIn("Configure a nonblank webhook secret", maintenance)
        self.assertIn("Do not rely on automatic follow-up responses", maintenance)


    def test_meeting_deep_dive_records_corrected_runtime_verdicts(self):
        index = self.read("README.md")
        deep_dive = self.read("research/meeting-deep-dive-2026-12-10.md")
        runtime = self.read("research/meeting-0.0.1-runtime-crosscheck-2026-12-10.md")
        artifact = self.read("research/meeting-parent-artifact-crosscheck-2026-12-10.md")
        plugin = self.read("plugins/meeting.md")
        open_questions = self.read("open-questions.md")
        maintenance = self.read("maintenance-playbook.md")
        integration = self.read("integration-surfaces.md")
        self.assertIn("research/meeting-deep-dive-2026-12-10.md", index)
        for required in [
            "bbdffaedbc0150b3344179dc0da39b4540bebfb2aeb1782270618a4d67063884",
            "56 admin API method handlers, 28 web API method handlers, 3 web page handlers",
            "banned participant remained an `ADDED` member",
            "kick returned 204, the same participant immediately rejoined with 200",
            "500 `LiveKitRoomServiceException` but the participant row had already been persisted JOINED",
            "created an activated anonymous user and set access-token cookies without requiring the passcode",
            "PUT {}` returned 204 and reset",
            "manual participant-controlled ingestion, not machine transcription",
            "Physical-room policies are not inherited",
            "no independent lane evidence exists",
        ]:
            with self.subTest(required=required):
                self.assertIn(required, deep_dive)
        self.assertIn("DONE_WITH_CONCERNS", runtime)
        self.assertIn("PARENT-ONLY", artifact)
        self.assertIn("not a production-grade confidential-meeting boundary", plugin)
        self.assertIn("privacy-sensitive media/chat orchestration boundary", integration)
        for number in range(303, 308):
            row = next(line for line in open_questions.splitlines() if line.startswith(f"| {number} |"))
            with self.subTest(open_question=number):
                self.assertIn("OPEN", row)
        self.assertIn("Never sparse-PUT meeting settings", maintenance)
        self.assertIn("Do not treat kick/ban as complete removal", maintenance)


    def test_ezychat_deep_dive_records_corrected_runtime_verdicts(self):
        index = self.read("README.md")
        deep_dive = self.read("research/ezychat-deep-dive-2026-12-10.md")
        runtime = self.read("research/ezychat-0.4.2-runtime-crosscheck-2026-12-10.md")
        artifact = self.read("research/ezychat-parent-artifact-crosscheck-2026-12-10.md")
        plugin = self.read("plugins/ezychat.md")
        open_questions = self.read("open-questions.md")
        maintenance = self.read("maintenance-playbook.md")
        integration = self.read("integration-surfaces.md")
        self.assertIn("research/ezychat-deep-dive-2026-12-10.md", index)
        for required in [
            "25b1be77c6b752bcf6bd8079f2ea633360c55b59ecbaa73e05f0981cb133df3b",
            "88 admin API method+URI routes, 28 web API method+URI routes, and 45 distinct socket commands",
            "exactly 31 `ezychat%` tables / 361 columns / 115 distinct index names / 20 unique constraints / 0 foreign keys",
            "wrong and missing tokens both returned command `21` / `invalid token`",
            "The server accepted fixture identity keys",
            "cross-channel E2EE device metadata enumeration",
            "registering the same device token as a second user moved the existing row",
            "PUT {}` to `/ezychat/api/v1/settings` returned 204 and materialized 34 ezychat settings rows",
            "Anonymous `POST /ezylogin/api/v1/users/contains` returned exact booleans",
            "no independent lane evidence exists",
        ]:
            with self.subTest(required=required):
                self.assertIn(required, deep_dive)
        self.assertIn("DONE_WITH_CONCERNS", runtime)
        self.assertIn("PARENT-ONLY", artifact)
        self.assertIn("not a proven end-to-end encrypted zero-trust system", plugin)
        self.assertIn("realtime/privacy substrate", integration)
        for number in range(308, 313):
            row = next(line for line in open_questions.splitlines() if line.startswith(f"| {number} |"))
            with self.subTest(open_question=number):
                self.assertIn("OPEN", row)
        self.assertIn("Never sparse-PUT ezychat settings", maintenance)
        self.assertIn("Do not claim E2EE confidentiality", maintenance)


    def test_ezylogin_deep_dive_records_corrected_runtime_verdicts(self):
        index = self.read("README.md")
        deep_dive = self.read("research/ezylogin-deep-dive-2026-12-10.md")
        runtime = self.read("research/ezylogin-0.4.9-runtime-crosscheck-2026-12-10.md")
        artifact = self.read("research/ezylogin-parent-artifact-crosscheck-2026-12-10.md")
        plugin = self.read("plugins/ezylogin.md")
        open_questions = self.read("open-questions.md")
        maintenance = self.read("maintenance-playbook.md")
        integration = self.read("integration-surfaces.md")
        self.assertIn("research/ezylogin-deep-dive-2026-12-10.md", index)
        for required in [
            "2d4f94798232a8f3ddb087cd48202e840e73f07fdaed6de8eb24503b8ba9a642",
            "53 admin API method handlers, 22 admin view handlers, 49 web API method handlers, 16 web view handlers",
            "exactly 6 `ezylogin%` tables / 66 columns",
            "`/users/contains` is an exact anonymous account-existence oracle",
            "Seven wrong attempts did not block",
            "TOTP 2FA is substantially stronger",
            "pre-existing token remains valid after TOTP enablement",
            "same code exchanged successfully twice",
            "plaintext at rest",
            "PAR is not a working security feature in 0.4.9",
            "400 {\"requestUri\":\"expired\"}",
            "Geo-aware session management",
            "no independent lane evidence exists",
        ]:
            with self.subTest(required=required):
                self.assertIn(required, deep_dive)
        self.assertIn("DONE_WITH_CONCERNS", runtime)
        self.assertIn("PARENT-ONLY", artifact)
        self.assertIn("not safe to treat as a production-grade OAuth/OIDC provider", plugin)
        self.assertIn("identity trust boundary", integration)
        for number in range(313, 319):
            row = next(line for line in open_questions.splitlines() if line.startswith(f"| {number} |"))
            with self.subTest(open_question=number):
                self.assertIn("OPEN", row)
        self.assertIn("Put external rate limiting/bot controls in front of identity endpoints", maintenance)
        self.assertIn("revoke existing access tokens/sessions", maintenance)


    def test_graphql_deep_dive_records_corrected_runtime_verdicts(self):
        index = self.read("README.md")
        deep_dive = self.read("research/graphql-deep-dive-2026-12-11.md")
        runtime = self.read("research/graphql-0.3.3-runtime-crosscheck-2026-12-11.md")
        artifact = self.read("research/graphql-parent-artifact-crosscheck-2026-12-11.md")
        plugin = self.read("plugins/graphql.md")
        open_questions = self.read("open-questions.md")
        maintenance = self.read("maintenance-playbook.md")
        integration = self.read("integration-surfaces.md")
        self.assertIn("research/graphql-deep-dive-2026-12-11.md", index)
        for required in [
            "a23a869c5398974a9a3f931aebdf9bb4c1bc7902243a7641842a02cea3a88c86",
            "45 admin API method+URI routes",
            "exactly 1 plugin-owned table",
            "ai_tools` as a least-privilege machine-account boundary",
            "Direct `POST /graphql/api/v1/graphql-fetcher/save` returned 403",
            "Anonymous `/graphql` executed it",
            "get_page_fragment` for a deliberately missing fragment created",
            "userId null`/no roles",
            "eventData.get(\"value\")` returned 7",
            "PUT {}` returned 204 but wrote false booleans/empty whitelist",
            "native SQL selects worked",
            "Web MCP is default-off and public when enabled",
            "exactly one normalized class-bytecode change",
            "No independent lane evidence exists",
            "concrete controller subclass does not inherit",
        ]:
            with self.subTest(required=required):
                self.assertIn(required, deep_dive)
        self.assertIn("DONE_WITH_CONCERNS", runtime)
        self.assertIn("PARENT-ONLY", artifact)
        self.assertIn("Do not treat `ai_tools` as least-privilege", plugin)
        self.assertIn("low-code runtime", integration)
        row72 = next(line for line in open_questions.splitlines() if line.startswith("| 72 |"))
        self.assertIn("PARTIALLY-CORRECTED-RUNTIME 2026-12-11", row72)
        row99 = next(line for line in open_questions.splitlines() if line.startswith("| 99 |"))
        self.assertIn("ANSWERED-RUNTIME 2026-12-11", row99)
        for number in range(319, 325):
            row = next(line for line in open_questions.splitlines() if line.startswith(f"| {number} |"))
            with self.subTest(open_question=number):
                self.assertIn("OPEN", row)
        self.assertIn("Treat admin MCP as potentially root-shell-equivalent in 0.3.3", maintenance)
        self.assertIn("Never sparse-PUT graphql settings", maintenance)


    def test_ezydefence_deep_dive_records_corrected_runtime_verdicts(self):
        index = self.read("README.md")
        deep_dive = self.read("research/ezydefence-deep-dive-2026-12-11.md")
        runtime = self.read("research/ezydefence-0.1.6-runtime-crosscheck-2026-12-11.md")
        artifact = self.read("research/ezydefence-parent-artifact-crosscheck-2026-12-11.md")
        plugin = self.read("plugins/ezydefence.md")
        open_questions = self.read("open-questions.md")
        maintenance = self.read("maintenance-playbook.md")
        integration = self.read("integration-surfaces.md")
        self.assertIn("research/ezydefence-deep-dive-2026-12-11.md", index)
        for required in [
            "48009174e81b2b72aafff6a45151765fefcc9a9769afbae771edbe34e8619573",
            "27 admin API method+URI routes",
            "exactly 7 plugin-owned tables",
            "CIDR-shaped rows do not act as networks",
            "200 200 406 406 406",
            "Custom `trustedProxies` cannot protect the XFF path",
            "<img src=x onerror=alert(1)>` was stored byte-for-byte",
            "unsupported/absent region data fail open",
            "HTTP 404 counts as UP",
            "three separate read-modify-write transactions",
            "No independent lane evidence exists",
            "narrow: metadata/dependency versions plus admin-ip template hardening",
        ]:
            with self.subTest(required=required):
                self.assertIn(required, deep_dive)
        self.assertIn("DONE_WITH_CONCERNS", runtime)
        self.assertIn("PARENT-ONLY", artifact)
        self.assertIn("coarse exact-IP emergency brake", plugin)
        self.assertIn("COARSE SECURITY CONTROL / TRUST-BOUNDARY", integration)
        row20 = next(line for line in open_questions.splitlines() if line.startswith("| 20 |"))
        self.assertIn("ANSWERED-RUNTIME+ARTIFACT 2026-12-11", row20)
        for number in range(326, 333):
            row = next(line for line in open_questions.splitlines() if line.startswith(f"| {number} |"))
            with self.subTest(open_question=number):
                self.assertIn("OPEN", row)
        self.assertIn("Do not use monitored-service `restart`", maintenance)
        self.assertIn("Treat ezydefence as an exact-string emergency brake", maintenance)


    def test_ezyaccount_deep_dive_records_corrected_runtime_verdicts(self):
        index = self.read("README.md")
        deep_dive = self.read("research/ezyaccount-deep-dive-2026-12-11.md")
        runtime = self.read("research/ezyaccount-0.2.4-runtime-crosscheck-2026-12-11.md")
        artifact = self.read("research/ezyaccount-parent-artifact-crosscheck-2026-12-11.md")
        plugin = self.read("plugins/ezyaccount.md")
        open_questions = self.read("open-questions.md")
        maintenance = self.read("maintenance-playbook.md")
        integration = self.read("integration-surfaces.md")
        identity = self.read("plugins/integration/identity.md")
        self.assertIn("research/ezyaccount-deep-dive-2026-12-11.md", index)
        for required in [
            "19e0513defaa0f0cabb07cd38d8cac2619b619902cccc1c0ba8bb3de4fc217e9",
            "34 user-authenticated web API method+URI routes",
            "exactly **3 plugin-owned tables**",
            "stock HTML account shell is absent",
            "`PUT {}` returned 204 but wrote explicit false booleans",
            "dateOfBird",
            "companyEmail=not-an-email",
            "in-memory member-role registry is empty",
            "Membership is not automatic authorization",
            "forgotPasswordToken=CANARY_RESET_TOKEN",
            "dateOfBirthValue",
            "credential-bearing CRM history",
            "No independent lane evidence exists",
            "normalized Java class bytes",
        ]:
            with self.subTest(required=required):
                self.assertIn(required, deep_dive)
        self.assertIn("DONE_WITH_CONCERNS", runtime)
        self.assertIn("PARENT-ONLY", artifact)
        self.assertIn("identity/PII integration bridge", plugin)
        self.assertIn("IDENTITY/PII INTEGRATION BRIDGE", integration)
        self.assertIn("not mounted", identity)
        row37 = next(line for line in open_questions.splitlines() if line.startswith("| 37 |"))
        self.assertIn("CORRECTED-RUNTIME 2026-12-11", row37)
        row38 = next(line for line in open_questions.splitlines() if line.startswith("| 38 |"))
        self.assertIn("CORRECTED-RUNTIME 2026-12-11", row38)
        row52 = next(line for line in open_questions.splitlines() if line.startswith("| 52 |"))
        self.assertIn("self-service profile update", row52)
        for number in range(333, 340):
            row = next(line for line in open_questions.splitlines() if line.startswith(f"| {number} |"))
            with self.subTest(open_question=number):
                self.assertIn("OPEN", row)
        self.assertIn("Never sparse-PUT settings or profile updates", maintenance)
        self.assertIn("Do not mistake membership rows for authorization", maintenance)


    def test_ezyai_deep_dive_records_corrected_runtime_verdicts(self):
        index = self.read("README.md")
        deep_dive = self.read("research/ezyai-deep-dive-2026-12-11.md")
        runtime = self.read("research/ezyai-0.2.0-runtime-crosscheck-2026-12-11.md")
        artifact = self.read("research/ezyai-parent-artifact-crosscheck-2026-12-11.md")
        plugin = self.read("plugins/ezyai.md")
        open_questions = self.read("open-questions.md")
        maintenance = self.read("maintenance-playbook.md")
        integration = self.read("integration-surfaces.md")
        self.assertIn("research/ezyai-deep-dive-2026-12-11.md", index)
        for required in [
            "112b02262fffc6573b2f6eb922de3478b970a64513cb2e82f87477e3871d6189",
            "admin 52 unique method+URI routes",
            "web has **3** page/view routes",
            "zero plugin-owned tables",
            "provider-emitted non-advertised `search_knowledge_data_by_type_and_id` call executed",
            "numeric-string code fallback is broken",
            "masked-key update preserving the fake key while changing endpoint",
            "stock admin test console is broken",
            "rich non-TEXT `descriptionHtml` is rendered with `th:utext`",
            "web seller requests validate `currencyId` but the save path passes `0`",
            "No independent lane evidence exists",
            "keyword/chunk/index retrieval",
        ]:
            with self.subTest(required=required):
                self.assertIn(required, deep_dive)
        self.assertIn("DONE_WITH_CONCERNS PARENT-ONLY", runtime)
        self.assertIn("PARENT-ONLY DONE_WITH_CONCERNS", artifact)
        self.assertIn("unsafe as a least-privilege AI/tool gateway", plugin)
        self.assertIn("HIGH-RISK AI/TOOL/SUPPLY-CHAIN GATEWAY", integration)
        for number in range(340, 347):
            row = next(line for line in open_questions.splitlines() if line.startswith(f"| {number} |"))
            with self.subTest(open_question=number):
                self.assertIn("OPEN", row)
        self.assertIn("execution-time allowlist", maintenance)
        self.assertIn("Back up database and filesystem atomically", maintenance)


    def test_ezyrag_deep_dive_records_corrected_runtime_verdicts(self):
        index = self.read("README.md")
        deep_dive = self.read("research/ezyrag-deep-dive-2026-12-11.md")
        runtime = self.read("research/ezyrag-0.0.7-runtime-crosscheck-2026-12-11.md")
        artifact = self.read("research/ezyrag-parent-artifact-crosscheck-2026-12-11.md")
        plugin = self.read("plugins/ezyrag.md")
        open_questions = self.read("open-questions.md")
        maintenance = self.read("maintenance-playbook.md")
        integration = self.read("integration-surfaces.md")
        feature = self.read("feature-matrix.md")
        self.assertIn("research/ezyrag-deep-dive-2026-12-11.md", index)
        for required in [
            "712eabc5343147b2b35d9fc2a23b5a365ea1a05efa9542aa01d91bf6750a953b",
            "admin 25 unique method+URI routes = 19 API + 6 view",
            "exactly 2 plugin-owned tables",
            "`collection_id` remained the first collection",
            "draft-only text to the fake embedding provider",
            "Private DELETED media ingestion succeeded",
            "BOGUS`-labeled collection used the globally configured QDRANT adapter",
            "masked-key Qdrant update can preserve the existing credential while changing `baseUrl`",
            "provider 401 body echoing the incorrect **fake** key was written to admin logs",
            "inactive collection still ingests and searches",
            "Exact invocation of `SocketEzyAIRagKnowledgeDataSource`",
            "No independent lane evidence exists",
            "Java-serialized float arrays",
            "no distributed transaction",
        ]:
            with self.subTest(required=required):
                self.assertIn(required, deep_dive)
        self.assertIn("DONE_WITH_CONCERNS PARENT-ONLY", runtime)
        self.assertIn("PARENT-ONLY DONE_WITH_CONCERNS", artifact)
        self.assertIn("unsafe as an unattended production RAG/memory layer", plugin)
        self.assertIn("HIGH-RISK RETRIEVAL/PROVIDER-EGRESS BOUNDARY", integration)
        self.assertIn("controlled-provider pipeline works end-to-end", feature)
        for number in range(347, 354):
            row = next(line for line in open_questions.splitlines() if line.startswith(f"| {number} |"))
            with self.subTest(open_question=number):
                self.assertIn("OPEN", row)
        self.assertIn("Never sparse-PUT settings", maintenance)
        self.assertIn("Back up all stores atomically", maintenance)

    def test_ezyvector_deep_dive_records_corrected_runtime_verdicts(self):
        index = self.read("README.md")
        deep_dive = self.read("research/ezyvector-deep-dive-2026-12-11.md")
        runtime = self.read("research/ezyvector-0.0.5-runtime-crosscheck-2026-12-11.md")
        artifact = self.read("research/ezyvector-parent-artifact-crosscheck-2026-12-11.md")
        plugin = self.read("plugins/ezyvector.md")
        open_questions = self.read("open-questions.md")
        maintenance = self.read("maintenance-playbook.md")
        integration = self.read("integration-surfaces.md")
        feature = self.read("feature-matrix.md")
        self.assertIn("research/ezyvector-deep-dive-2026-12-11.md", index)
        for required in [
            "94283686a4b8df4ea2874f62f31a044fd054f5dad8b623434cae7345bb32842b",
            "web 5 routes; admin 8 routes = 4 API + 4 view",
            "exactly 3 plugin-owned tables",
            "Fresh install is unauthenticated",
            "query-string keys leak",
            "Wrong-dimension upsert returns 400",
            "exact fallback omitted id 0",
            "after asynchronous HNSW rebuild, search returned id 0",
            "deletion is visibility removal, not byte erasure",
            "backfill.progress` remained 2",
            "points_count=0",
            "INACTIVATED` is not enforced",
            "Ezyrag's EZYVECTOR adapter is now exact: it is an HTTP client",
            "No independent lane evidence exists",
            "Java-serialized `float[]`",
            "not horizontally coherent",
        ]:
            with self.subTest(required=required):
                self.assertIn(required, deep_dive)
        self.assertIn("DONE_WITH_CONCERNS PARENT-ONLY", runtime)
        self.assertIn("PARENT-ONLY DONE_WITH_CONCERNS", artifact)
        self.assertIn("unsafe as an exposed or multi-tenant production vector database", plugin)
        self.assertIn("HIGH-RISK VECTOR STORAGE/AUTH BOUNDARY", integration)
        self.assertIn("fresh-install blank-key bypass", feature)
        for number in range(354, 359):
            row = next(line for line in open_questions.splitlines() if line.startswith(f"| {number} |"))
            with self.subTest(open_question=number):
                self.assertIn("OPEN", row)
        self.assertIn("Back up database and filesystem atomically", maintenance)
        self.assertIn("Run a single writer/web replica", maintenance)



    def test_sites_deep_dive_records_corrected_runtime_verdicts(self):
        index = self.read("README.md")
        deep_dive = self.read("research/sites-deep-dive-2026-12-11.md")
        runtime = self.read("research/sites-0.0.4-runtime-crosscheck-2026-12-11.md")
        artifact = self.read("research/sites-parent-artifact-crosscheck-2026-12-11.md")
        plugin = self.read("plugins/sites.md")
        open_questions = self.read("open-questions.md")
        maintenance = self.read("maintenance-playbook.md")
        integration = self.read("integration-surfaces.md")
        feature = self.read("feature-matrix.md")
        self.assertIn("research/sites-deep-dive-2026-12-11.md", index)
        for required in [
            "0d30e9de99ba7066803bbb8ece78d0313c8d3759d6d47f665ac7146229c739d0",
            "Exactly 15 admin API routes",
            "shared-database self-registration",
            "HEARTBEAT_LOST` is **read-time derived**",
            "caller bearer token reaches such a URL",
            "bounded two-hop nested proxy chain",
            "socket-monitor `zoneList/settings/liveTime` succeeded",
            "shared internal `sites_socket_connector` admin with the `devops` role",
            "raw TCP 3005, not websocket 2208",
            "sparse `PUT {}` returns 204",
            "deletes all old `WEB`/`SOCKET` rows",
            "No independent lane evidence exists",
        ]:
            with self.subTest(required=required):
                self.assertIn(required, deep_dive)
        self.assertIn("PARENT-ONLY DONE_WITH_CONCERNS", runtime)
        self.assertIn("PARENT-ONLY DONE_WITH_CONCERNS", artifact)
        self.assertIn("not** a zero-trust or fully egress/loop-safe control plane", plugin)
        self.assertIn("HIGH-RISK FLEET/LATERAL-MOVEMENT CONTROL PLANE", integration)
        self.assertIn("arbitrary registered URLs receive caller tokens", feature)
        row40 = next(line for line in open_questions.splitlines() if line.startswith("| 40 |"))
        self.assertIn("local positive socket proxy works", row40)
        for number in range(359, 363):
            row = next(line for line in open_questions.splitlines() if line.startswith(f"| {number} |"))
            with self.subTest(open_question=number):
                self.assertIn("OPEN", row)
        self.assertIn("Treat node registration as credential-egress policy", maintenance)
        self.assertIn("Back up control-plane state across stores", maintenance)



    def test_socket_monitor_deep_dive_records_corrected_runtime_verdicts(self):
        index = self.read("README.md")
        deep_dive = self.read("research/socket-monitor-deep-dive-2026-12-11.md")
        runtime = self.read("research/socket-monitor-0.0.3-runtime-crosscheck-2026-12-11.md")
        artifact = self.read("research/socket-monitor-parent-artifact-crosscheck-2026-12-11.md")
        plugin = self.read("plugins/socket-monitor.md")
        open_questions = self.read("open-questions.md")
        maintenance = self.read("maintenance-playbook.md")
        integration = self.read("integration-surfaces.md")
        feature = self.read("feature-matrix.md")
        self.assertIn("research/socket-monitor-deep-dive-2026-12-11.md", index)
        for required in [
            "4f36871d327b552382021fcebbe4ade76589dcededb1d8a4b7e506c4f25488c9",
            "Exactly 12 artifact-implemented commands",
            "role-name based, not feature-granular",
            "seller-only fixture admin: login and `PLUGIN_INFO` succeeded",
            "`socket_management` fixture: all tested `devops` and `management` labelled commands succeeded",
            "valid token authenticated even with wrong username/password",
            "`networkTraffic` returns `{}`",
            "typo key `wesocket`",
            "adds socket output twice",
            "`socket_management` / `Socket Management` priority `127`",
            "Independent artifact/runtime lanes could not be created",
            "shared `sites_socket_connector` devops identity",
        ]:
            with self.subTest(required=required):
                self.assertIn(required, deep_dive)
        self.assertIn("PARENT-ONLY DONE_WITH_CONCERNS", runtime)
        self.assertIn("PARENT-ONLY DONE_WITH_CONCERNS", artifact)
        self.assertIn("coarse role gate, not fine-grained `@EzyFeature` labels", plugin)
        self.assertIn("sensitive realtime observability boundary", integration)
        self.assertIn("coarse role gate exposes full topology/settings/thread inventory", feature)
        for number in range(363, 366):
            row = next(line for line in open_questions.splitlines() if line.startswith(f"| {number} |"))
            with self.subTest(open_question=number):
                self.assertIn("OPEN", row)
        self.assertIn("Do not expose the socket lane casually", maintenance)
        self.assertIn("Back up core admin role tables with socket operations", maintenance)



    def test_logs_monitor_deep_dive_records_corrected_runtime_verdicts(self):
        index = self.read("README.md")
        deep_dive = self.read("research/logs-monitor-deep-dive-2026-12-11.md")
        runtime = self.read("research/logs-monitor-0.0.5-runtime-crosscheck-2026-12-11.md")
        artifact = self.read("research/logs-monitor-parent-artifact-crosscheck-2026-12-11.md")
        plugin = self.read("plugins/logs-monitor.md")
        open_questions = self.read("open-questions.md")
        maintenance = self.read("maintenance-playbook.md")
        integration = self.read("integration-surfaces.md")
        feature = self.read("feature-matrix.md")
        plugins_index = self.read("plugins/README.md")
        self.assertIn("research/logs-monitor-deep-dive-2026-12-11.md", index)
        for required in [
            "08f31777b1fb07e3465022762d32c63ac9efefd0929d40a2443eae364653b296",
            "seller-only admin can read live log contents",
            "configure an arbitrary outbound webhook",
            "configure destructive log-file retention",
            "socket lane is not a live console streaming API",
            "Correct query parameter is `limit`, not `maxLines`",
            "`commands:null`",
            "0.0.5 is not an authorization or webhook-validation security fix",
            "Traversal really is blocked",
            "no stored-XSS exploit is claimed",
            "Independent artifact/runtime lanes could not be created",
        ]:
            with self.subTest(required=required):
                self.assertIn(required, deep_dive)
        self.assertIn("PARENT-ONLY DONE_WITH_CONCERNS", runtime)
        self.assertIn("PARENT-ONLY DONE_WITH_CONCERNS", artifact)
        self.assertIn("not** a low-risk monitoring convenience", plugin)
        self.assertIn("logs-monitor` (operational log/webhook/retention evidence)", plugins_index)
        self.assertIn("sensitive observability/egress/retention boundary", integration)
        self.assertIn("any authenticated admin role can read/configure", feature)
        for number in range(366, 369):
            row = next(line for line in open_questions.splitlines() if line.startswith(f"| {number} |"))
            with self.subTest(open_question=number):
                self.assertIn("OPEN", row)
        self.assertIn("Treat access as privileged operator access", maintenance)
        self.assertIn("Plan log backups separately", maintenance)



    def test_freestyle_deep_dive_records_corrected_runtime_verdicts(self):
        index = self.read("README.md")
        deep_dive = self.read("research/freestyle-deep-dive-2026-12-11.md")
        runtime = self.read("research/freestyle-0.3.0-runtime-crosscheck-2026-12-11.md")
        artifact = self.read("research/freestyle-parent-artifact-crosscheck-2026-12-11.md")
        plugin = self.read("plugins/freestyle.md")
        open_questions = self.read("open-questions.md")
        maintenance = self.read("maintenance-playbook.md")
        integration = self.read("integration-surfaces.md")
        feature = self.read("feature-matrix.md")
        plugins_index = self.read("plugins/README.md")
        self.assertIn("research/freestyle-deep-dive-2026-12-11.md", index)
        for required in [
            "e8f5f621c979f1abac12f2cf1c800da02b67543fd4d2ead1daaa3557a6031986",
            "Public metadata disclosure",
            "Stored DOM XSS in comments",
            "Executable menu links",
            "nonexistent post ids/menu ids",
            "Sparse global settings write is destructive/partial",
            "Active HTML is intentional",
            "seller-only admin was denied 403",
            "five function event handlers plus one schema fetcher",
            "no tables and no migration scripts",
            "does **not** claim independent cross-check",
        ]:
            with self.subTest(required=required):
                self.assertIn(required, deep_dive)
        self.assertIn("DONE_WITH_CONCERNS (parent-only)", runtime)
        self.assertIn("DONE_WITH_CONCERNS (parent-only)", artifact)
        self.assertIn("public id-based metadata disclosure", plugin)
        self.assertIn("freestyle` (behavioral theme/status-filter/output-encoding/menu-link evidence)", plugins_index)
        self.assertIn("behavioral rendering boundary", integration)
        self.assertIn("public id-based draft/internal metadata disclosure", feature)
        for number in range(369, 372):
            row = next(line for line in open_questions.splitlines() if line.startswith(f"| {number} |"))
            with self.subTest(open_question=number):
                self.assertIn("OPEN", row)
        self.assertIn("Assume numeric post ids are public capabilities", maintenance)
        self.assertIn("Audit menu items for active URL schemes", maintenance)


    def test_markdown_deep_dive_records_corrected_runtime_verdicts(self):
        index = self.read("README.md")
        deep_dive = self.read("research/markdown-deep-dive-2026-12-11.md")
        runtime = self.read("research/markdown-0.2.6-runtime-crosscheck-2026-12-11.md")
        artifact = self.read("research/markdown-parent-artifact-crosscheck-2026-12-11.md")
        plugin = self.read("plugins/markdown.md")
        open_questions = self.read("open-questions.md")
        maintenance = self.read("maintenance-playbook.md")
        integration = self.read("integration-surfaces.md")
        feature = self.read("feature-matrix.md")
        plugins_index = self.read("plugins/README.md")
        self.assertIn("research/markdown-deep-dive-2026-12-11.md", index)
        for required in [
            "75ff0d95d67ad8a7b29216435d59a6e6a3de4c580c2e466d18434121e0b6b442",
            "not a sanitizer",
            "complete `<!doctype`/`html` documents",
            "real browser click executed it",
            "Web/admin resource boundaries differ",
            "`@Authenticated` without `@EzyFeature`",
            "zero class-byte changes",
            "Hidden ezyarticle coupling",
            "does **not** claim independent cross-check",
        ]:
            with self.subTest(required=required):
                self.assertIn(required, deep_dive)
        self.assertIn("DONE_WITH_CONCERNS (parent-only)", runtime)
        self.assertIn("DONE_WITH_CONCERNS (parent-only)", artifact)
        self.assertIn("not a sanitizer for untrusted input", plugin)
        self.assertIn("markdown` (public conversion/sanitizer/resource-boundary evidence)", plugins_index)
        self.assertIn("shared active-content infrastructure", integration)
        self.assertIn("public unauthenticated aliases are not sanitizers", feature)
        for number in range(372, 375):
            row = next(line for line in open_questions.splitlines() if line.startswith(f"| {number} |"))
            with self.subTest(open_question=number):
                self.assertIn("OPEN", row)
        self.assertIn("Never treat conversion output as sanitized", maintenance)
        self.assertIn("Enforce URL schemes externally", maintenance)


    def test_ezyblockchain_deep_dive_records_corrected_runtime_verdicts(self):
        index = self.read("README.md")
        deep_dive = self.read("research/ezyblockchain-deep-dive-2026-12-11.md")
        runtime = self.read("research/ezyblockchain-0.0.4-runtime-crosscheck-2026-12-11.md")
        artifact = self.read("research/ezyblockchain-parent-artifact-crosscheck-2026-12-11.md")
        plugin = self.read("plugins/ezyblockchain.md")
        open_questions = self.read("open-questions.md")
        maintenance = self.read("maintenance-playbook.md")
        integration = self.read("integration-surfaces.md")
        feature = self.read("feature-matrix.md")
        plugins_index = self.read("plugins/README.md")
        self.assertIn("research/ezyblockchain-deep-dive-2026-12-11.md", index)
        for required in [
            "d931f5d1c9895b36fa8f4bb89380d2621e345858d0b03598357fadddbd53fdf8",
            "same valid static signature can bind the same wallet to two distinct users",
            "Configured RPC URLs are public data",
            "The scanner is not reorg-safe",
            "processing flag is not operational truth after restart",
            "editing a chain can reset scan progress",
            "NFT indexing has two correctness defects",
            "zero class-byte changes",
            "does **not** claim independent cross-check",
        ]:
            with self.subTest(required=required):
                self.assertIn(required, deep_dive)
        self.assertIn("DONE_WITH_CONCERNS (parent-only)", runtime)
        self.assertIn("DONE_WITH_CONCERNS (parent-only)", artifact)
        self.assertIn("weak nonceless wallet binding", plugins_index)
        self.assertIn("public infrastructure-disclosure and non-canonical indexing boundary", integration)
        self.assertIn("same static signature runtime-replayed across two users", feature)
        row29 = next(line for line in open_questions.splitlines() if line.startswith("| 29 |"))
        self.assertIn("nonceless/replayable", row29)
        for number in range(375, 378):
            row = next(line for line in open_questions.splitlines() if line.startswith(f"| {number} |"))
            with self.subTest(open_question=number):
                self.assertIn("OPEN", row)
        self.assertIn("Treat every configured RPC URL as public", maintenance)
        self.assertIn("Do not use wallet binding as strong login/authorization", maintenance)


    def test_postgresql_deep_dive_records_corrected_runtime_verdicts(self):
        index = self.read("README.md")
        deep_dive = self.read("research/postgresql-deep-dive-2026-12-11.md")
        runtime = self.read("research/postgresql-0.0.1-runtime-crosscheck-2026-12-11.md")
        artifact = self.read("research/postgresql-parent-artifact-crosscheck-2026-12-11.md")
        plugin = self.read("plugins/postgresql.md")
        open_questions = self.read("open-questions.md")
        maintenance = self.read("maintenance-playbook.md")
        integration = self.read("integration-surfaces.md")
        feature = self.read("feature-matrix.md")
        plugins_index = self.read("plugins/README.md")
        self.assertIn("research/postgresql-deep-dive-2026-12-11.md", index)
        for required in [
            "92b96ab59d272da195a7fad84ef15246cb5f4f3067d6bd42ee68e5e4598eff8a",
            "The SQL converter is migration-critical",
            "all 301 non-`alter` fragments executed successfully",
            "ALTER failure handling is the sharpest migration hazard",
            "qty tinyint(2) DEFAULT 2",
            "ON DUPLICATE KEY UPDATE",
            "boolean `&&`",
            "null-safe `<=>`",
            "first 300 characters of active query text",
            "No data migration or rollback automation exists",
            "does **not** claim independent cross-check",
        ]:
            with self.subTest(required=required):
                self.assertIn(required, deep_dive)
        self.assertIn("DONE_WITH_CONCERNS (parent-only)", runtime)
        self.assertIn("DONE_WITH_CONCERNS (parent-only)", artifact)
        self.assertIn("not merely an external PostgreSQL monitor", plugin)
        self.assertIn("postgresql` (database migration-converter/dashboard evidence)", plugins_index)
        self.assertIn("core migration-control and sensitive observability boundary", integration)
        self.assertIn("MySQL→PostgreSQL startup migration conversion", feature)
        for number in range(378, 384):
            row = next(line for line in open_questions.splitlines() if line.startswith(f"| {number} |"))
            with self.subTest(open_question=number):
                self.assertIn("OPEN", row)
        self.assertIn("Never trust run-script history alone for ALTER files", maintenance)
        self.assertIn("Use PostgreSQL-native backup/PITR procedures", maintenance)



    def test_wordpress_deep_dive_records_corrected_runtime_verdicts(self):
        index = self.read("README.md")
        deep_dive = self.read("research/wordpress-deep-dive-2026-12-11.md")
        runtime = self.read("research/wordpress-0.1.4-runtime-crosscheck-2026-12-11.md")
        artifact = self.read("research/wordpress-parent-artifact-crosscheck-2026-12-11.md")
        plugin = self.read("plugins/wordpress.md")
        open_questions = self.read("open-questions.md")
        maintenance = self.read("maintenance-playbook.md")
        integration = self.read("integration-surfaces.md")
        feature = self.read("feature-matrix.md")
        plugins_index = self.read("plugins/README.md")
        self.assertIn("research/wordpress-deep-dive-2026-12-11.md", index)
        for required in [
            "2cd8b1abefb2877e02129f7a75530a46fc1feff53d9c7ad39cceabf874417c8f",
            "not a turnkey WordPress migration",
            "silent partial migration",
            "term_taxonomy_id != term_id",
            "every non-federated WordPress user into `ezy_admins`",
            "PasswordHasher` exists in `jwordpress` but is unused",
            "exact mixed-case `POSt`",
            "14 mappings",
            "arbitrary configured-root exposure",
            "does not claim independent verification",
        ]:
            with self.subTest(required=required):
                self.assertIn(required, deep_dive)
        self.assertIn("DONE_WITH_CONCERNS (parent-only)", runtime)
        self.assertIn("DONE_WITH_CONCERNS (parent-only)", artifact)
        self.assertIn("not a turnkey WordPress migration", plugin)
        self.assertIn("wordpress` (WordPress migration-control/media-boundary evidence)", plugins_index)
        self.assertIn("migration-control and public filesystem boundary", integration)
        self.assertIn("WordPress content migration (resumable)", feature)
        for number in range(384, 389):
            row = next(line for line in open_questions.splitlines() if line.startswith(f"| {number} |"))
            with self.subTest(open_question=number):
                self.assertIn("OPEN", row)
        self.assertIn("Treat `MIGRATED` as a starting hypothesis, not completion", maintenance)
        self.assertIn("Do not blindly select `wp_users_to_ezy_admins`", maintenance)



    def test_upstream_recheck_records_exact_release_skill_and_supply_chain_drift(self):
        index = self.read("README.md")
        recheck = self.read("research/upstream-release-recheck-2026-12-13.md")
        skills_index = self.read("skills/README.md")
        runnable_skills = (ROOT / "skills/README.md").read_text(encoding="utf-8")
        open_questions = self.read("open-questions.md")
        lock = (ROOT / "upstream.lock.json").read_text(encoding="utf-8")
        self.assertIn("research/upstream-release-recheck-2026-12-13.md", index)
        for required in [
            "01b9a067318c9bc5674323ef1f090b9ae142e8f4b8c0ebcb27c184ad9df48e7c",
            "137240698b59a4c812dbe8620062f3dfd8f9b3090b0f4921aea936740a2d7e21",
            "`0.0.2` → `0.0.3` | **0 / 0 / 0**",
            "production BOMs, production orders/materials",
            "ezylogin` and `ezymail` on the web lane",
            "533de7cfb64baf2ebaea92a9a6387391c33675c3a7eca9afc8011828b20edf6c",
            "8ae081a90bb8889ae4382cfd9cca3e659c5c958d110f9a8a23916465c871f62e",
            "8a25445115c16650e1a54fcb6efa6664b491704cd21739716ee13cd30ea4f455",
            "259e3e776c830bb246948015f80fa9ff7b605e5660c1ee7b1899e2cf4d891a0a",
            "stable `3.3.2` archive: 20,224,729 bytes",
            "does not adopt new plugin pins",
        ]:
            with self.subTest(required=required):
                self.assertIn(required, recheck)
        self.assertIn("19 skills (2026-12-16)", skills_index)
        self.assertIn("ezyplatform-marketplace-docs", skills_index)
        self.assertIn("ezyplatform-consulting-demo", skills_index)
        self.assertIn("37 upstream Ezy skills", runnable_skills)
        self.assertIn('"1720": ["ezyplatform-marketplace-docs"', lock)
        self.assertIn('"1721": ["ezyplatform-consulting-demo"', lock)
        self.assertIn('"1730": ["ezyplatform-mail-server-setup"', lock)
        self.assertIn("a0928250b05b63753364cba61bb12f5d797b73497a7f3008bba7f722b634e13c", lock)
        self.assertIn('"cli_version": "3.4.0"', lock)
        self.assertIn('"linux/amd64": ["https://releases.agentkit.best/binaries/3.4.0/ak_3.4.0_linux_amd64.tar.gz", "cc9c884a8c6010081d3294e090f1fc5fa7c20dc297b1bdff7660eee11bc06d5f", 21796073]', lock)
        self.assertNotIn('installer_sha256', lock)
        self.assertIn('"engineer": "3.4.0"', lock)
        self.assertIn('"marketing": "3.4.0"', lock)
        installer_recheck = self.read("research/agentkit-3.4.0-upgrade-2026-12-15.md")
        self.assertIn("agentkit-3.4.0-upgrade-2026-12-15.md", index)
        self.assertIn("7aed9c8b5bb40dbbd968164bb30f7c3929d5247a026df0364739620996fa4142", installer_recheck)
        self.assertIn("stable **`3.4.0`**", installer_recheck)
        self.assertIn("ak-react-best-practices", installer_recheck)
        row389 = next(line for line in open_questions.splitlines() if line.startswith("| 389 |"))
        self.assertIn("PARTIALLY-ANSWERED-CRITICAL 2026-12-13", row389)
        row390 = next(line for line in open_questions.splitlines() if line.startswith("| 390 |"))
        self.assertIn("PARTIALLY-ANSWERED-RUNTIME 2026-12-13", row390)
        for number in range(391, 393):
            row = next(line for line in open_questions.splitlines() if line.startswith(f"| {number} |"))
            with self.subTest(open_question=number):
                self.assertIn("OPEN", row)


    def test_marketplace_release_delta_records_2026_12_15_evidence(self):
        index = self.read("README.md")
        delta = self.read("research/marketplace-release-delta-2026-12-15.md")
        machine = self.read("research/marketplace-release-delta-2026-12-15.json")
        open_questions = self.read("open-questions.md")
        mail_server = self.read("plugins/mail-server.md")
        task = self.read("plugins/task.md")
        ecommerce = self.read("plugins/ecommerce.md")
        ezycrm = self.read("plugins/ezycrm.md")
        ezychat = self.read("plugins/ezychat.md")
        ezyerp = self.read("plugins/ezyerp.md")
        self.assertIn("research/marketplace-release-delta-2026-12-15.md", index)
        self.assertIn("research/marketplace-release-delta-2026-12-15.json", index)
        for required in [
            "`GET /api/v1/market/items?limit=100&lang=en` returned **66** items",
            "b2572077458627bedc6286cb6d939322c69c8e49367a4766eba8c1193c084355",
            "35fe8f0cef22b02fd37bbdc45272a1c488637ae9c1fd52a175e0363adf993de4",
            "ecommerce → accounting → ezyarticle → ezymail → ezycrm → ezylogin → ezyerp",
            "Do not bulk-update plugin pins",
            "affected submission port 587 but **not** receiving port 25",
            "ezyplatform-disk-space 0.0.1",
        ]:
            with self.subTest(required=required):
                self.assertIn(required, delta)
        self.assertIn('"market_items_count": 66', machine)
        self.assertIn('"mail_server_route_count": 79', machine)
        self.assertIn('"submission_allowlist_affects_port_25": false', machine)
        for number in range(404, 411):
            row = next(line for line in open_questions.splitlines() if line.startswith(f"| {number} |"))
            with self.subTest(open_question=number):
                self.assertIn("OPEN", row)
        self.assertIn("554 5.7.1 Access denied", mail_server)
        self.assertIn("GET /task/api/v1/all-kpi-plans", task)
        self.assertIn("validateDeliverableOrderRecipient", ecommerce)
        self.assertIn("UserGroupMemberRoleModel", ezycrm)
        self.assertIn("/messages/pinned", ezychat)
        self.assertIn("ezyerp_hr_permissions", ezyerp)


    def test_ezyerp_006_deep_dive_records_production_costing_statutory_verdicts(self):
        index = self.read("README.md")
        deep_dive = self.read("research/ezyerp-0.0.6-production-costing-statutory-deep-dive-2026-12-13.md")
        runtime_matrix = self.read("research/ezyerp-0.0.6-runtime-matrix-2026-12-13.json")
        artifact_matrix = self.read("research/ezyerp-0.0.6-parent-artifact-matrix-2026-12-13.json")
        runtime = self.read("research/ezyerp-0.0.6-runtime-crosscheck-2026-12-13.md")
        artifact = self.read("research/ezyerp-0.0.6-parent-artifact-crosscheck-2026-12-13.md")
        plugin = self.read("plugins/ezyerp.md")
        plugins_index = self.read("plugins/README.md")
        open_questions = self.read("open-questions.md")
        maintenance = self.read("maintenance-playbook.md")
        self.assertIn("research/ezyerp-0.0.6-production-costing-statutory-deep-dive-2026-12-13.md", index)
        for required in [
            "01b9a067318c9bc5674323ef1f090b9ae142e8f4b8c0ebcb27c184ad9df48e7c",
            "material `-10`, labor `100`, total `90`",
            "material `-5`, labor `50`, overhead `0`, total `45`",
            "No `MATERIAL_ISSUE` GL source documents existed",
            "quantity became `-1`",
            "fixed/variable overhead split",
            "normal-capacity allocation",
            "fallbackUnitCost",
            "DEVICE NOT APPROVED",
            "unauthenticated synthetic ATTLOG POST returned `OK: 1`",
            "not** claim independent cross-check",
        ]:
            with self.subTest(required=required):
                self.assertIn(required, deep_dive)
        for required in [
            "runtime_confirmed_critical_defect",
            "runtime_confirmed_integrity_defect",
            "runtime_confirmed_security_control_concern",
            "ERPZKPROBE1",
        ]:
            with self.subTest(required=required):
                self.assertIn(required, runtime_matrix)
        for required in [
            "artifact_confirmed_integration_gap",
            "artifact_confirmed_conditional_statutory_deviation",
            "artifact_confirmed_capability_gap",
        ]:
            with self.subTest(required=required):
                self.assertIn(required, artifact_matrix)
        self.assertIn("DONE_WITH_CONCERNS (parent-only)", runtime)
        self.assertIn("DONE_WITH_CONCERNS (parent-only)", artifact)
        self.assertIn("unsafe for production-like Vietnamese inventory/product-costing", plugin)
        self.assertIn("`0.0.6` targeted production/statutory gate", plugins_index)
        for number in range(393, 398):
            row = next(line for line in open_questions.splitlines() if line.startswith(f"| {number} |"))
            with self.subTest(open_question=number):
                self.assertIn("OPEN", row)
        self.assertIn("omitted positive direct material cost", maintenance)
        self.assertIn("isolate ZK_PUSH devices at network level", maintenance)

    def test_ezyerp_operational_asset_expansion_records_statutory_runtime_verdicts(self):
        index = self.read("README.md")
        deep_dive = self.read("research/ezyerp-0.0.6-operational-asset-statutory-deep-dive-2026-12-13.md")
        runtime_matrix = self.read("research/ezyerp-0.0.6-operational-asset-runtime-matrix-2026-12-13.json")
        artifact_matrix = self.read("research/ezyerp-0.0.6-operational-asset-parent-artifact-matrix-2026-12-13.json")
        runtime = self.read("research/ezyerp-0.0.6-operational-asset-runtime-crosscheck-2026-12-13.md")
        artifact = self.read("research/ezyerp-0.0.6-operational-asset-parent-artifact-crosscheck-2026-12-13.md")
        plugin = self.read("plugins/ezyerp.md")
        plugins_index = self.read("plugins/README.md")
        open_questions = self.read("open-questions.md")
        maintenance = self.read("maintenance-playbook.md")
        feature_matrix = self.read("feature-matrix.md")
        self.assertIn("research/ezyerp-0.0.6-operational-asset-statutory-deep-dive-2026-12-13.md", index)
        for required in [
            "ERROR 1060 (42S21) at line 17: Duplicate column name 'sellable'",
            "resolution=DOCUMENT_CREATED",
            "assetBranchMismatch",
            "usageStatus=PENDING_CONFIRMATION",
            "no operational asset controllers in the web plugin jar",
            "quantity, original cost (`nguyên giá`) and remaining value",
            "byte-identical from `0.0.4` through `0.0.6`",
            "not** claim independent cross-check",
        ]:
            with self.subTest(required=required):
                self.assertIn(required, deep_dive)
        for required in ["ERP006X-R01", "ERP006X-R04", "ERP006X-R06", "runtime-confirmed audit defect"]:
            with self.subTest(required=required):
                self.assertIn(required, runtime_matrix)
        for required in ["artifact_confirmed_release_delta", "artifact_confirmed_audit_defect", "artifact_confirmed_conversion_risk"]:
            with self.subTest(required=required):
                self.assertIn(required, artifact_matrix)
        self.assertIn("DONE_WITH_CONCERNS (parent-only)", runtime)
        self.assertIn("DONE_WITH_CONCERNS (parent-only)", artifact)
        self.assertIn("operational asset expansion", plugin)
        self.assertIn("operational asset/statutory expansion", plugins_index)
        self.assertIn("Operational asset custody/count/lease/document layer", feature_matrix)
        for number in range(399, 403):
            row = next(line for line in open_questions.splitlines() if line.startswith(f"| {number} |"))
            with self.subTest(open_question=number):
                self.assertIn("OPEN", row)
        row394 = next(line for line in open_questions.splitlines() if line.startswith("| 394 |"))
        self.assertIn("duplicate-column conflict", row394)
        self.assertIn("Do not treat an asset-count item marked `DOCUMENT_CREATED` as resolved", maintenance)
        self.assertIn("rejection does not restore asset availability/custody", maintenance)


if __name__ == "__main__":
    unittest.main()
