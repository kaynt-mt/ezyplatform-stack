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

    def test_ezy_forwards_windows_style_project_paths_as_posix_paths(self):
        wrapper = (ROOT / "scripts/ezy.ps1").read_text()
        invoker = (ROOT / "scripts/lib/Invoke-PosixEntrypoint.ps1").read_text()

        self.assertIn("-ConvertWindowsPathArguments", wrapper)
        self.assertIn("function Test-WindowsPathArgument", invoker)
        self.assertIn("$Value -match '^\\.{1,2}[\\\\/]'", invoker)
        self.assertIn("[System.IO.Path]::GetFullPath($path)", invoker)
        self.assertIn("'wsl' { return ConvertTo-WslPath $fullPath }", invoker)
        self.assertIn("'cygwin' { return ConvertTo-CygwinPath $fullPath }", invoker)
        self.assertIn("default { return ConvertTo-MsysPath $fullPath }", invoker)
        self.assertIn("$wslArgs = @('-e', 'bash', $scriptPosix) + $forwardedArguments", invoker)
        self.assertIn("$Arguments[0] -eq 'new'", invoker)
        self.assertIn("-not $path.StartsWith('\\')", invoker)


if __name__ == "__main__":
    unittest.main()
