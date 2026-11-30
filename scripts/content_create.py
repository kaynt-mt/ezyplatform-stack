#!/usr/bin/env python3
"""Bulk-create content (pages, posts, fragments) on a target EzyPlatform instance.

Part of the environment-synchronization toolkit — see docs/environment-sync.md §E1.

Why this exists: `ezy-publish` only *updates* content that already exists on the server
(verified: it does `PUT /posts/{id}` and raises SystemExit if the target is absent). So
the FIRST promotion to a fresh instance fails on every item. This script walks a local
content project and creates every page, post, and fragment on the target — after which
the normal `ezy-sync`/`ezy-publish` loop keeps them in sync.

Creation contract (verified end-to-end on a core 1.6.1 sandbox, 2026-11-30):
  - Pages / posts: POST /ezyarticle/api/v1/posts/add with
    {slug,title,content,contentType,status,postType} -> 200 with the new id.
    postType is PAGE / STANDALONE_PAGE / POST.
  - Fragments: the fragment GET endpoint AUTO-VIVIFIES — GET
    /ezyarticle/api/v1/pages/{pageName}/fragments/{fragmentName} creates a FRAGMENT post
    (slug = pageName+fragmentName concatenated) if absent and returns it. Then PUT the
    content into that id. Verified: GET(auto-vivify) -> PUT(content) -> persists ->
    resolves by name.

Verified caveats (found by DB-level validation, not visible from the API responses):
  - Slug conflict RENAMES silently: creating a slug that already exists returns 200 but
    with a DIFFERENT server-generated slug, so the item is not where you asked. This
    script checks existence first AND verifies the returned slug.
  - Some names are reserved/special (e.g. the fragment name `header` under a page does
    NOT auto-vivify — it returns 404 {"post":"notFound"} — because the active theme owns
    it). Most other names vivify fine. Treat a vivify 404 as "reserved or theme-owned,
    handle that fragment through the theme instead".
  - posts/add does NOT dedupe by slug — calling it twice creates two posts. Always check
    existence first (post-by-slug 404 = absent, 200 = present even if trashed).
  - Newly created items come back in whatever status the server assigns; a PUT is needed
    to control status/content precisely (ezy-publish does this for updates).

The local project layout follows the ezy-new / VS Code extension structure:
  pages/<slug>/{content.html,head.html,foot.html,meta.json}
  posts/<slug>/{...same...}
  page-fragments/<page_name>/<fragment_name>/{...same...}

Usage:
    python3 scripts/content_create.py <project_root> <admin_url> <token> [--yes]

Dry-run by default. Pass --yes to actually create. After creating, run ezy-publish to
push the real content/localized variants, or use --put-content to also write the main
content immediately (still run ezy-publish afterwards for localized + fragment-region
correctness).

Never commit tokens. Run from anywhere; paths are explicit.
"""
import json
import os
import sys
import urllib.error
import urllib.request
import urllib.parse

SENT = ('title', 'content', 'summary', 'additionalHead', 'additionalFoot')


def api(method, base, path, token, body=None):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(
        base.rstrip('/') + path, data=data, method=method,
        headers={
            'Authorization': 'Bearer ' + token,
            'Content-Type': 'application/json',
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)',
        })
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, r.read().decode()
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()[:200]


def read_file(path):
    if not os.path.isfile(path):
        return ''
    with open(path, encoding='utf-8') as f:
        return f.read()


def strip_bom(text):
    """Remove a leading UTF-8 BOM and trailing newline artifacts.

    Some editors (and PowerShell Set-Content -Encoding utf8) write a BOM; sending it
    into the content stores a literal U+FEFF in the rendered page. Strip it.
    """
    if text and text[0] == '\ufeff':
        text = text[1:]
    return text


def read_meta(folder):
    mp = os.path.join(folder, 'meta.json')
    if not os.path.isfile(mp):
        return {}
    try:
        with open(mp, encoding='utf-8') as f:
            return json.load(f)
    except (ValueError, OSError):
        return {}


def local_fields(folder):
    """The main (non-localized) content fields for one item folder."""
    meta = read_meta(folder)
    return {
        'title': meta.get('title') or '',
        'content': read_file(os.path.join(folder, 'content.html')),
        'summary': meta.get('summary') or '',
        'additionalHead': read_file(os.path.join(folder, 'head.html')),
        'additionalFoot': read_file(os.path.join(folder, 'foot.html')),
        'contentType': meta.get('contentType') or 'HTML',
        'status': meta.get('status') or 'DRAFT',
    }


def scan_project(root):
    """Yield (kind, key, folder, meta) for every page/post/fragment in the project."""
    items = []
    for sub, kind in (('pages', 'page'), ('posts', 'post')):
        base = os.path.join(root, sub)
        if not os.path.isdir(base):
            continue
        for slug in sorted(os.listdir(base)):
            folder = os.path.join(base, slug)
            if os.path.isdir(folder):
                items.append({'kind': kind, 'slug': slug, 'folder': folder, 'meta': read_meta(folder)})
    fragbase = os.path.join(root, 'page-fragments')
    if os.path.isdir(fragbase):
        for page_name in sorted(os.listdir(fragbase)):
            pdir = os.path.join(fragbase, page_name)
            if not os.path.isdir(pdir):
                continue
            for fragment_name in sorted(os.listdir(pdir)):
                folder = os.path.join(pdir, fragment_name)
                if os.path.isdir(folder):
                    items.append({
                        'kind': 'fragment', 'page_name': page_name,
                        'fragment_name': fragment_name, 'folder': folder,
                        'meta': read_meta(folder),
                    })
    return items


def slug_exists(slug, base, token):
    """True if a post with this slug already exists (even trashed).

    Verified 2026-11-30: GET /ezyarticle/api/v1/post-by-slug/{slug} returns 404
    {"post":"notFound"} when absent and 200 when present. posts/add does NOT dedupe
    by slug — it creates duplicates blindly — so we must check first.
    """
    st, _ = api('GET', base, '/ezyarticle/api/v1/post-by-slug/' + urllib.parse.quote(slug), token)
    return st == 200


def create_page_or_post(item, base, token, put_content):
    if slug_exists(item['slug'], base, token):
        return 200, json.dumps({'skipped': 'exists'})
    f = local_fields(item['folder'])
    # Key-mismatch fix (found by adversarial eval T4, 2026-11-30): ezy_sync writes the
    # server's postType into meta.json under the key 'pageType', not 'postType'. Accept
    # either so a synced-then-recreated item keeps its real type (e.g. STANDALONE_PAGE)
    # instead of silently downgrading to the kind default.
    post_type = (item['meta'].get('postType') or item['meta'].get('pageType')
                 or ('POST' if item['kind'] == 'post' else 'PAGE'))
    body = {
        'slug': item['slug'],
        'title': f['title'] or item['slug'],
        'content': strip_bom(f['content']) if put_content else '',
        'contentType': f['contentType'],
        'status': f['status'],
        'postType': post_type,
    }
    st, resp = api('POST', base, '/ezyarticle/api/v1/posts/add', token, body)
    # Verified 2026-11-30: on slug conflict the server silently renames the slug
    # (e.g. re-creating an existing slug returns a DIFFERENT slug generated from the
    # title), so the item is NOT under the slug you asked for. Detect and report that.
    if st in (200, 201):
        try:
            returned_slug = json.loads(resp).get('slug')
        except ValueError:
            returned_slug = None
        if returned_slug and returned_slug != item['slug']:
            return 422, (f'slug conflict: server renamed "{item["slug"]}" to "{returned_slug}" '
                         f'— the item is NOT at the slug you asked. Choose a unique slug.')
    return st, resp


def create_fragment(item, base, token, put_content):
    pn = urllib.parse.quote(item['page_name'])
    fn = urllib.parse.quote(item['fragment_name'])
    # auto-vivify via GET
    st, resp = api('GET', base, f'/ezyarticle/api/v1/pages/{pn}/fragments/{fn}', token)
    if st != 200:
        return st, 'auto-vivify GET failed: ' + resp[:120]
    try:
        fid = json.loads(resp).get('id')
    except ValueError:
        return 500, 'auto-vivify GET returned non-JSON'
    if not fid:
        return 500, 'auto-vivify GET returned no id'
    if not put_content:
        return 200, json.dumps({'id': fid, 'vivified': True})
    f = local_fields(item['folder'])
    body = {
        'title': f['title'] or item['fragment_name'],
        'content': strip_bom(f['content']),
        'summary': f['summary'],
        'contentType': f['contentType'],
        'status': f['status'],
        'postType': 'FRAGMENT',
        'slug': json.loads(resp).get('slug'),
        'additionalHead': strip_bom(f['additionalHead']),
        'additionalFoot': strip_bom(f['additionalFoot']),
    }
    st, resp = api('PUT', base, f'/ezyarticle/api/v1/posts/{fid}', token, body)
    return st, resp


def existing_slugs(base, token):
    """Slugs + fragment keys already on the server, so we skip instead of duplicating."""
    st, resp = api('GET', base, '/ezyarticle/api/v1/posts?limit=100000', token)
    slugs = set()
    if st == 200:
        try:
            for it in json.loads(resp).get('items', []):
                if it.get('slug'):
                    slugs.add(it['slug'])
        except ValueError:
            pass
    return slugs


def main(argv):
    if len(argv) < 4:
        print(__doc__)
        return 1
    root, base, token = argv[1], argv[2], argv[3]
    yes = '--yes' in argv
    put_content = '--put-content' in argv
    if not os.path.isdir(root):
        print(f'project root not found: {root}')
        return 1
    items = scan_project(root)
    if not items:
        print('no pages/posts/fragments found under', root)
        return 1
    print(f'found {len(items)} items in {root}')
    for it in items:
        if it['kind'] == 'fragment':
            print(f"  fragment:{it['page_name']}/{it['fragment_name']}")
        else:
            print(f"  {it['kind']}:{it['slug']}")
    if not yes:
        print('\nDRY RUN — pass --yes to create on the target. '
              + ('Content WILL be written (--put-content).' if put_content else
                 'Only creation; run ezy-publish afterwards for content (or pass --put-content).'))
        return 0

    created = skipped = failed = 0
    for it in items:
        if it['kind'] == 'fragment':
            st, resp = create_fragment(it, base, token, put_content)
            label = f"fragment:{it['page_name']}/{it['fragment_name']}"
        else:
            st, resp = create_page_or_post(it, base, token, put_content)
            label = f"{it['kind']}:{it['slug']}"
        already = st == 200 and '"skipped"' in resp
        if already:
            skipped += 1
            print(f'  = {label} already exists, skipped')
        elif st in (200, 201):
            created += 1
            print(f'  ✓ {label} created')
        elif st == 409:
            skipped += 1
            print(f'  = {label} already exists, skipped')
        else:
            failed += 1
            print(f'  x {label} failed: {st} {resp[:90]}')
    print(f'\ncreated={created} skipped={skipped} failed={failed}')
    if put_content:
        print('content was written for created items. Still run ezy-publish for localized variants.')
    else:
        print('items created empty — now run ezy-publish to push the real content.')
    return 0 if failed == 0 else 2


if __name__ == '__main__':
    sys.exit(main(sys.argv))
