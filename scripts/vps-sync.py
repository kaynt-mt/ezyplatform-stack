#!/usr/bin/env python3
"""Git-based source synchronization and server-side builds for an EzyPlatform VPS.

The transport is deliberately git-archive-over-SSH: it works the same on Linux,
macOS and Windows OpenSSH, avoids rsync availability differences, and avoids CRLF
corruption because git normalizes text files. Only committed files are pushed.
"""
import argparse
import os
import shlex
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def fail(message):
    print(f"vps-sync: {message}", file=sys.stderr)
    return 2


def normalized_sync_dest(path):
    normalized = path.rstrip("/") or "/"
    if normalized in {"/", "~", "$HOME"}:
        raise ValueError("--dest must be a dedicated subdirectory, never the filesystem root or home directory")
    return normalized


def remote_quote(path):
    if path == "~":
        return '"$HOME"'
    if path.startswith("~/"):
        return '"$HOME"/' + shlex.quote(path[2:])
    return shlex.quote(path)


def run(cmd, **kwargs):
    return subprocess.run(cmd, **kwargs).returncode


def ssh(host, remote_command):
    return run(["ssh", host, remote_command])


def add_common(parser):
    parser.add_argument("--ssh", default=os.environ.get("EZY_VPS_HOST"),
                        help="SSH destination, for example user@vps (or EZY_VPS_HOST)")
    parser.add_argument("--install-dir", default=os.environ.get("EZY_VPS_INSTALL_DIR", "~/ezyplatform"),
                        help="native EzyPlatform install directory on the VPS")


def require_host(args):
    if not args.ssh:
        return False
    install = getattr(args, "install_dir", "")
    install_is_used = args.command in {"check", "build"} or (args.command == "bootstrap-dev" and args.setup)
    if install_is_used and install and not (install.startswith("/") or install.startswith("~")):
        fail("--install-dir must be absolute or start with ~ so every command resolves it identically")
        return False
    return True


def bootstrap_dev(args):
    local = ROOT / "skills/upstream/ezy-develop/scripts/ezydev.sh"
    if not local.exists():
        return fail(f"missing {local}; run ./scripts/sync-agent-skills.sh first")
    if run(["scp", str(local), f"{args.ssh}:~/ezydev.sh"]):
        return 1
    remote = "tr -d '\\r' < ~/ezydev.sh > ~/ezydev.sh.tmp && mv ~/ezydev.sh.tmp ~/ezydev.sh && chmod +x ~/ezydev.sh"
    if ssh(args.ssh, remote):
        return 1
    if args.setup:
        return ssh(args.ssh, f"bash ~/ezydev.sh setup --dir {remote_quote(args.install_dir)} --no-profile")
    return 0


def check(args):
    install = remote_quote(args.install_dir)
    remote = (
        f"test -f ~/ezydev.sh && test -d {install} && "
        "printf 'ezydev=ok\\ninstall=ok\\n' && "
        f"bash ~/ezydev.sh check --dir {install} 2>/dev/null | head -20"
    )
    return ssh(args.ssh, remote)


def push(args):
    source = Path(args.source).resolve()
    if not (source / ".git").exists():
        return fail("--source must be the root of a git repository; vps-sync pushes committed source only")
    subprocess.run(["git", "-C", str(source), "rev-parse", "--verify", "HEAD"],
                   check=True, stdout=subprocess.DEVNULL)
    normalized_dest = normalized_sync_dest(args.dest)
    dest = remote_quote(normalized_dest)
    tmp = f"{dest}.vps-sync-new.$$"
    remote = (
        f"rm -rf -- {tmp} && mkdir -p -- {tmp} && tar -xf - -C {tmp} && "
        f"rm -rf -- {dest} && mv -- {tmp} {dest}"
    )
    archive = subprocess.Popen(["git", "-C", str(source), "archive", "--format=tar", "HEAD"],
                               stdout=subprocess.PIPE)
    upload = subprocess.Popen(["ssh", args.ssh, remote], stdin=archive.stdout)
    if archive.stdout:
        archive.stdout.close()
    upload_rc = upload.wait()
    archive_rc = archive.wait()
    if archive_rc or upload_rc:
        return 1
    print("pushed committed HEAD; uncommitted files were intentionally not copied")
    return 0


def build(args):
    if not args.no_push:
        rc = push(args)
        if rc:
            return rc
    normalized_dest = normalized_sync_dest(args.dest)
    dest = remote_quote(normalized_dest)
    install = remote_quote(args.install_dir)
    command = f"cd {dest} && bash ~/ezydev.sh export --dir {install}"
    if args.no_restart:
        command += " --no-restart"
    return ssh(args.ssh, command)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    boot = sub.add_parser("bootstrap-dev", help="copy self-bootstrapping ezydev.sh to the VPS")
    add_common(boot)
    boot.add_argument("--setup", action="store_true", help="also provision Maven/SDK/dev libraries server-side")
    boot.set_defaults(func=bootstrap_dev)

    chk = sub.add_parser("check", help="verify SSH, ezydev.sh and the native install")
    add_common(chk)
    chk.set_defaults(func=check)

    for name, help_text, func in [
        ("push", "copy committed HEAD into a VPS source directory", push),
        ("build", "push committed HEAD, then compile/export/activate on the VPS", build),
    ]:
        cmd = sub.add_parser(name, help=help_text)
        add_common(cmd)
        cmd.add_argument("--source", default=".", help="local git repository root (committed HEAD is copied)")
        cmd.add_argument("--dest", required=True, help="remote source directory, for example ~/builds/my-plugin")
        if name == "build":
            cmd.add_argument("--no-push", action="store_true", help="build the already-synced remote directory")
            cmd.add_argument("--no-restart", action="store_true", help="pass --no-restart to ezydev export")
        cmd.set_defaults(func=func)

    args = parser.parse_args(argv)
    if not require_host(args):
        return fail("pass --ssh user@vps or set EZY_VPS_HOST")
    try:
        return args.func(args)
    except ValueError as exc:
        return fail(str(exc))


if __name__ == "__main__":
    sys.exit(main())
