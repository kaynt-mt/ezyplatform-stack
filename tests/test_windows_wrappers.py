import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class WindowsWrapperTests(unittest.TestCase):
    def test_windows_python_invocation_requires_python_311(self):
        wrapper = (ROOT / "scripts/ezy.ps1").read_text()
        self.assertIn('sys.version_info < (3, 11)', wrapper)
        self.assertIn('function Test-Python311VersionOutput', wrapper)
        self.assertIn("foreach ($name in @('python3', 'python'))", wrapper)
        self.assertIn('Python 3\\.(\\d+)\\.', wrapper)

    def test_posix_entrypoints_fall_back_to_python_when_python3_is_absent(self):
        for relative in ("scripts/ezy", "scripts/up.sh", "scripts/parity.sh", "scripts/sync-agent-skills.sh"):
            script = (ROOT / relative).read_text()
            self.assertIn("for candidate in python3 python", script, relative)
            self.assertIn("sys.version_info < (3, 11)", script, relative)
            self.assertIn('PYTHON="$candidate"', script, relative)
            self.assertIn('"$PYTHON"', script, relative)

    def test_cygwin_bash_uses_cygdrive_script_path(self):
        resolver = (ROOT / "scripts/lib/Resolve-Bash.ps1").read_text()
        invoker = (ROOT / "scripts/lib/Invoke-PosixEntrypoint.ps1").read_text()

        self.assertIn("function Get-BashKind", resolver)
        self.assertIn("return 'cygwin'", resolver)
        self.assertIn("function ConvertTo-CygwinPath", resolver)
        self.assertIn('return "/cygdrive/$drive$rest"', resolver)
        self.assertIn("$res.Kind -eq 'cygwin'", invoker)
        self.assertIn("ConvertTo-CygwinPath $scriptWindows", invoker)

    def test_ezy_wrapper_invokes_python_natively_on_windows(self):
        wrapper = (ROOT / "scripts/ezy.ps1").read_text()

        self.assertIn("project paths stay native", wrapper)
        self.assertIn("Get-Command py", wrapper)
        self.assertIn("Get-Command $name", wrapper)
        self.assertIn("function Test-PythonInvocation", wrapper)
        self.assertIn("'scripts\\ezy_runner.py'", wrapper)
        self.assertIn("$pythonArgs = $python.Prefix + @('-I', $runner, $repoRoot) + $args", wrapper)
        self.assertIn("@('update', 'upgrade', 'uninstall')", wrapper)
        self.assertIn("this stack pins the CLI", wrapper)

    def test_ezy_wrapper_has_posix_fallback_only_without_windows_python(self):
        wrapper = (ROOT / "scripts/ezy.ps1").read_text()

        self.assertIn("Invoke-PosixEntrypoint.ps1", wrapper)
        self.assertIn("function Get-ProjectTargetIndex", wrapper)
        self.assertIn("$valueOptions = @('--mode', '--admin-url', '--site')", wrapper)
        self.assertIn("[AllowEmptyCollection()]", wrapper)
        self.assertIn("$matchingValueOptions", wrapper)
        self.assertIn("if ($CommandArgs[0] -eq 'check')", wrapper)
        self.assertIn("ConvertTo-FallbackProjectPath $args[$projectTargetIndex] $res.Kind", wrapper)
        self.assertIn("Join-Path (Get-Location).Path $path", wrapper)
        self.assertIn("ConvertTo-WslPath $fullPath", wrapper)
        self.assertIn("return ConvertTo-MsysPath $fullPath", wrapper)
        self.assertIn("function Test-PosixPythonAvailable", wrapper)
        self.assertIn("Test-WslAvailable", wrapper)
        self.assertIn("ConvertTo-CygwinPath $fullPath", wrapper)
        self.assertIn("Invoke-PosixScript -ScriptName 'ezy'", wrapper)
        self.assertIn("-BashResolution $res", wrapper)
        self.assertLess(wrapper.index("if ($python)"), wrapper.index("Invoke-PosixScript -ScriptName 'ezy'"))


if __name__ == "__main__":
    unittest.main()
