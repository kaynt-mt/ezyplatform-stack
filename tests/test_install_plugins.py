import base64
import importlib.util
import json
import unittest
from graphlib import TopologicalSorter
from pathlib import Path
from unittest import mock

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "install-plugins.py"
SPEC = importlib.util.spec_from_file_location("install_plugins", SCRIPT)
INSTALL_PLUGINS = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(INSTALL_PLUGINS)


MANIFEST = {
    "ezyarticle": ("1.5.8", "1.5.8", ["admin-plugin", "web-plugin", "socket-plugin"]),
    "ezymail": ("0.3.4", "0.3.4", ["admin-plugin", "web-plugin"]),
    "ezylogin": ("0.4.9", "0.4.9", ["admin-plugin", "web-plugin"]),
    "ezysupport": ("0.6.4", "0.6.4", ["admin-plugin", "web-plugin"]),
    "freestyle": ("0.3.0", "0.3.0", ["admin-plugin", "theme"]),
}


# Manifest mirroring the real pinned closure of meeting 0.0.1 and ezyblog 0.1.1 on
# core 1.6.3, derived from the observed module.properties dependencies:
#   meeting admin-plugin -> ecommerce,ezychat ; web-plugin -> ezyaccount,ezychat,ezylogin
#   ezyblog theme        -> ezyarticle
MEETING_EZYBLOG_MANIFEST = {
    "ezyarticle": ("1.5.8", "1.5.8", ["admin-plugin", "web-plugin", "socket-plugin"]),
    "ecommerce": ("1.5.9", "1.5.9", ["admin-plugin", "web-plugin", "socket-plugin"]),
    "ezyaccount": ("0.2.4", "0.2.4", ["admin-plugin", "web-plugin"]),
    "ezychat": ("0.3.9", "0.3.9", ["admin-plugin", "web-plugin", "socket-plugin", "socket-app"]),
    "ezylogin": ("0.4.9", "0.4.9", ["admin-plugin", "web-plugin"]),
    "ezymail": ("0.3.4", "0.3.4", ["admin-plugin", "web-plugin"]),
    "meeting": ("0.0.1", "0.0.1", ["admin-plugin", "web-plugin"]),
    "ezyblog": ("0.1.1", "0.1.1", ["theme"]),
    "welcome": None,  # core default theme; intentionally absent from the marketplace manifest
}


class ParseOnlyTests(unittest.TestCase):
    def test_accepts_comma_separated_tested_plugins(self):
        self.assertEqual(
            INSTALL_PLUGINS.parse_only(" ezylogin, ezymail ", MANIFEST),
            ["ezylogin", "ezymail"],
        )

    def test_rejects_empty_duplicate_and_unknown_names(self):
        for value, pattern in [
            ("", "at least one"),
            ("ezylogin,ezylogin", "duplicate"),
            ("ezylogin,unknown", "unknown tested plugin"),
        ]:
            with self.subTest(value=value), self.assertRaisesRegex(ValueError, pattern):
                INSTALL_PLUGINS.parse_only(value, MANIFEST)


class SelectedPluginsTests(unittest.TestCase):
    def test_none_selects_the_default_manifest(self):
        self.assertEqual(INSTALL_PLUGINS.selected_plugins(None, MANIFEST), list(MANIFEST))

    def test_blocks_semi_theme_on_1_6_3(self):
        manifest_with_semi = {**MANIFEST, "semi-theme": ("1.0.2", "1.0.1", ["admin-plugin"])}
        self.assertNotIn("semi-theme", INSTALL_PLUGINS.selected_plugins(None, manifest_with_semi))
        with self.assertRaisesRegex(ValueError, "blocked on EzyPlatform 1.6.3.*semi-theme"):
            INSTALL_PLUGINS.parse_only("semi-theme", manifest_with_semi)

    def test_empty_value_is_rejected_instead_of_selecting_the_manifest(self):
        with self.assertRaisesRegex(ValueError, "at least one"):
            INSTALL_PLUGINS.selected_plugins("", MANIFEST)


class AddRequestedThemeTests(unittest.TestCase):
    def test_adds_a_requested_marketplace_theme_to_the_install_set(self):
        self.assertEqual(
            INSTALL_PLUGINS.add_requested_theme(["ezylogin"], "freestyle", MANIFEST),
            ["ezylogin", "freestyle"],
        )

    def test_does_not_duplicate_a_theme_or_add_the_core_welcome_theme(self):
        self.assertEqual(
            INSTALL_PLUGINS.add_requested_theme(["ezylogin", "freestyle"], "freestyle", MANIFEST),
            ["ezylogin", "freestyle"],
        )
        self.assertEqual(
            INSTALL_PLUGINS.add_requested_theme(["ezylogin"], "welcome", MANIFEST),
            ["ezylogin"],
        )


class InstallVersionRefreshTests(unittest.TestCase):
    def test_mismatched_installed_version_is_updated_through_cli(self):
        old = {"admin-plugin": {"version": "0.4.8", "dependencies": "ezyarticle,ezymail"}}
        new = {"admin-plugin": {"version": "0.4.9", "dependencies": "ezyarticle,ezymail"}}
        with mock.patch.object(INSTALL_PLUGINS, "modules", side_effect=[old, new]), \
             mock.patch.object(INSTALL_PLUGINS, "check_release") as check_release, \
             mock.patch.object(INSTALL_PLUGINS, "run", side_effect=["", ""]) as run:
            dependencies = INSTALL_PLUGINS.install(
                "ezylogin", "0.4.9", "0.4.9", ["admin-plugin"], "http://admin", None
            )
        self.assertEqual(dependencies, {"ezyarticle", "ezymail"})
        check_release.assert_called_once_with("ezylogin", "0.4.9")
        self.assertEqual(run.call_count, 2)
        self.assertIn("update-modules admin-plugin ezylogin", run.call_args.kwargs["input"])

    def test_matching_installed_version_does_not_update(self):
        current = {"admin-plugin": {"version": "0.4.9", "dependencies": "ezyarticle"}}
        with mock.patch.object(INSTALL_PLUGINS, "modules", return_value=current), \
             mock.patch.object(INSTALL_PLUGINS, "check_release") as check_release, \
             mock.patch.object(INSTALL_PLUGINS, "run") as run:
            dependencies = INSTALL_PLUGINS.install(
                "ezylogin", "0.4.9", "0.4.9", ["admin-plugin"], "http://admin", None
            )
        self.assertEqual(dependencies, {"ezyarticle"})
        check_release.assert_not_called()
        run.assert_not_called()

    def test_staged_updates_block_plugin_refresh(self):
        old = {"admin-plugin": {"version": "0.4.8", "dependencies": ""}}
        with mock.patch.object(INSTALL_PLUGINS, "modules", return_value=old), \
             mock.patch.object(INSTALL_PLUGINS, "check_release"), \
             mock.patch.object(INSTALL_PLUGINS, "run", return_value="upload/modules/admin-plugin/other.jar"):
            with self.assertRaisesRegex(ValueError, "staged module updates already exist"):
                INSTALL_PLUGINS.install("ezylogin", "0.4.9", "0.4.9", ["admin-plugin"], "http://admin", None)


class InstallClosureTests(unittest.TestCase):
    def install_closure(self, names, dependencies):
        def install(name, release, version, kinds, admin, opener):
            self.assertEqual(release, MANIFEST[name][0])
            self.assertEqual(version, MANIFEST[name][1])
            self.assertEqual(kinds, MANIFEST[name][2])
            self.assertIsNone(admin)
            self.assertIsNone(opener)
            return dependencies[name]

        with mock.patch.object(INSTALL_PLUGINS, "install", side_effect=install) as installer:
            graph = INSTALL_PLUGINS.install_closure(MANIFEST, names, None, None)
        return graph, [call.args[0] for call in installer.call_args_list]

    def test_installs_transitive_dependency_closure(self):
        graph, calls = self.install_closure(["ezylogin"], {
            "ezyarticle": set(),
            "ezymail": {"ezyarticle"},
            "ezylogin": {"ezyarticle", "ezymail"},
        })

        self.assertEqual(set(graph), {"ezylogin", "ezymail", "ezyarticle"})
        self.assertCountEqual(calls, ["ezylogin", "ezymail", "ezyarticle"])
        order = list(TopologicalSorter(graph).static_order())
        self.assertLess(order.index("ezymail"), order.index("ezylogin"))
        self.assertLess(order.index("ezyarticle"), order.index("ezymail"))

    def test_does_not_install_a_requested_dependency_twice(self):
        graph, calls = self.install_closure(["ezylogin", "ezymail"], {
            "ezyarticle": set(),
            "ezymail": {"ezyarticle"},
            "ezylogin": {"ezyarticle", "ezymail"},
        })

        self.assertEqual(set(graph), {"ezylogin", "ezymail", "ezyarticle"})
        self.assertEqual(len(calls), len(set(calls)))

    def test_rejects_dependencies_outside_the_tested_set(self):
        with self.assertRaisesRegex(ValueError, "ezylogin: dependencies outside the tested set: custom-plugin"):
            self.install_closure(["ezylogin"], {"ezylogin": {"custom-plugin"}})


class MeetingDependencyClosureTests(unittest.TestCase):
    """Meeting 0.0.1 transitive closure derived from the observed module.properties.

    admin-plugin dependencies=ecommerce,ezychat
    web-plugin   dependencies=ezyaccount,ezychat,ezylogin
    """

    # Observed transitive dependencies of the meeting closure members. Only the
    # edges relevant to topological ordering are needed; unlisted members are
    # treated as dependency-free leaves.
    DEPENDENCIES = {
        "meeting": {"ecommerce", "ezychat", "ezyaccount", "ezylogin"},
        "ecommerce": {"ezyarticle"},
        "ezychat": {"ezyarticle", "ezymail"},
        "ezyaccount": {"ezyarticle"},
        "ezylogin": {"ezyarticle", "ezymail"},
        "ezymail": {"ezyarticle"},
        "ezyarticle": set(),
    }

    def install_closure(self, names):
        manifest = {k: v for k, v in MEETING_EZYBLOG_MANIFEST.items() if v is not None}

        def install(name, release, version, kinds, admin, opener):
            self.assertEqual((release, version, kinds), manifest[name])
            return self.DEPENDENCIES.get(name, set())

        with mock.patch.object(INSTALL_PLUGINS, "install", side_effect=install) as installer:
            graph = INSTALL_PLUGINS.install_closure(manifest, names, None, None)
        return graph, [call.args[0] for call in installer.call_args_list]

    def test_meeting_closure_includes_exactly_the_observed_transitive_set(self):
        graph, calls = self.install_closure(["meeting"])

        expected = {"meeting", "ecommerce", "ezychat", "ezyaccount", "ezylogin", "ezymail", "ezyarticle"}
        self.assertEqual(set(graph), expected)
        self.assertEqual(len(calls), len(set(calls)), "each plugin installed exactly once")

    def test_meeting_union_of_direct_dependencies_matches_module_properties(self):
        # The union of dependencies declared across meeting's two modules.
        graph, _ = self.install_closure(["meeting"])
        self.assertEqual(graph["meeting"], {"ecommerce", "ezychat", "ezyaccount", "ezylogin"})

    def test_meeting_topological_order_places_dependencies_before_dependants(self):
        graph, _ = self.install_closure(["meeting"])
        order = list(TopologicalSorter(graph).static_order())

        # Direct dependencies of meeting must precede it.
        for dependency in ("ecommerce", "ezychat", "ezyaccount", "ezylogin"):
            self.assertLess(order.index(dependency), order.index("meeting"), dependency)
        # ezyarticle is a transitive leaf dependency of the whole graph.
        for dependant in ("ecommerce", "ezychat", "ezyaccount", "ezylogin", "ezymail"):
            self.assertLess(order.index("ezyarticle"), order.index(dependant), dependant)
        self.assertLess(order.index("ezymail"), order.index("ezychat"))
        self.assertLess(order.index("ezymail"), order.index("ezylogin"))

    def test_meeting_direct_dependencies_are_all_inside_the_tested_set(self):
        # install_closure must not raise "dependencies outside the tested set"
        # for meeting's observed dependency union on the pinned 1.6.3 manifest.
        try:
            self.install_closure(["meeting"])
        except ValueError as error:
            self.fail(f"meeting closure raised unexpectedly: {error}")


class TaskDependencyClosureTests(unittest.TestCase):
    """Task 0.0.1 transitive closure derived from the observed module.properties.

    admin-plugin dependencies=ecommerce,ezymarketing
    web-plugin   dependencies=(none)

    The packaged dependencies.xml additionally pins ezyrating at build time, and one
    EzyMarketing bean requires the EzyRating VisitorSession entity at runtime, so a
    clean-boot closure includes ezyrating alongside task.
    """

    TASK_MANIFEST = {
        "task": ("0.0.1", "0.0.1", ["admin-plugin", "web-plugin"]),
        "ecommerce": ("1.5.9", "1.5.9", ["admin-plugin", "web-plugin", "socket-plugin"]),
        "ezymarketing": ("0.3.8", "0.3.8", ["admin-plugin", "web-plugin"]),
        "ezysupport": ("0.6.4", "0.6.4", ["admin-plugin", "web-plugin"]),
        "ezymail": ("0.3.4", "0.3.4", ["admin-plugin", "web-plugin"]),
        "ezyarticle": ("1.5.8", "1.5.8", ["admin-plugin", "web-plugin", "socket-plugin"]),
        "ezyrating": ("0.4.6", "0.4.6", ["admin-plugin", "web-plugin"]),
    }

    # Observed transitive dependencies of the task closure members. Only the edges
    # relevant to topological ordering are needed; unlisted members are treated as
    # dependency-free leaves.
    DEPENDENCIES = {
        "task": {"ecommerce", "ezymarketing"},
        "ezymarketing": {"ecommerce", "ezyarticle", "ezymail", "ezysupport"},
        "ezysupport": {"ezyarticle", "ezymail"},
        "ecommerce": {"ezyarticle"},
        "ezymail": {"ezyarticle"},
        "ezyrating": {"ezyarticle"},
        "ezyarticle": set(),
    }

    def install_closure(self, names):
        def install(name, release, version, kinds, admin, opener):
            self.assertEqual((release, version, kinds), self.TASK_MANIFEST[name])
            return self.DEPENDENCIES.get(name, set())

        with mock.patch.object(INSTALL_PLUGINS, "install", side_effect=install) as installer:
            graph = INSTALL_PLUGINS.install_closure(self.TASK_MANIFEST, names, None, None)
        return graph, [call.args[0] for call in installer.call_args_list]

    def test_task_closure_includes_exactly_the_observed_transitive_set(self):
        graph, calls = self.install_closure(["task"])

        expected = {"task", "ecommerce", "ezymarketing", "ezysupport", "ezymail", "ezyarticle"}
        self.assertEqual(set(graph), expected)
        self.assertEqual(len(calls), len(set(calls)), "each plugin installed exactly once")
        self.assertNotIn("ezyrating", set(graph), "minimal closure does not pull in ezyrating")

    def test_task_union_of_direct_dependencies_matches_module_properties(self):
        # The union of dependencies declared across task's two modules.
        graph, _ = self.install_closure(["task"])
        self.assertEqual(graph["task"], {"ecommerce", "ezymarketing"})

    def test_task_ezyrating_closure_includes_ezyrating_for_a_clean_boot(self):
        # --only task,ezyrating pulls in ezyrating plus task's transitive closure.
        graph, calls = self.install_closure(["task", "ezyrating"])

        expected = {"task", "ezyrating", "ecommerce", "ezymarketing", "ezysupport", "ezymail", "ezyarticle"}
        self.assertEqual(set(graph), expected)
        self.assertEqual(len(calls), len(set(calls)), "each plugin installed exactly once")

    def test_task_topological_order_places_dependencies_before_dependants(self):
        graph, _ = self.install_closure(["task", "ezyrating"])
        order = list(TopologicalSorter(graph).static_order())

        # Direct dependencies of task must precede it.
        for dependency in ("ecommerce", "ezymarketing"):
            self.assertLess(order.index(dependency), order.index("task"), dependency)
        # ezyarticle is a transitive leaf dependency of the whole graph.
        for dependant in ("ecommerce", "ezymarketing", "ezysupport", "ezymail", "ezyrating"):
            self.assertLess(order.index("ezyarticle"), order.index(dependant), dependant)
        self.assertLess(order.index("ezymail"), order.index("ezymarketing"))
        self.assertLess(order.index("ezysupport"), order.index("ezymarketing"))
        self.assertLess(order.index("ezymail"), order.index("ezysupport"))

    def test_task_direct_dependencies_are_all_inside_the_tested_set(self):
        # install_closure must not raise "dependencies outside the tested set"
        # for task's observed dependency union on the pinned 1.6.3 manifest.
        try:
            self.install_closure(["task", "ezyrating"])
        except ValueError as error:
            self.fail(f"task closure raised unexpectedly: {error}")


class EzyblogThemeTests(unittest.TestCase):
    """ezyblog 0.1.1 is a standalone theme-only package (kinds == ["theme"])."""

    def marketplace_manifest(self):
        return {k: v for k, v in MEETING_EZYBLOG_MANIFEST.items() if v is not None}

    def test_ezyblog_is_a_theme_only_marketplace_entry(self):
        manifest = self.marketplace_manifest()
        self.assertEqual(manifest["ezyblog"], ("0.1.1", "0.1.1", ["theme"]))
        self.assertNotIn("admin-plugin", manifest["ezyblog"][2])
        self.assertNotIn("web-plugin", manifest["ezyblog"][2])

    def test_ezyblog_appears_in_theme_choices(self):
        # mirrors main(): themes = [name for ... if "theme" in kinds]
        manifest = self.marketplace_manifest()
        themes = [name for name, (_, _, kinds) in manifest.items() if "theme" in kinds]
        choices = ["welcome", *themes]
        self.assertIn("ezyblog", choices)
        self.assertIn("welcome", choices)

    def test_theme_choice_transition_includes_welcome_and_ezyblog(self):
        # Both directions of the QA flow must be valid --theme values.
        manifest = self.marketplace_manifest()
        themes = [name for name, (_, _, kinds) in manifest.items() if "theme" in kinds]
        choices = {"welcome", *themes}
        self.assertTrue({"welcome", "ezyblog"}.issubset(choices))

    def test_only_ezyblog_without_theme_requests_no_theme_activation(self):
        # add_requested_theme leaves the install set unchanged when no --theme is
        # passed, and activate() must not be asked to switch themes (theme=None).
        manifest = self.marketplace_manifest()
        names = INSTALL_PLUGINS.add_requested_theme(["ezyblog"], None, manifest)
        self.assertEqual(names, ["ezyblog"])

    def test_requested_ezyblog_theme_is_added_to_the_install_set(self):
        manifest = self.marketplace_manifest()
        self.assertEqual(
            INSTALL_PLUGINS.add_requested_theme(["ezyarticle"], "ezyblog", manifest),
            ["ezyarticle", "ezyblog"],
        )

    def test_welcome_theme_is_not_added_to_the_install_set(self):
        # welcome is the core theme (absent from the marketplace manifest), so
        # switching back to it must not trigger a marketplace install.
        manifest = self.marketplace_manifest()
        self.assertEqual(
            INSTALL_PLUGINS.add_requested_theme(["ezyblog"], "welcome", manifest),
            ["ezyblog"],
        )


class ActivateThemeSwitchTests(unittest.TestCase):
    """Exercise activate() post-checks for the welcome <-> ezyblog transitions.

    activate() reads active modules before/after and shells out to the cli; both
    are mocked here so we can assert the exact theme activation contract.
    """

    def marketplace_manifest(self):
        return {k: v for k, v in MEETING_EZYBLOG_MANIFEST.items() if v is not None}

    def run_activate(self, before, after, order, theme):
        manifest = self.marketplace_manifest()
        states = [before, after]
        with mock.patch.object(INSTALL_PLUGINS, "active_modules", side_effect=states), \
             mock.patch.object(INSTALL_PLUGINS, "clear_stale_themes", return_value=set()), \
             mock.patch.object(INSTALL_PLUGINS, "run"):
            INSTALL_PLUGINS.activate(manifest, order, theme)

    def empty_active(self, themes):
        active = {kind: set() for kind in INSTALL_PLUGINS.FOLDERS}
        active["theme"] = set(themes)
        return active

    def test_activate_without_theme_keeps_welcome_active(self):
        # Simulates `--only ezyblog` with no --theme: no theme switch is requested,
        # so welcome stays active and activate() must not fail its post-check.
        before = self.empty_active({"welcome"})
        after = self.empty_active({"welcome"})
        # No exception means the post-check accepted the untouched welcome theme.
        self.run_activate(before, after, order=["ezyblog"], theme=None)

    def test_activate_ezyblog_requires_exactly_ezyblog_active(self):
        before = self.empty_active({"welcome"})
        after = self.empty_active({"ezyblog"})
        self.run_activate(before, after, order=["ezyblog"], theme="ezyblog")

    def test_activate_ezyblog_fails_if_welcome_still_active(self):
        before = self.empty_active({"welcome"})
        after = self.empty_active({"welcome", "ezyblog"})  # welcome not deactivated
        with self.assertRaisesRegex(ValueError, "activation failed"):
            self.run_activate(before, after, order=["ezyblog"], theme="ezyblog")

    def test_activate_welcome_restores_cleanly_from_ezyblog(self):
        # Simulates `--theme welcome`: ezyblog is deactivated and welcome becomes
        # the single active theme.
        before = self.empty_active({"ezyblog"})
        after = self.empty_active({"welcome"})
        self.run_activate(before, after, order=["ezyblog"], theme="welcome")

    def test_activate_welcome_fails_if_ezyblog_still_active(self):
        before = self.empty_active({"ezyblog"})
        after = self.empty_active({"ezyblog"})  # restore failed; welcome never activated
        with self.assertRaisesRegex(ValueError, "activation failed"):
            self.run_activate(before, after, order=["ezyblog"], theme="welcome")


class BrowserAuthFixtureTests(unittest.TestCase):
    def test_sql_seeds_pages_marker_and_local_activation_setting(self):
        sql = INSTALL_PLUGINS.browser_auth_sql()

        for slug in ("login", "register"):
            self.assertIn(f"'{slug}'", sql)
            self.assertIn(f'data-stack-auth-page="{slug}"'.encode().hex(), sql)
        self.assertIn("ezylogin_activation_required", sql)
        self.assertIn("BOOLEAN", sql)
        self.assertIn(INSTALL_PLUGINS.BROWSER_AUTH_MARKER, sql)
        self.assertIn("START TRANSACTION", sql)
        self.assertIn("COMMIT", sql)

    def test_validate_rejects_existing_unowned_pages(self):
        with self.assertRaisesRegex(ValueError, "/login already exists"):
            INSTALL_PLUGINS.validate_browser_auth_rows([
                ("login", "PAGE", ""),
                ("register", "PAGE", INSTALL_PLUGINS.BROWSER_AUTH_MARKER),
            ])
        with self.assertRaisesRegex(ValueError, "/Login already exists"):
            INSTALL_PLUGINS.validate_browser_auth_rows([
                ("Login", "PAGE", ""),
            ])

    def test_validate_accepts_missing_or_fixture_owned_pages(self):
        INSTALL_PLUGINS.validate_browser_auth_rows([])
        INSTALL_PLUGINS.validate_browser_auth_rows([
            ("login", "PAGE", INSTALL_PLUGINS.BROWSER_AUTH_MARKER),
            ("register", "PAGE", INSTALL_PLUGINS.BROWSER_AUTH_MARKER),
        ])

    def test_page_errors_require_fixture_and_api_endpoint(self):
        body = 'data-stack-auth-page="login" /ezylogin/api/v1/login'

        self.assertEqual(INSTALL_PLUGINS.browser_auth_page_errors("/login", body), [])
        self.assertEqual(len(INSTALL_PLUGINS.browser_auth_page_errors("/login", "Not found")), 2)

    def test_fixture_verification_requires_the_original_callback_in_rendered_login(self):
        responses = [
            (200, 'data-stack-auth-page="login" /ezylogin/api/v1/login'),
            (200, 'data-stack-auth-page="register" /ezylogin/api/v1/register'),
            (200, '{"activationRequired":false}'),
            (200, '<span id="stack-login-return" data-return-url="/wrong-path"></span>'),
        ]
        with mock.patch.object(INSTALL_PLUGINS, "fetch_text", side_effect=responses):
            with self.assertRaisesRegex(ValueError, "login return URL"):
                INSTALL_PLUGINS.verify_browser_auth_fixture("http://127.0.0.1:8080")

    def test_fixture_verification_probes_login_with_a_path_and_query(self):
        class ReadableResponse:
            def __enter__(self):
                return self

            def __exit__(self, *args):
                pass

            def read(self):
                return self.body

        responses = [
            b'data-stack-auth-page="login" /ezylogin/api/v1/login',
            b'data-stack-auth-page="register" /ezylogin/api/v1/register',
            b'{"activationRequired":false}',
            b'<span id="stack-login-return" data-return-url="/__stack_login_return_probe?view=queue&amp;from=qa%20deck"></span>',
        ]

        def respond(*args, **kwargs):
            response = ReadableResponse()
            response.status = 200
            response.body = responses.pop(0)
            return response

        with mock.patch.object(INSTALL_PLUGINS, "urlopen", side_effect=respond) as urlopen:
            INSTALL_PLUGINS.verify_browser_auth_fixture("http://127.0.0.1:8080")
        probe = urlopen.call_args.args[0]
        self.assertEqual(probe.full_url, "http://127.0.0.1:8080/login")
        name, cookie = probe.get_header("Cookie").split("=", 1)
        self.assertEqual(name, "ezyRedirectAttributes")
        self.assertEqual(json.loads(base64.b64decode(cookie)), {
            "callbackUri": "/__stack_login_return_probe?view=queue&from=qa%20deck",
        })

    def test_login_return_bridge_is_scoped_to_the_fixture_and_idempotent(self):
        source = '<th:block layout:fragment="content">original contents</th:block>'
        template = INSTALL_PLUGINS.browser_auth_theme_template(source)

        self.assertIn('id="stack-login-return"', template)
        self.assertIn("page.slug == 'login'", template)
        self.assertIn("'stack-login-form'", template)
        self.assertIn('th:attr="data-return-url=${loginCallbackUrl}"', template)
        self.assertIn("original contents", template)
        self.assertEqual(INSTALL_PLUGINS.browser_auth_theme_template(template), template)
        with self.assertRaisesRegex(ValueError, "EzyArticle page content fragment"):
            INSTALL_PLUGINS.browser_auth_theme_template("<body>Unknown template</body>")

    def test_freestyle_header_gates_only_the_guest_pages_and_renders_a_logout_form(self):
        source = """<ul>
    <li class="nav-item" th:each="pageMeta, iterator : ${pageMetas}">
        <a th:href="${pageMeta.url}">[[${pageMeta.title}]]</a>
    </li>
    <li th:if="${webLanguages.size() > 1}" class="language-dropdown">Languages</li>
</ul>"""
        template = INSTALL_PLUGINS.browser_auth_freestyle_header(source)

        self.assertIn('th:each="pageMeta, iterator : ${pageMetas}"', template)
        self.assertIn(
            'th:if="${loggedIn != true || '
            "(pageMeta.slug != 'login' && pageMeta.slug != 'register')"
            '}"',
            template,
        )
        self.assertIn('<a th:href="${pageMeta.url}">[[${pageMeta.title}]]</a>', template)
        self.assertIn('<li class="nav-item" th:if="${loggedIn == true}">', template)
        self.assertIn('<form action="/logout" method="post">', template)
        self.assertIn('class="language-dropdown">Languages</li>', template)
        self.assertEqual(INSTALL_PLUGINS.browser_auth_freestyle_header(template), template)

    def test_freestyle_header_rejects_an_unrecognized_template(self):
        with self.assertRaisesRegex(ValueError, "standard Freestyle header template"):
            INSTALL_PLUGINS.browser_auth_freestyle_header("<nav>Unexpected header</nav>")


if __name__ == "__main__":
    unittest.main()
