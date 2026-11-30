#!/usr/bin/env python3
"""Export and import EzyPlatform settings between instances.

Part of the environment-synchronization toolkit — see docs/environment-sync.md.

Verified against a core 1.6.1 instance on 2026-11-30:

    GET    /api/v1/settings?limit=N   -> full list, items {id,name,value,dataType,...}
    POST   /api/v1/settings/add       -> create {name,value,dataType}   (200 + new id)
    PUT    /api/v1/settings/{id}      -> update, needs full body {name,value,dataType}  (204)
    DELETE /api/v1/settings/{id}      -> delete  (204)

Pagination trap (verified): the correct page-size parameter is `limit`, NOT `size`.
`?size=100` still caps at 30 rows and the returned pageToken is ignored on follow-up
requests, so you re-read the same first page forever. `?limit=100000` returns everything
in one page for any realistic instance.

Usage:
    python3 scripts/settings_sync.py export <admin_url> <token> <out.json>
    python3 scripts/settings_sync.py import <admin_url> <token> <in.json> [--yes]

The export is a JSON array of {name, value, dataType}. Edit it before importing:
remove environment-specific rows (URLs) and runtime-state rows (see below), and
re-enter encrypted values on the target by hand rather than copying ciphertext.

Never commit tokens. Treat exported settings files as sensitive — they can contain
credentials and encrypted secrets.
"""
import json
import sys
import urllib.error
import urllib.request

# Row-name fragments that mark runtime bookkeeping rather than portable configuration.
# Copying these can confuse the target instance's automation. Filtered on export
# unless --all is passed.
RUNTIME_STATE_MARKERS = (
    '_appender_page_token',
    '_appender_started_at',
    '_page_token',
    '_started_at',
    '_cache',
)

# Row-name fragments that usually hold environment-specific values (URLs / hosts).
# Flagged in the export output so the operator reviews them before importing.
ENV_SPECIFIC_MARKERS = (
    'web_url',
    'admin_url',
    'base_url',
    'domain',
    'host',
    'callback',
    'webhook',
)


def api(method, base, path, token, body=None):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(
        base.rstrip('/') + path, data=data, method=method,
        headers={
            'Authorization': 'Bearer ' + token,
            'Content-Type': 'application/json',
            # Cloudflare bot protection blocks the default python UA.
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)',
        })
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, r.read().decode()
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()[:200]


def export(base, token, include_runtime=False):
    st, body = api('GET', base, '/api/v1/settings?limit=100000', token)
    if st != 200:
        raise SystemExit(f'export failed HTTP {st}: {body}')
    items = json.loads(body).get('items', [])
    rows = []
    for it in items:
        rows.append({
            'name': it['name'],
            'value': it.get('value'),
            'dataType': it.get('dataType', 'STRING'),
        })
    if not include_runtime:
        rows = [r for r in rows
                if not any(m in r['name'] for m in RUNTIME_STATE_MARKERS)]
    return rows


def flag_review(rows):
    """Return the subset of rows that look environment-specific, for operator review."""
    return [r['name'] for r in rows
            if any(m in r['name'].lower() for m in ENV_SPECIFIC_MARKERS)]


def import_settings(base, token, settings):
    st, body = api('GET', base, '/api/v1/settings?limit=100000', token)
    existing = {}
    if st == 200:
        for it in json.loads(body).get('items', []):
            existing[it['name']] = it
    created = updated = skipped = failed = 0
    for s in settings:
        name = s['name']
        payload = {
            'name': name,
            'value': s.get('value'),
            'dataType': s.get('dataType', 'STRING'),
        }
        if name in existing:
            sid = existing[name]['id']
            if existing[name].get('value') == s.get('value'):
                skipped += 1
                continue
            st, resp = api('PUT', base, f'/api/v1/settings/{sid}', token, payload)
            if st in (200, 204):
                updated += 1
            else:
                failed += 1
                print(f'  FAIL update {name}: {st} {resp[:80]}')
        else:
            st, resp = api('POST', base, '/api/v1/settings/add', token, payload)
            if st in (200, 201):
                created += 1
            else:
                failed += 1
                print(f'  FAIL create {name}: {st} {resp[:80]}')
    return created, updated, skipped, failed


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 1
    cmd = argv[1]
    if cmd == 'export':
        base, token, out = argv[2], argv[3], argv[4]
        include_runtime = '--all' in argv
        rows = export(base, token, include_runtime)
        with open(out, 'w', encoding='utf-8') as f:
            json.dump(rows, f, indent=2, ensure_ascii=False)
        print(f'exported {len(rows)} settings -> {out}'
              + ('' if include_runtime else ' (runtime-state rows filtered; pass --all to include)'))
        review = flag_review(rows)
        if review:
            print(f'WARNING: {len(review)} rows look environment-specific — review before importing elsewhere:')
            for n in review[:20]:
                print(f'  - {n}')
        print('NOTE: re-enter any encrypted/secret values on the target by hand; copied ciphertext')
        print('      encrypted with the source instance key will not decrypt on a different key.')
        return 0
    if cmd == 'import':
        base, token, inp = argv[2], argv[3], argv[4]
        yes = '--yes' in argv
        with open(inp, encoding='utf-8') as f:
            settings = json.load(f)
        print(f'importing {len(settings)} settings into {base}')
        if not yes:
            print('DRY RUN — pass --yes to apply')
            return 0
        c, u, s, fl = import_settings(base, token, settings)
        print(f'created={c} updated={u} unchanged-skipped={s} failed={fl}')
        return 0 if fl == 0 else 2
    print(__doc__)
    return 1


if __name__ == '__main__':
    sys.exit(main(sys.argv))
