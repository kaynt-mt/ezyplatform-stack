"""Shared helper for tests that invoke POSIX bash shell scripts.

Shell entry points such as up.sh, parity.sh and the rollback script are written in
POSIX bash. They run natively on macOS and Linux. On Windows they require a real
POSIX bash (Git-Bash or MSYS2/Cygwin); the bare ``bash`` that Windows exposes on
PATH (``C:\\Windows\\System32\\bash.exe``) is the WSL shim, which enters the default
WSL distribution rather than a POSIX userland with the repository tooling, and for
Docker Desktop users that default distribution is the minimal ``docker-desktop``
image that cannot drive the tests at all.

These helpers let each test either:
  * locate a usable bash executable and invoke it explicitly, or
  * skip cleanly when no usable POSIX bash exists on the machine.

The intent is that the suite passes truthfully on all three operating systems:
running the bash-dependent tests where bash genuinely works, and skipping them with
a clear reason where it does not, instead of failing with a misleading
``execvpe(/bin/bash)`` or ``%1 is not a valid Win32 application`` error.
"""

import os
import shutil
import unittest
from pathlib import Path


def _is_wsl_shim(path):
    """True when the bash path is the Windows WSL shim, not a POSIX userland bash."""
    if not path:
        return False
    normalized = path.replace("/", "\\").lower()
    return normalized.endswith("\\windows\\system32\\bash.exe")


def find_git_bash():
    """Return the Git-Bash bash.exe path on Windows, or None when absent."""
    if os.name != "nt":
        return None
    candidates = []
    git = shutil.which("git")
    if git:
        git_root = Path(git).resolve().parent.parent
        candidates.append(git_root / "bin" / "bash.exe")
    for env_var, suffix in (
        ("ProgramFiles", "Git\\bin\\bash.exe"),
        ("ProgramFiles(x86)", "Git\\bin\\bash.exe"),
        ("LOCALAPPDATA", "Programs\\Git\\bin\\bash.exe"),
    ):
        base = os.environ.get(env_var)
        if base:
            candidates.append(Path(base) / suffix)
    for candidate in candidates:
        if candidate.is_file():
            return str(candidate)
    return None


def find_posix_bash():
    """Return a bash executable that provides a real POSIX userland, or None.

    Preference order mirrors the runtime wrappers: Git-Bash first (predictable
    MSYS2 environment), then any bash on PATH that is not the WSL shim. On macOS
    and Linux the system ``bash`` is returned as-is.
    """
    if os.name != "nt":
        bash = shutil.which("bash")
        return bash if bash else None
    git_bash = find_git_bash()
    if git_bash:
        return git_bash
    bash = shutil.which("bash")
    if bash and not _is_wsl_shim(bash):
        return bash
    return None


def bash_available():
    """True when a usable POSIX bash exists on this machine."""
    return find_posix_bash() is not None


def require_bash(test_case):
    """unittest skip decorator factory: skip unless a usable POSIX bash exists."""
    return unittest.skipIf(
        not bash_available(),
        "Requires a POSIX bash (Git-Bash on Windows, or system bash on macOS/Linux)",
    )


# A single precomputed decorator for the common case. Usage:
#   @posixbash.requires_bash
#   class RuntimeVersionTests(unittest.TestCase): ...
requires_bash = unittest.skipIf(
    not bash_available(),
    "Requires a POSIX bash (Git-Bash on Windows, or system bash on macOS/Linux)",
)

# Skip decorator for tests that exercise POSIX-*native* orchestration semantics and
# therefore cannot run truthfully even under Git-Bash/MSYS on Windows. Verified root
# cause: such tests pass Windows paths to embedded CPython (which needs ``C:\\...``
# form) while their shell-script mocks need MSYS paths (``/c/...``) for ``basename``
# and PATH shadowing to work — the two representations are irreconcilable in one
# invocation, and Windows CPython inside MSYS reports os.path.exists('/c/...') == False.
# These tests are fully covered in the POSIX container CI lane, so they skip on Windows.
requires_posix_native = unittest.skipIf(
    os.name == "nt",
    "POSIX-native orchestration test; runs in the POSIX container lane "
    "(Windows CPython cannot resolve MSYS /c/... paths used by the shell mocks)",
)


def to_msys_path(path):
    """Convert a Windows path to MSYS2/Git-Bash form; pass POSIX paths through.

    ``D:\\work\\bin`` becomes ``/d/work/bin``. On macOS/Linux the input is already
    POSIX and is returned unchanged. Used to build PATH entries that a Git-Bash
    subprocess interprets as separate directories rather than one opaque string.
    """
    if os.name != "nt":
        return str(path)
    text = str(path).replace("\\", "/")
    if len(text) >= 2 and text[1] == ":":
        drive = text[0].lower()
        return "/" + drive + text[2:]
    return text


def build_posix_path_env(prepend_dirs, base_path=None):
    """Build a PATH value with ``prepend_dirs`` first, joined with ``:``.

    On macOS/Linux this is a correct POSIX PATH. On Windows it produces MSYS-form
    entries, but see the note in ``build_bash_invocation``: passing PATH through the
    process environment is NOT sufficient to override commands on Windows, because
    Git-Bash reorders PATH at shell startup. Prefer ``build_bash_invocation`` for
    invoking scripts that rely on mock executables shadowing real ones.
    """
    base = os.environ.get("PATH", "") if base_path is None else base_path
    dirs = [to_msys_path(d) for d in prepend_dirs]
    if os.name == "nt":
        return ":".join(dirs) + ":" + base if base else ":".join(dirs)
    return ":".join(dirs + ([base] if base else []))


def _sh_single_quote(text):
    return "'" + str(text).replace("'", "'\\''") + "'"


def build_bash_invocation(script, args=(), prepend_path_dirs=()):
    """Return a ``[bash, "-c", ...]`` argv that runs ``script`` with mock PATH control.

    Why this exists: on Windows, Git-Bash reorders PATH at startup, so a PATH passed
    through the subprocess environment does NOT reliably shadow system commands such
    as ``git`` or ``docker`` — ``/mingw64/bin`` is placed ahead of the inherited
    entries. Verified experimentally: exporting PATH *inside* the bash command line
    is the only reliable way to make mock executables win.

    The returned argv runs bash with a single ``-c`` command that first prepends the
    MSYS-form ``prepend_path_dirs`` to PATH, then ``exec``s the script with its args
    properly shell-quoted. On macOS/Linux this behaves identically; the export is
    harmless there. ``script`` and ``args`` may be Windows or POSIX paths — script
    paths are converted to MSYS form on Windows so bash can open them.

    Usage in tests::

        cmd = posixbash.build_bash_invocation(SCRIPT, [cloud, local], [bin_dir])
        subprocess.run(cmd, env=env, ...)
    """
    bash = find_posix_bash()
    assert bash, "build_bash_invocation requires a POSIX bash"
    script_posix = to_msys_path(script)
    parts = []
    if prepend_path_dirs:
        msys_dirs = ":".join(to_msys_path(d) for d in prepend_path_dirs)
        parts.append(f'export PATH="{msys_dirs}:$PATH";')
    exec_line = "exec " + _sh_single_quote(script_posix)
    for a in args:
        exec_line += " " + _sh_single_quote(a)
    parts.append(exec_line)
    return [bash, "-c", " ".join(parts)]
