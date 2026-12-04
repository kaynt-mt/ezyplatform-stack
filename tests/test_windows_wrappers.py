import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class WindowsWrapperTests(unittest.TestCase):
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
        invoker = (ROOT / "scripts/lib/Invoke-PosixEntrypoint.ps1").read_text()

        self.assertIn("keeps Windows paths native", wrapper)
        self.assertIn("Get-Command py", wrapper)
        self.assertIn("Get-Command $name", wrapper)
        self.assertIn("'scripts\\ezy_runner.py'", wrapper)
        self.assertIn("$pythonArgs = $pythonPrefix + @('-I', $runner, $repoRoot) + $args", wrapper)
        self.assertNotIn("Invoke-PosixScript", wrapper)
        self.assertNotIn("ConvertTo-PosixArgument", invoker)
        self.assertNotIn("ConvertWindowsPathArguments", invoker)


if __name__ == "__main__":
    unittest.main()
