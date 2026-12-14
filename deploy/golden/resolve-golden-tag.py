#!/usr/bin/env python3
"""Resolve the golden image tag from the Dokploy base template pin.

The template is the source of truth for what derived projects pull, so the
CI release for a main-branch push publishes exactly the tag the template
references. Output is written in GitHub Actions output format (tag=/image=).
"""
import argparse
import re
import sys
from pathlib import Path

PATTERN = re.compile(r'^EZY_GOLDEN_IMAGE=(\S+?/ezyplatform-golden):(\S+)$')


def resolve(template_text, ez_version, expected_image):
    for raw_line in template_text.splitlines():
        line = raw_line.strip().strip('"').rstrip(",").strip('"')
        match = PATTERN.match(line)
        if match:
            image_base, tag = match.groups()
            expected_base = expected_image.rsplit(":", 1)[0] if ":" in expected_image else expected_image
            if image_base != expected_base:
                raise ValueError(
                    f"template pins {image_base} but this repository publishes {expected_base}; "
                    "update the template for this fork/owner"
                )
            if not tag.startswith(ez_version + "-base."):
                raise ValueError(
                    f"template golden tag '{tag}' must start with '{ez_version}-base.' for the pinned core; "
                    "update the template pin when upgrading the core"
                )
            return tag, image_base + ":" + tag
    raise ValueError("template does not define EZY_GOLDEN_IMAGE with an ezyplatform-golden tag")


def main(argv):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--template", type=Path, default=Path("deploy/dokploy-template/blueprints/ezyplatform-base/template.toml"))
    parser.add_argument("--ez-version", required=True)
    parser.add_argument("--expected-image", required=True)
    args = parser.parse_args(argv)
    try:
        tag, image = resolve(args.template.read_text(encoding="utf-8"), args.ez_version, args.expected_image)
    except (OSError, ValueError) as error:
        print(f"resolve-golden-tag: {error}", file=sys.stderr)
        return 1
    print(f"tag={tag}")
    print(f"image={image}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
