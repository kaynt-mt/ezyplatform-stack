#!/usr/bin/env python3
import argparse
import io
import os
import re
import shutil
import sys
import tempfile
import urllib.request
import zipfile
from pathlib import Path, PurePosixPath

LIBRARY = "https://ezyplatform.com/api/v1/skill-library/skills/{}/download"

SKILLS = [
    ("to-chuc-cong-viec-ai-tiet-kiem-token", "TOKEN_SAVING_WORKFLOW", None),
    ("dang-nhap-ezyplatform-bang-ezylogin-cli", "EZYLOGIN_CLI", None),
    ("cai-dat-ezyplatform", "EZYPLATFORM_INSTALL", "install"),
    ("phat-trien-theme-va-plugin-ezyplatform", "EZYPLATFORM_DEVELOP", "develop"),
]


def download(url):
    request = urllib.request.Request(url, headers={"User-Agent": "ezyplatform-skill-fetcher"})
    with urllib.request.urlopen(request, timeout=120) as response:
        return response.read()


def skill_name(zf):
    candidates = [n for n in zf.namelist() if PurePosixPath(n).name == "SKILL.md"]
    if not candidates:
        raise ValueError("no SKILL.md in the archive")
    top = min(candidates, key=lambda n: len(PurePosixPath(n).parts))
    text = zf.read(top).decode("utf-8", "replace")
    match = re.search(r"^name:\s*([A-Za-z0-9._-]+)\s*$", text, re.M)
    if not match:
        raise ValueError("SKILL.md has no name")
    return match.group(1), str(PurePosixPath(top).parent)


def safe_extract(zf, root_in_zip, target):
    target = target.resolve()
    for info in zf.infolist():
        name = info.filename
        path = PurePosixPath(name)
        if path.is_absolute() or ".." in path.parts:
            raise ValueError("unsafe path in archive: " + name)
        if root_in_zip not in ("", "."):
            try:
                path = path.relative_to(root_in_zip)
            except ValueError:
                continue
        if info.is_dir() or not path.parts:
            continue
        if (info.external_attr >> 16) & 0o170000 == 0o120000:
            raise ValueError("symlink in archive: " + name)
        out = (target / Path(*path.parts)).resolve()
        if target not in out.parents:
            raise ValueError("unsafe path in archive: " + name)
        out.parent.mkdir(parents=True, exist_ok=True)
        with zf.open(info) as src, open(out, "wb") as dst:
            shutil.copyfileobj(src, dst)


def main():
    parser = argparse.ArgumentParser(description="Download the helper skills of ezyplatform-wordpress-migration")
    parser.add_argument("--dest", default=str(Path.home() / ".claude" / "skills"), help="skills folder")
    parser.add_argument("--with-install", action="store_true", help="also ezyplatform-install")
    parser.add_argument("--with-develop", action="store_true", help="also ezyplatform-develop (own theme)")
    parser.add_argument("--force", action="store_true", help="replace skills that already exist")
    args = parser.parse_args()

    dest = Path(os.path.expanduser(args.dest))
    dest.mkdir(parents=True, exist_ok=True)
    failed = False
    for slug, key, optional in SKILLS:
        if optional == "install" and not args.with_install:
            continue
        if optional == "develop" and not args.with_develop:
            continue
        try:
            data = download(LIBRARY.format(slug))
            with zipfile.ZipFile(io.BytesIO(data)) as zf:
                name, root = skill_name(zf)
                target = dest / name
                if target.exists() and not args.force:
                    print("RESULT_{}={} (exists, use --force to update)".format(key, target))
                    continue
                with tempfile.TemporaryDirectory(dir=str(dest)) as tmp:
                    staging = Path(tmp) / name
                    staging.mkdir()
                    safe_extract(zf, root, staging)
                    if target.exists():
                        shutil.rmtree(target)
                    shutil.move(str(staging), str(target))
                print("RESULT_{}={}".format(key, target))
        except Exception as e:
            failed = True
            print("ERROR {}: {}".format(slug, e), file=sys.stderr)
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
