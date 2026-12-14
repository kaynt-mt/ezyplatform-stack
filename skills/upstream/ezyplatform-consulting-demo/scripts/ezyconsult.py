#!/usr/bin/env python3
import argparse
import datetime
import io
import json
import os
import re
import shutil
import socket
import struct
import subprocess
import sys
import tempfile
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path, PurePosixPath

USER_AGENT = 'ezyplatform-consulting-demo/1.0'
MARKET_URL = 'https://ezyplatform.com'
LIBRARY = MARKET_URL + '/api/v1/skill-library/skills/{}/download'
CRED_FILE = os.path.expanduser('~/.ezyplatform/credentials.json')
SAVE_SIMPLY_API = '/ezyarticle/api/v1/posts/save-simply'
ROOT = 'consulting'
CURRENT_FILE = os.path.join(ROOT, '.current')
EXIT_NEED = 3
SKILL_DIR = Path(__file__).resolve().parent.parent
TEMPLATE_DIR = SKILL_DIR / 'assets' / 'app-template'
STORE_JS = SKILL_DIR / 'assets' / 'store.js'

HELPER_SKILLS = {
    'ezylogin': ('dang-nhap-ezyplatform-bang-ezylogin-cli', 'EZYLOGIN_CLI'),
    'vps': ('lam-website-ezyplatform-truc-tiep-tren-vps', 'EZYPLATFORM_VPS'),
    'install': ('cai-dat-ezyplatform', 'EZYPLATFORM_INSTALL'),
    'develop': ('phat-trien-theme-va-plugin-ezyplatform', 'EZYPLATFORM_DEVELOP'),
    'workflow': ('to-chuc-cong-viec-ai-tiet-kiem-token', 'TOKEN_SAVING_WORKFLOW'),
    'landing': ('tao-landing-page', 'EZYPLATFORM_LANDING_PAGE'),
    'admin-customize': ('tuy-bien-giao-dien-quan-tri', 'EZYPLATFORM_ADMIN_CUSTOMIZE'),
}

REQ_STATUSES = ('new', 'live', 'demo', 'next-session', 'overnight', 'needs-info', 'not-fit', 'dropped')
REQ_WAYS = ('config', 'page', 'plugin', 'answer')
WRITE_METHODS = ('POST', 'PUT', 'PATCH', 'DELETE')


class Res(object):
    def __init__(self, status, body, headers=None):
        self.status = status
        self.body = body
        self.headers = headers or {}

    def text(self):
        return self.body.decode('utf-8', 'replace')

    def json(self):
        try:
            return json.loads(self.text() or 'null')
        except ValueError:
            return None


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


OPENER = urllib.request.build_opener(NoRedirect)


def http(method, url, body=None, token=None, timeout=60, content_type='application/json'):
    data = None
    if body is not None:
        data = body if isinstance(body, bytes) else json.dumps(body).encode('utf-8')
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header('User-Agent', USER_AGENT)
    req.add_header('Accept', 'application/json, text/html;q=0.9, */*;q=0.8')
    if data is not None:
        req.add_header('Content-Type', content_type)
    if token:
        req.add_header('Authorization', 'Bearer ' + token)
    try:
        with OPENER.open(req, timeout=timeout) as resp:
            return Res(resp.status, resp.read(), dict(resp.headers))
    except urllib.error.HTTPError as e:
        return Res(e.code, e.read() or b'', dict(e.headers or {}))
    except (urllib.error.URLError, socket.timeout, ConnectionError, OSError):
        return Res(0, b'')


def out(key, value):
    print('%s=%s' % (key, value))


def need(code, message):
    print('NEED %s: %s' % (code, message))
    sys.exit(EXIT_NEED)


def die(message):
    print('ERROR: ' + message, file=sys.stderr)
    sys.exit(1)


def now_iso():
    return datetime.datetime.now().strftime('%Y-%m-%dT%H:%M:%S')


def stamp():
    return datetime.datetime.now().strftime('%Y%m%d-%H%M%S')


def read_text(path):
    with open(path, encoding='utf-8') as f:
        return f.read()


def write_text(path, content):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)


def read_json(path, default=None):
    try:
        with open(path, encoding='utf-8') as f:
            return json.load(f)
    except (OSError, ValueError):
        return default


def write_json(path, data):
    write_text(path, json.dumps(data, ensure_ascii=False, indent=2) + '\n')


def norm_url(url, scheme='https://'):
    url = (url or '').strip().rstrip('/')
    if url and not url.startswith('http://') and not url.startswith('https://'):
        url = scheme + url
    return url


def slugify(text):
    text = re.sub(r'[^a-zA-Z0-9]+', '-', text.strip().lower()).strip('-')
    return text or 'client'


def current_client(args):
    name = getattr(args, 'client', None)
    if not name:
        try:
            name = read_text(CURRENT_FILE).strip()
        except OSError:
            name = ''
    if not name:
        need('client', 'no client workspace yet: run "init <client> --admin-url <admin> --web-url <web>"')
    folder = os.path.join(ROOT, name)
    if not os.path.isfile(os.path.join(folder, 'client.json')):
        need('client', 'workspace %s does not exist: run "init %s --admin-url ..."' % (folder, name))
    return name, folder


def client_config(args):
    name, folder = current_client(args)
    cfg = read_json(os.path.join(folder, 'client.json'), {})
    cfg['_name'] = name
    cfg['_dir'] = folder
    return cfg


def load_token(admin_url):
    creds = read_json(CRED_FILE, {}) or {}
    entry = creds.get(admin_url) or creds.get(admin_url.rstrip('/'))
    return entry.get('accessToken') if isinstance(entry, dict) else None


def require_token(cfg):
    admin = cfg['adminUrl']
    token = load_token(admin)
    if not token:
        need('login', 'no EzyLogin CLI token for %s: run the ezylogin skill: python3 -I <ezylogin>/scripts/ezylogin.py '
             'login --base-url %s --admin' % (admin, admin))
    res = http('GET', admin + '/api/v1/admins/me', token=token, timeout=20)
    if res.status in (401, 403):
        need('login', 'the saved token for %s is expired or revoked: run ezylogin.py login --base-url %s --admin --force'
             % (admin, admin))
    if res.status == 0:
        need('admin_down', 'cannot reach %s' % admin)
    return token


def log_change(cfg, entry):
    path = os.path.join(cfg['_dir'], 'changes.jsonl')
    with open(path, 'a', encoding='utf-8') as f:
        f.write(json.dumps(dict(entry, at=now_iso()), ensure_ascii=False) + '\n')


def cmd_fetch_skills(args):
    dest = Path(os.path.expanduser(args.dest))
    dest.mkdir(parents=True, exist_ok=True)
    names = ['ezylogin'] + [n for n in (args.names or []) if n != 'ezylogin']
    failed = False
    for name in names:
        if name not in HELPER_SKILLS:
            die('unknown helper skill %s (known: %s)' % (name, ', '.join(HELPER_SKILLS)))
        slug, key = HELPER_SKILLS[name]
        try:
            res = http('GET', LIBRARY.format(slug), timeout=120)
            if res.status != 200:
                raise ValueError('HTTP %s' % res.status)
            with zipfile.ZipFile(io.BytesIO(res.body)) as zf:
                skill, root = zip_skill_root(zf)
                target = dest / skill
                if target.exists() and not args.force:
                    out('RESULT_' + key, '%s (exists, --force to update)' % target)
                    continue
                with tempfile.TemporaryDirectory(dir=str(dest)) as tmp:
                    staging = Path(tmp) / skill
                    staging.mkdir()
                    safe_extract(zf, root, staging)
                    if target.exists():
                        shutil.rmtree(str(target))
                    shutil.move(str(staging), str(target))
                out('RESULT_' + key, target)
        except Exception as e:
            failed = True
            print('ERROR %s: %s' % (slug, e), file=sys.stderr)
    sys.exit(1 if failed else 0)


def zip_skill_root(zf):
    candidates = [n for n in zf.namelist() if PurePosixPath(n).name == 'SKILL.md']
    if not candidates:
        raise ValueError('no SKILL.md in the archive')
    top = min(candidates, key=lambda n: len(PurePosixPath(n).parts))
    match = re.search(r'^name:\s*([A-Za-z0-9._-]+)\s*$', zf.read(top).decode('utf-8', 'replace'), re.M)
    if not match:
        raise ValueError('SKILL.md has no name')
    return match.group(1), str(PurePosixPath(top).parent)


def safe_extract(zf, root, target):
    target = target.resolve()
    for info in zf.infolist():
        path = PurePosixPath(info.filename)
        if path.is_absolute() or '..' in path.parts:
            raise ValueError('unsafe path in archive: ' + info.filename)
        if root not in ('', '.'):
            try:
                path = path.relative_to(root)
            except ValueError:
                continue
        if info.is_dir() or not path.parts:
            continue
        if (info.external_attr >> 16) & 0o170000 == 0o120000:
            raise ValueError('symlink in archive: ' + info.filename)
        dst = (target / Path(*path.parts)).resolve()
        if target not in dst.parents:
            raise ValueError('unsafe path in archive: ' + info.filename)
        dst.parent.mkdir(parents=True, exist_ok=True)
        with zf.open(info) as s, open(str(dst), 'wb') as d:
            shutil.copyfileobj(s, d)


def cmd_init(args):
    name = slugify(args.client)
    folder = os.path.join(ROOT, name)
    path = os.path.join(folder, 'client.json')
    cfg = read_json(path, {}) or {}
    cfg.update({
        'client': args.display_name or cfg.get('client') or args.client,
        'adminUrl': norm_url(args.admin_url) if args.admin_url else cfg.get('adminUrl'),
        'webUrl': norm_url(args.web_url) if args.web_url else cfg.get('webUrl'),
        'language': args.lang or cfg.get('language') or 'vi',
        'industry': args.industry or cfg.get('industry') or '',
        'demoSite': True,
    })
    cfg.setdefault('createdAt', now_iso())
    if not cfg.get('adminUrl'):
        need('admin_url', 'give --admin-url (the admin address of the demo site for this client)')
    for sub in ('apps', 'inputs', 'reports', 'notes'):
        os.makedirs(os.path.join(folder, sub), exist_ok=True)
    write_json(path, cfg)
    if not os.path.isfile(os.path.join(folder, 'ledger.json')):
        write_json(os.path.join(folder, 'ledger.json'), {'items': []})
    write_text(CURRENT_FILE, name + '\n')
    out('RESULT_CLIENT', name)
    out('RESULT_DIR', os.path.abspath(folder))
    out('RESULT_ADMIN_URL', cfg['adminUrl'])
    out('RESULT_WEB_URL', cfg.get('webUrl') or 'unknown (check reads it from the admin)')


def cmd_use(args):
    folder = os.path.join(ROOT, args.client)
    if not os.path.isfile(os.path.join(folder, 'client.json')):
        die('no workspace %s' % folder)
    write_text(CURRENT_FILE, args.client + '\n')
    out('RESULT_CLIENT', args.client)


def project_status(admin, token, name):
    q = urllib.parse.quote(name)
    res = http('GET', admin + '/api/v1/projects/' + q, token=token)
    if res.status == 403:
        return {'error': 'forbidden'}
    if res.status == 404:
        return {'installed': False}
    if res.status != 200:
        return {'error': 'http_%s' % res.status}
    types = http('GET', admin + '/api/v1/projects/%s/module-types' % q, token=token)
    active = http('GET', admin + '/api/v1/projects/%s/module-types?active=true' % q, token=token)
    return {
        'installed': True,
        'version': (res.json() or {}).get('version'),
        'module_types': (types.json() if types.status == 200 else []) or [],
        'active_types': (active.json() if active.status == 200 else []) or [],
    }


def market_project(name):
    res = http('GET', MARKET_URL + '/api/v1/released-projects/' + urllib.parse.quote(name), timeout=30)
    return res.json() if res.status == 200 else None


def version_tuple(version):
    parts = []
    for p in re.split(r'[.\-]', str(version or '0')):
        parts.append(int(p) if p.isdigit() else 0)
    return tuple(parts + [0] * (4 - len(parts)))


def cmd_check(args):
    cfg = client_config(args)
    admin = cfg['adminUrl']
    out('client', cfg['_name'])
    out('admin_url', admin)
    res = http('GET', admin + '/', timeout=20)
    if res.status == 0:
        need('admin_down', 'cannot reach %s: start EzyPlatform (ezyplatform-vps or ezyplatform-install skill) or fix the address'
             % admin)
    probe = http('POST', admin + '/ezylogin/api/v1/cli/me/token', body={}, timeout=20)
    if probe.status == 404:
        need('ezylogin_missing', 'EzyLogin is not installed/active on %s: install it (ezyplatform-vps does it on a VPS; '
             'otherwise Modules > Market > EzyLogin, activate admin-plugin + web-plugin, restart)' % admin)
    if probe.status == 403:
        need('cli_login_disabled', 'open %s/ezylogin/settings/regular, tick "Allow admins to sign in from the command line '
             '(CLI)", Save (the ezylogin skill can do it in the browser)' % admin)
    out('ezylogin_cli', 'enabled')
    token = require_token(cfg)
    me = http('GET', admin + '/api/v1/admins/me', token=token).json() or {}
    out('signed_in_as', me.get('username') or me.get('displayName') or 'unknown')
    web = cfg.get('webUrl')
    if not web:
        r = http('GET', admin + '/api/v1/settings/web-url', token=token)
        web = r.text().strip().strip('"').rstrip('/') if r.status == 200 else ''
        if web.startswith('http'):
            cfg2 = read_json(os.path.join(cfg['_dir'], 'client.json'), {})
            cfg2['webUrl'] = web
            write_json(os.path.join(cfg['_dir'], 'client.json'), cfg2)
    out('web_url', web or 'unknown')
    if web and http('GET', web + '/', timeout=20).status == 0:
        print('WARNING: the web URL does not answer from here; fix it with init --web-url')
    art = project_status(admin, token, 'ezyarticle')
    if art.get('error') == 'forbidden':
        need('plugin_permission', 'the signed-in admin cannot read modules: approve the CLI login with a super admin')
    if not art.get('installed') or 'web-plugin' not in art.get('active_types', []):
        need('ezyarticle_missing', 'EzyArticle (pages) is needed for page apps: run "install ezyarticle"')
    out('ezyarticle', art.get('version'))
    print('READY')


def load_market(cfg=None, refresh=False):
    cache = os.path.join(ROOT, '.market.json')
    data = read_json(cache)
    fresh = data and (datetime.datetime.now().timestamp() - data.get('fetchedAt', 0) < 86400)
    if data and fresh and not refresh:
        return data['items']
    items = []
    next_page = ''
    for _ in range(20):
        url = MARKET_URL + '/api/v1/released-projects?limit=50' + ('&nextPageToken=' + urllib.parse.quote(next_page) if next_page else '')
        res = http('GET', url, timeout=60)
        body = res.json() if res.status == 200 else None
        if not body:
            break
        for it in body.get('items') or []:
            cat = it.get('category')
            items.append({
                'name': it.get('name'),
                'displayName': it.get('displayName'),
                'short': (it.get('shortDescription') or '').strip(),
                'category': cat.get('name') if isinstance(cat, dict) else cat,
                'types': it.get('includeModuleTypes') or [],
                'price': it.get('price') or 0,
                'version': (it.get('latestVersion') or {}).get('name'),
                'tags': it.get('tags') or [],
            })
        if not (body.get('continuation') or {}).get('hasNext'):
            break
        next_page = (body.get('pageToken') or {}).get('next') or ''
        if not next_page:
            break
    if not items:
        if data:
            return data['items']
        die('cannot read the market %s' % MARKET_URL)
    os.makedirs(ROOT, exist_ok=True)
    write_json(cache, {'fetchedAt': datetime.datetime.now().timestamp(), 'items': items})
    return items


def cmd_market(args):
    items = load_market(refresh=args.refresh)
    words = [w.lower() for w in (args.query or [])]
    shown = 0
    for it in items:
        hay = ' '.join([it['name'] or '', it['displayName'] or '', it['short'], str(it['category']),
                        ' '.join(str(t) for t in it['tags'])]).lower()
        if words and not any(w in hay for w in words):
            continue
        if args.category and str(it['category']).lower() != args.category.lower():
            continue
        shown += 1
        print('%s | %s | %s | %s | %s | %s' % (it['name'], it['displayName'], it['category'], it['short'],
                                               'free' if not it['price'] else '$%s' % it['price'], ','.join(it['types'])))
    out('RESULT_COUNT', shown)


def cmd_plugins(args):
    cfg = client_config(args)
    token = require_token(cfg)
    todo = []
    for name in args.names:
        st = project_status(cfg['adminUrl'], token, name)
        market = market_project(name) or {}
        latest = (market.get('latestVersion') or {}).get('name')
        if st.get('error'):
            out(name, 'error ' + st['error'])
            continue
        if not st['installed']:
            action = 'install'
        elif latest and version_tuple(st['version']) < version_tuple(latest):
            action = 'upgrade'
        elif set(market.get('includeModuleTypes') or st['module_types']) - set(st['active_types']):
            action = 'activate'
        else:
            action = 'none'
        price = market.get('price') or 0
        out(name, '%s installed=%s latest=%s price=%s ACTION=%s' % (
            'ok' if action == 'none' else 'todo', st.get('version') or 'no', latest or '?', price or 'free', action))
        if action != 'none':
            todo.append(name)
    out('TODO', ','.join(todo) or 'none')


DEP_KEYS = ('projectMissingDependencies', 'projectInactiveDependencies', 'projectNeedToUpdateDependencies')


def install_one(cfg, token, name, args, chain=()):
    admin = cfg['adminUrl']
    if name in chain:
        die('dependency loop: ' + ' -> '.join(chain + (name,)))
    market = market_project(name)
    if not market:
        die('%s is not on %s' % (name, MARKET_URL))
    if (market.get('price') or 0) and not args.paid_ok:
        need('paid_plugin', '%s costs $%s: ask the consultant; it must be bought on %s with the account connected in '
             'Modules > Market, then run again with --paid-ok' % (name, market.get('price'), MARKET_URL))
    version = (market.get('latestVersion') or {}).get('name')
    before = project_status(admin, token, name)
    if before.get('error') == 'forbidden':
        need('plugin_permission', 'the signed-in admin cannot install modules: approve the CLI login with a super admin')
    if not (before.get('installed') and version_tuple(before.get('version')) >= version_tuple(version)):
        print('INSTALLING %s %s' % (name, version), flush=True)
        res = http('POST', admin + '/api/v1/projects/%s/%s/install?marketUrl=%s' % (
            urllib.parse.quote(name), urllib.parse.quote(version), urllib.parse.quote(MARKET_URL)),
            body=b'', token=token, timeout=600)
        if res.status not in (200, 204):
            die('install %s failed: HTTP %s %s' % (name, res.status, res.text()[:300]))
        log_change(cfg, {'type': 'install', 'project': name, 'version': version, 'previous': before.get('version')})
    types = market.get('includeModuleTypes') or before.get('module_types') or []
    for _ in range(6):
        print('ACTIVATING %s (%s)' % (name, ','.join(types)), flush=True)
        res = http('POST', admin + '/api/v1/projects/%s/activate' % urllib.parse.quote(name),
                   body={'moduleTypes': types, 'restart': False}, token=token, timeout=120)
        if res.status in (0, 200, 204):
            return types
        data = res.json() if res.status == 403 else None
        deps = []
        for key in DEP_KEYS:
            for item in (data or {}).get(key) or []:
                dep = item.get('projectName') if isinstance(item, dict) else item
                if dep and dep not in deps:
                    deps.append(str(dep))
        if not deps:
            die('activate %s failed: HTTP %s %s' % (name, res.status, res.text()[:300]))
        print('DEPENDENCIES of %s: %s' % (name, ','.join(deps)), flush=True)
        for dep in deps:
            install_one(cfg, token, dep, args, chain + (name,))
    die('activate %s still fails after installing its dependencies' % name)


def wait_admin(admin, seconds):
    start = datetime.datetime.now().timestamp()
    import time
    time.sleep(8)
    while datetime.datetime.now().timestamp() - start < seconds:
        res = http('GET', admin + '/', timeout=5)
        if res.status and res.status < 500:
            return True
        time.sleep(3)
    return False


def cmd_install(args):
    cfg = client_config(args)
    token = require_token(cfg)
    last_types = []
    for name in args.names:
        last_types = install_one(cfg, token, name, args)
    if args.no_restart:
        out('RESULT_RESTART_NEEDED', 'true')
        return
    print('RESTARTING admin and web once (1-3 minutes)', flush=True)
    http('POST', cfg['adminUrl'] + '/api/v1/projects/%s/activate' % urllib.parse.quote(args.names[-1]),
         body={'moduleTypes': last_types, 'restart': True}, token=token, timeout=120)
    if not wait_admin(cfg['adminUrl'], args.timeout):
        die('the admin did not come back within %d seconds' % args.timeout)
    token = require_token(cfg)
    for name in args.names:
        st = project_status(cfg['adminUrl'], token, name)
        out('RESULT_' + name, '%s active=%s' % (st.get('version'), ','.join(st.get('active_types') or []) or 'none'))


def ledger_path(cfg):
    return os.path.join(cfg['_dir'], 'ledger.json')


def load_ledger(cfg):
    return read_json(ledger_path(cfg), {'items': []}) or {'items': []}


def find_req(ledger, rid):
    rid = rid.upper()
    for it in ledger['items']:
        if it['id'] == rid:
            return it
    die('no requirement %s' % rid)


def cmd_req_add(args):
    cfg = client_config(args)
    ledger = load_ledger(cfg)
    texts = list(args.text or [])
    if args.file:
        texts += [l.strip(' -*\t') for l in read_text(args.file).splitlines() if l.strip(' -*\t')]
    if not texts:
        die('give the requirement text or --file')
    for text in texts:
        rid = 'R%03d' % (len(ledger['items']) + 1)
        ledger['items'].append({
            'id': rid, 'text': text, 'source': args.source, 'level': args.level, 'way': args.way,
            'plugins': [p for p in (args.plugins or '').split(',') if p], 'status': 'new', 'estimate': args.estimate or '',
            'note': '', 'links': [], 'createdAt': now_iso(), 'updatedAt': now_iso(),
        })
        out('RESULT_ADDED', '%s %s' % (rid, text))
    write_json(ledger_path(cfg), ledger)


def cmd_req_set(args):
    cfg = client_config(args)
    ledger = load_ledger(cfg)
    for rid in args.ids:
        it = find_req(ledger, rid)
        for key in ('status', 'level', 'way', 'estimate', 'note', 'text'):
            value = getattr(args, key, None)
            if value is not None:
                it[key] = value
        if args.plugins is not None:
            it['plugins'] = [p for p in args.plugins.split(',') if p]
        if args.link:
            it['links'] = list(dict.fromkeys((it.get('links') or []) + args.link))
        it['updatedAt'] = now_iso()
        out('RESULT_UPDATED', '%s %s level=%s way=%s' % (it['id'], it['status'], it.get('level'), it.get('way')))
    write_json(ledger_path(cfg), ledger)


def cmd_req_list(args):
    cfg = client_config(args)
    ledger = load_ledger(cfg)
    for it in ledger['items']:
        if args.status and it['status'] not in args.status.split(','):
            continue
        print('%s [%s] L%s %s %s | %s%s' % (it['id'], it['status'], it.get('level') or '?', it.get('way') or '?',
                                           ','.join(it.get('plugins') or []) or '-', it['text'],
                                           (' | ' + it['note']) if it.get('note') else ''))
    counts = {}
    for it in ledger['items']:
        counts[it['status']] = counts.get(it['status'], 0) + 1
    out('RESULT_COUNTS', ','.join('%s:%s' % kv for kv in sorted(counts.items())) or 'empty')


REPORT_TEXT = {
    'vi': {
        'title': 'Biên bản demo', 'date': 'Ngày', 'site': 'Trang demo', 'admin': 'Trang quản trị',
        'live': 'Đã chạy thật trên hệ thống', 'demo': 'Đã có bản demo (dữ liệu mô phỏng, chưa phải bản chính thức)',
        'next': 'Làm tiếp trong buổi', 'overnight': 'Gửi bản demo vào hôm sau',
        'info': 'Cần khách hàng cung cấp thêm', 'notfit': 'Chưa phù hợp / cần thảo luận thêm',
        'plugins': 'Plugin sử dụng', 'none': 'Không có', 'estimate': 'Ước lượng', 'links': 'Liên kết',
        'note': 'Ghi chú',
    },
    'en': {
        'title': 'Demo minutes', 'date': 'Date', 'site': 'Demo site', 'admin': 'Admin',
        'live': 'Running for real on the system', 'demo': 'Demo ready (simulated data, not the final build)',
        'next': 'Next in this session', 'overnight': 'Demo delivered tomorrow',
        'info': 'Needs more input from the client', 'notfit': 'Not a fit yet / to discuss',
        'plugins': 'Plugins used', 'none': 'None', 'estimate': 'Estimate', 'links': 'Links', 'note': 'Note',
    },
}


def cmd_report(args):
    cfg = client_config(args)
    ledger = load_ledger(cfg)
    t = REPORT_TEXT.get(args.lang or cfg.get('language') or 'vi', REPORT_TEXT['en'])
    lines = ['# %s - %s' % (t['title'], cfg.get('client')), '',
             '- %s: %s' % (t['date'], datetime.date.today().isoformat())]
    if cfg.get('webUrl'):
        lines.append('- %s: %s' % (t['site'], cfg['webUrl']))
    if args.with_admin:
        lines.append('- %s: %s' % (t['admin'], cfg['adminUrl']))
    groups = [('live', ('live',)), ('demo', ('demo',)), ('next', ('next-session', 'new')), ('overnight', ('overnight',)),
              ('info', ('needs-info',)), ('notfit', ('not-fit',))]
    for key, statuses in groups:
        items = [it for it in ledger['items'] if it['status'] in statuses]
        if not items:
            continue
        lines += ['', '## ' + t[key], '']
        for it in items:
            extra = []
            if it.get('estimate'):
                extra.append('%s: %s' % (t['estimate'], it['estimate']))
            if it.get('note'):
                extra.append(it['note'])
            if it.get('links'):
                extra.append('%s: %s' % (t['links'], ', '.join(it['links'])))
            lines.append('- **%s** %s%s' % (it['id'], it['text'], (' - ' + '; '.join(extra)) if extra else ''))
    plugins = sorted({p for it in ledger['items'] if it['status'] != 'dropped' for p in it.get('plugins') or []})
    lines += ['', '## ' + t['plugins'], '', ', '.join(plugins) if plugins else t['none'], '']
    target = args.out or os.path.join(cfg['_dir'], 'reports', 'report-%s.md' % stamp())
    write_text(target, '\n'.join(lines))
    out('RESULT_REPORT', os.path.abspath(target))


def app_dir(cfg, slug):
    return os.path.join(cfg['_dir'], 'apps', slug)


def cmd_app_new(args):
    cfg = client_config(args)
    slug = slugify(args.slug)
    folder = app_dir(cfg, slug)
    if os.path.exists(folder) and not args.force:
        die('%s exists (use --force to overwrite the template files)' % folder)
    os.makedirs(folder, exist_ok=True)
    for name in os.listdir(str(TEMPLATE_DIR)):
        shutil.copy(str(TEMPLATE_DIR / name), os.path.join(folder, name))
    meta = read_json(os.path.join(folder, 'meta.json'), {}) or {}
    meta.update({'slug': slug, 'title': args.title or slug, 'store': args.store, 'language': cfg.get('language') or 'vi',
                 'requirements': [r.upper() for r in (args.req or [])]})
    write_json(os.path.join(folder, 'meta.json'), meta)
    out('RESULT_APP_DIR', os.path.abspath(folder))
    out('RESULT_FILES', 'index.html, app.css, app.js, seed.json, meta.json')


INLINE_RE = re.compile(r'<!--\s*@(inline|seed|config)\s*([^\s>]*)\s*-->')


def build_app(cfg, folder, store=None):
    meta = read_json(os.path.join(folder, 'meta.json'), {}) or {}
    store = store or meta.get('store') or 'local'
    html = read_text(os.path.join(folder, 'index.html'))
    seed_path = os.path.join(folder, 'seed.json')
    seed = read_json(seed_path, {}) if os.path.isfile(seed_path) else {}
    if seed is None:
        die('%s is not valid JSON' % seed_path)
    seed_text = json.dumps(seed, ensure_ascii=False).replace('</', '<\\/')
    config = {
        'app': meta.get('slug'), 'store': store, 'lang': meta.get('language') or 'vi',
        'seedVersion': stable_hash(seed_text),
        'api': meta.get('api') or {}, 'roles': meta.get('roles') or [],
    }

    def repl(m):
        kind, arg = m.group(1), m.group(2)
        if kind == 'config':
            return '<script>window.EZY_DEMO=%s;</script>' % json.dumps(config, ensure_ascii=False).replace('</', '<\\/')
        if kind == 'seed':
            return '<script type="application/json" id="ezy-demo-seed">%s</script>' % seed_text
        if arg == 'store.js':
            body = read_text(str(STORE_JS))
        else:
            p = os.path.join(folder, arg)
            if not os.path.isfile(p):
                die('index.html inlines %s, which does not exist' % arg)
            body = read_text(p)
        if arg.endswith('.css'):
            return '<style>\n%s\n</style>' % body
        return '<script>\n%s\n</script>' % body.replace('</script', '<\\/script')

    built = INLINE_RE.sub(repl, html)
    write_text(os.path.join(folder, 'dist', 'content.html'), built)
    return meta, built


def stable_hash(text):
    h = 0
    for ch in text:
        h = (h * 131 + ord(ch)) % 1000000007
    return str(h)


def get_page(admin, token, slug):
    res = http('GET', admin + '/ezyarticle/api/v1/post-by-slug/' + urllib.parse.quote(slug), token=token)
    if res.status == 404:
        return None
    if res.status == 403:
        need('content_permission', 'the signed-in admin cannot manage EzyArticle posts')
    if res.status != 200:
        die('cannot read page %s: HTTP %s %s' % (slug, res.status, res.text()[:300]))
    return res.json() or {}


def save_page(admin, token, page, publish):
    res = http('POST', admin + SAVE_SIMPLY_API + ('?publish=true' if publish else ''), body=page, token=token, timeout=120)
    if res.status == 403:
        need('content_permission', 'the signed-in admin cannot save EzyArticle posts')
    if res.status not in (200, 204):
        die('save failed: HTTP %s %s' % (res.status, res.text()[:400]))
    return res.json() or {}


def cmd_app_build(args):
    cfg = client_config(args)
    folder = app_dir(cfg, args.slug)
    _, built = build_app(cfg, folder, args.store)
    out('RESULT_BUILT', os.path.abspath(os.path.join(folder, 'dist', 'content.html')))
    out('RESULT_SIZE', len(built.encode('utf-8')))


def cmd_app_push(args):
    cfg = client_config(args)
    folder = app_dir(cfg, args.slug)
    if not os.path.isfile(os.path.join(folder, 'index.html')):
        die('no app %s (run app new first)' % folder)
    token = require_token(cfg)
    meta, built = build_app(cfg, folder, args.store)
    slug = meta.get('slug') or args.slug
    admin = cfg['adminUrl']
    existing = get_page(admin, token, slug)
    backup = ''
    if existing:
        backup = os.path.join(folder, '.backups', stamp() + '.json')
        write_json(backup, existing)
    status = 'DRAFT' if args.draft else 'PUBLISHED'
    page = {
        'slug': slug, 'postType': 'STANDALONE_PAGE', 'title': meta.get('title') or slug,
        'summary': meta.get('summary') or '', 'content': built, 'additionalHead': '', 'additionalFoot': '',
        'contentType': 'HTML', 'status': status,
    }
    saved = save_page(admin, token, page, status == 'PUBLISHED')
    log_change(cfg, {'type': 'page', 'slug': slug, 'backup': backup or None, 'store': args.store or meta.get('store')})
    out('RESULT_SAVED', 'id=%s status=%s' % (saved.get('id'), saved.get('status') or status))
    out('RESULT_BACKUP', backup or 'none (new page)')
    if cfg.get('webUrl'):
        out('RESULT_URL', '%s/%s' % (cfg['webUrl'], slug))
    out('RESULT_PREVIEW', '%s/ezyarticle/pages/%s/preview' % (admin, urllib.parse.quote(slug)))


def cmd_app_restore(args):
    cfg = client_config(args)
    folder = app_dir(cfg, args.slug)
    root = os.path.join(folder, '.backups')
    source = args.backup
    if not source:
        items = sorted(f for f in os.listdir(root) if f.endswith('.json')) if os.path.isdir(root) else []
        if not items:
            die('no backup in %s' % root)
        source = os.path.join(root, items[-1])
    old = read_json(source)
    if not old:
        die('cannot read %s' % source)
    token = require_token(cfg)
    page = {k: old.get(k) or '' for k in ('slug', 'title', 'summary', 'content', 'additionalHead', 'additionalFoot')}
    page.update({'postType': old.get('postType') or 'STANDALONE_PAGE', 'contentType': old.get('contentType') or 'HTML',
                 'status': old.get('status') or 'PUBLISHED'})
    save_page(cfg['adminUrl'], token, page, page['status'] == 'PUBLISHED')
    log_change(cfg, {'type': 'page-restore', 'slug': page['slug'], 'from': source})
    out('RESULT_RESTORED', source)


def cmd_app_list(args):
    cfg = client_config(args)
    root = os.path.join(cfg['_dir'], 'apps')
    for name in sorted(os.listdir(root)) if os.path.isdir(root) else []:
        meta = read_json(os.path.join(root, name, 'meta.json'), {}) or {}
        print('%s | %s | store=%s | req=%s' % (name, meta.get('title'), meta.get('store'), ','.join(meta.get('requirements') or [])))


def cmd_call(args):
    cfg = client_config(args)
    method = args.method.upper()
    base = cfg.get('webUrl') if args.web else cfg['adminUrl']
    if not base:
        die('no web URL known: run check or init --web-url')
    token = None if args.web else require_token(cfg)
    body = None
    if args.json_file:
        body = json.loads(read_text(args.json_file))
    elif args.json is not None:
        body = json.loads(args.json)
    if method in WRITE_METHODS and not args.web and args.backup_get:
        before = http('GET', base + args.backup_get, token=token)
        if before.status == 200:
            path = os.path.join(cfg['_dir'], 'notes', 'backup-%s.json' % stamp())
            write_text(path, before.text())
            out('RESULT_BACKUP', os.path.abspath(path))
    res = http(method, base + args.path, body=body if body is not None else (b'' if method in WRITE_METHODS else None),
               token=token, timeout=args.timeout)
    if method in WRITE_METHODS:
        log_change(cfg, {'type': 'api', 'method': method, 'path': args.path, 'web': bool(args.web),
                         'status': res.status, 'body': body if not args.no_log_body else '(hidden)'})
    print('HTTP %s' % res.status)
    data = res.json()
    text = json.dumps(data, ensure_ascii=False, indent=2) if data is not None else res.text()
    if args.max_chars and len(text) > args.max_chars:
        text = text[:args.max_chars] + '\n... (%d more chars, raise --max-chars)' % (len(text) - args.max_chars)
    print(text)
    sys.exit(2 if res.status >= 400 or res.status == 0 else 0)


def cmd_changes(args):
    cfg = client_config(args)
    path = os.path.join(cfg['_dir'], 'changes.jsonl')
    if not os.path.isfile(path):
        out('RESULT_CHANGES', 'none')
        return
    lines = read_text(path).splitlines()
    for line in lines[-args.last:]:
        e = json.loads(line)
        desc = e.get('slug') or e.get('project') or ('%s %s' % (e.get('method'), e.get('path')))
        print('%s %s %s %s' % (e.get('at'), e.get('type'), desc, e.get('status') or e.get('backup') or ''))


def cmd_web_check(args):
    cfg = client_config(args)
    web = cfg.get('webUrl')
    if not web:
        die('no web URL known: run check or init --web-url')
    failed = False
    for path in args.path:
        res = http('GET', web + path, timeout=30)
        html = res.text() if res.status == 200 else ''
        problems = []
        if res.status != 200:
            problems.append('http_%s' % res.status)
        for marker in ('ezy:replace', 'ezy:block', 'th:text', '<!-- @inline', '<!-- @seed'):
            if marker in html:
                problems.append('unrendered %s' % marker)
        for text in args.expect or []:
            if text not in html:
                problems.append('missing "%s"' % text)
        out('page ' + path, 'ok' if not problems else '; '.join(problems))
        failed = failed or bool(problems)
    sys.exit(1 if failed else 0)


def cmd_transcribe(args):
    cfg = client_config(args)
    src = os.path.abspath(args.file)
    if not os.path.isfile(src):
        die('no file %s' % src)
    target_dir = os.path.join(cfg['_dir'], 'inputs')
    base = os.path.splitext(os.path.basename(src))[0]
    lang = args.lang or cfg.get('language') or 'vi'
    if shutil.which('whisper'):
        cmd = ['whisper', src, '--language', lang, '--model', args.model, '--output_format', 'txt', '--output_dir', target_dir]
    elif shutil.which('whisper-ctranslate2'):
        cmd = ['whisper-ctranslate2', src, '--language', lang, '--model', args.model, '--output_format', 'txt',
               '--output_dir', target_dir]
    else:
        need('transcriber_missing', 'no speech-to-text tool: ask the consultant to install one (needs ffmpeg): '
             '"pipx install openai-whisper" (or "pip install whisper-ctranslate2", faster on CPU), or paste a transcript '
             'from their meeting tool instead')
    print('TRANSCRIBING %s with %s (model %s), this can take a while' % (src, cmd[0], args.model), flush=True)
    code = subprocess.call(cmd)
    if code != 0:
        die('transcription failed with exit code %s' % code)
    out('RESULT_TRANSCRIPT', os.path.abspath(os.path.join(target_dir, base + '.txt')))


MODULE_FOLDERS = {
    'admin-plugin': ('admin', 'plugins'),
    'web-plugin': ('web', 'plugins'),
    'socket-plugin': ('socket', 'plugins'),
    'theme': ('web', 'themes'),
}


def read_env_file(path):
    values = {}
    try:
        for line in read_text(path).splitlines():
            if '=' in line and not line.lstrip().startswith('#'):
                k, v = line.split('=', 1)
                values[k.strip()] = v.strip().strip("'").strip('"')
    except OSError:
        pass
    return values


class LocalInstall(object):
    def __init__(self, folder):
        self.dir = os.path.abspath(os.path.expanduser(folder))
        self.state = read_env_file(os.path.join(self.dir, '.ezy', 'state.env'))
        if not self.state:
            die('%s is not an installation made by the ezyplatform-install skill (no .ezy/state.env)' % self.dir)
        self.docker = self.state.get('MODE') == 'docker'
        self.project = self.state.get('PROJECT_NAME') or 'ezyplatform'
        self.home = '/app/ezyplatform' if self.docker else os.path.join(self.dir, 'ezyplatform')

    def compose(self):
        base = ['docker', 'compose']
        if subprocess.run(base + ['version'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode != 0:
            base = ['docker-compose']
        cmd = base + ['-p', self.project, '-f', os.path.join(self.dir, 'docker-compose.yml')]
        if os.path.isfile(os.path.join(self.dir, '.env')):
            cmd += ['--env-file', os.path.join(self.dir, '.env')]
        return cmd

    def run(self, cmd, timeout=900, env=None, cwd=None):
        proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=timeout, env=env, cwd=cwd)
        return proc.returncode, proc.stdout.decode('utf-8', 'replace')

    def java_env(self):
        env = dict(os.environ)
        jdk = self.state.get('JAVA_HOME_DIR') or ''
        if not jdk:
            root = os.path.join(self.dir, 'jdk')
            for r, _, files in os.walk(root):
                if os.path.basename(r) == 'bin' and 'java' in files:
                    jdk = os.path.dirname(r)
                    break
        if jdk:
            env['JAVA_HOME'] = jdk
            env['PATH'] = os.path.join(jdk, 'bin') + os.pathsep + env.get('PATH', '')
        return env

    def cli(self, command):
        print('RUN cli %s' % command, flush=True)
        if self.docker:
            return self.run(self.compose() + ['exec', '-T', '-w', self.home, 'ezyplatform', 'bash', 'cli.sh', command])
        return self.run(['sh', 'cli.sh', command], env=self.java_env(), cwd=self.home)

    def module_types(self, name):
        if self.docker:
            script = ' '.join('[ -f %s/%s/%s/%s/module.properties ] && echo %s;' % (self.home, a, b, name, t)
                              for t, (a, b) in MODULE_FOLDERS.items())
            _, text = self.run(self.compose() + ['exec', '-T', 'ezyplatform', 'sh', '-c', script + ' true'])
            return [t for t in text.split() if t in MODULE_FOLDERS]
        return [t for t, (a, b) in MODULE_FOLDERS.items()
                if os.path.isfile(os.path.join(self.home, a, b, name, 'module.properties'))]

    def sql(self, statement):
        if self.docker:
            script = 'mysql -uezyplatform -p"$MYSQL_PASSWORD" --default-character-set=utf8mb4 -N ezyplatform -e "$0"'
            return self.run(self.compose() + ['exec', '-T', 'mysql', 'sh', '-c', script, statement], timeout=120)
        secrets = read_env_file(os.path.join(self.dir, '.ezy', 'secrets.env'))
        mysql = os.path.join(self.state.get('MYSQL_HOME') or '', 'bin', 'mysql') if self.state.get('MYSQL_HOME') else 'mysql'
        env = dict(os.environ, MYSQL_PWD=secrets.get('DB_PASSWORD', ''))
        return self.run([mysql, '-h127.0.0.1', '-P', self.state.get('MYSQL_PORT') or '3306', '-uezyplatform',
                         '--default-character-set=utf8mb4', '-N', 'ezyplatform', '-e', statement], timeout=120, env=env)

    def restart(self):
        print('RESTARTING EzyPlatform (1-3 minutes)', flush=True)
        if self.docker:
            return self.run(self.compose() + ['restart', 'ezyplatform'], timeout=300)
        ctl = os.path.join(self.dir, 'ezyplatform-ctl.sh')
        code, text = self.run(['bash', ctl, 'stop'], timeout=300)
        code2, text2 = self.run(['bash', ctl, 'start'], timeout=900)
        return code or code2, text + text2


def cmd_local_bootstrap(args):
    cfg = client_config(args)
    inst = LocalInstall(args.dir)
    admin = cfg['adminUrl']
    if inst.state.get('ADMIN_PORT') and ':%s' % inst.state['ADMIN_PORT'] not in admin:
        die('the client admin URL %s does not use the admin port %s of %s: refusing to touch another installation'
            % (admin, inst.state['ADMIN_PORT'], inst.dir))
    out('install', '%s (%s%s)' % (inst.dir, 'docker project ' if inst.docker else 'native', inst.project if inst.docker else ''))
    changed = False
    types = inst.module_types('ezylogin')
    if not types:
        code, text = inst.cli('install ezylogin')
        print(text[-1200:])
        types = inst.module_types('ezylogin')
        if not types:
            die('ezylogin was not installed; read the output above')
        changed = True
    probe = http('POST', admin + '/ezylogin/api/v1/cli/me/token', body={}, timeout=20)
    if probe.status == 404 or changed:
        for t in types:
            code, text = inst.cli('activate %s ezylogin' % t)
            print(text[-400:])
        changed = True
    code, text = inst.sql("SELECT setting_value FROM ezy_settings WHERE setting_name = 'ezylogin_allow_admin_cli_login'")
    if code != 0:
        die('cannot read ezy_settings: %s' % text[-300:])
    before = [l for l in text.splitlines() if l.strip() and 'Warning' not in l]
    out('cli_login_before', before[-1] if before else 'not set')
    if not before or before[-1].strip().lower() != 'true':
        write_json(os.path.join(cfg['_dir'], 'notes', 'setting-backup-%s.json' % stamp()),
                   {'ezylogin_allow_admin_cli_login': before[-1] if before else None})
        code, text = inst.sql("INSERT INTO ezy_settings (setting_name, data_type, setting_value, created_at, updated_at) "
                              "VALUES ('ezylogin_allow_admin_cli_login', 'BOOLEAN', 'true', NOW(), NOW()) "
                              "ON DUPLICATE KEY UPDATE setting_value = VALUES(setting_value), updated_at = NOW()")
        if code != 0:
            die('cannot write ezy_settings: %s' % text[-300:])
        log_change(cfg, {'type': 'setting', 'name': 'ezylogin_allow_admin_cli_login', 'value': 'true'})
    if changed:
        code, text = inst.restart()
        if code != 0:
            die('restart failed: %s' % text[-500:])
        if not wait_admin(admin, args.timeout):
            die('the admin did not come back within %d seconds' % args.timeout)
    probe = http('POST', admin + '/ezylogin/api/v1/cli/me/token', body={}, timeout=20)
    status = {400: 'enabled', 403: 'disabled', 404: 'not-installed'}.get(probe.status, 'http_%s' % probe.status)
    out('RESULT_EZYLOGIN_CLI', status)
    if status != 'enabled':
        die('EzyLogin CLI login is %s after bootstrap' % status)


def cmd_local_jars(args):
    inst = LocalInstall(args.dir)
    target = os.path.abspath(args.out)
    os.makedirs(target, exist_ok=True)
    for name in args.modules:
        for t, (a, b) in MODULE_FOLDERS.items():
            src = '%s/%s/%s/%s/lib' % (inst.home, a, b, name)
            dst = os.path.join(target, name, t)
            if inst.docker:
                os.makedirs(dst, exist_ok=True)
                code, _ = inst.run(inst.compose() + ['cp', 'ezyplatform:%s/.' % src, dst], timeout=300)
                if code != 0:
                    shutil.rmtree(dst, ignore_errors=True)
                    continue
            elif os.path.isdir(src):
                shutil.copytree(src, dst, dirs_exist_ok=True)
            else:
                continue
            out('RESULT_JARS_%s_%s' % (name, t.replace('-', '_')), dst)


class ClassFile(object):
    def __init__(self, data):
        self.d = data
        self.p = 0
        self.cp = [None]
        self.parse()

    def u1(self):
        v = self.d[self.p]
        self.p += 1
        return v

    def u2(self):
        v = struct.unpack_from('>H', self.d, self.p)[0]
        self.p += 2
        return v

    def u4(self):
        v = struct.unpack_from('>I', self.d, self.p)[0]
        self.p += 4
        return v

    def utf(self, i):
        e = self.cp[i] if 0 < i < len(self.cp) else None
        return e[1] if e and e[0] == 1 else ''

    def cls(self, i):
        e = self.cp[i] if 0 < i < len(self.cp) else None
        return self.utf(e[1]) if e and e[0] == 7 else ''

    def parse(self):
        if self.u4() != 0xCAFEBABE:
            raise ValueError('not a class file')
        self.p += 4
        count = self.u2()
        i = 1
        while i < count:
            tag = self.u1()
            if tag == 1:
                n = self.u2()
                self.cp.append((1, self.d[self.p:self.p + n].decode('utf-8', 'replace')))
                self.p += n
            elif tag in (7, 8, 16, 19, 20):
                self.cp.append((tag, self.u2()))
            elif tag == 15:
                self.cp.append((tag, self.d[self.p:self.p + 3]))
                self.p += 3
            elif tag in (3, 4, 9, 10, 11, 12, 17, 18):
                self.cp.append((tag, self.d[self.p:self.p + 4]))
                self.p += 4
            elif tag in (5, 6):
                self.cp.append((tag, self.d[self.p:self.p + 8]))
                self.cp.append(None)
                self.p += 8
                i += 1
            else:
                raise ValueError('bad constant tag %s' % tag)
            i += 1
        self.access = self.u2()
        self.name = self.cls(self.u2())
        self.super = self.cls(self.u2())
        interfaces = self.u2()
        self.p += 2 * interfaces
        self.fields = [self.member() for _ in range(self.u2())]
        self.methods = [self.member() for _ in range(self.u2())]
        self.attrs = self.attributes()

    def member(self):
        access = self.u2()
        name = self.utf(self.u2())
        desc = self.utf(self.u2())
        return {'access': access, 'name': name, 'desc': desc, 'attrs': self.attributes()}

    def attributes(self):
        attrs = {}
        for _ in range(self.u2()):
            name = self.utf(self.u2())
            n = self.u4()
            attrs[name] = (self.p, n)
            self.p += n
        return attrs

    def annotations(self, attrs, key='RuntimeVisibleAnnotations'):
        if key not in attrs:
            return []
        save = self.p
        self.p = attrs[key][0]
        result = [self.annotation() for _ in range(self.u2())]
        self.p = save
        return result

    def param_annotations(self, attrs):
        key = 'RuntimeVisibleParameterAnnotations'
        if key not in attrs:
            return []
        save = self.p
        self.p = attrs[key][0]
        result = []
        for _ in range(self.u1()):
            result.append([self.annotation() for _ in range(self.u2())])
        self.p = save
        return result

    def annotation(self):
        typ = self.utf(self.u2())
        values = {}
        for _ in range(self.u2()):
            name = self.utf(self.u2())
            values[name] = self.element()
        return (typ, values)

    def element(self):
        tag = chr(self.u1())
        if tag == 's':
            return self.utf(self.u2())
        if tag in 'BCDFIJSZ':
            self.u2()
            return None
        if tag == 'e':
            self.u2()
            return self.utf(self.u2())
        if tag == 'c':
            return self.utf(self.u2())
        if tag == '@':
            return self.annotation()
        if tag == '[':
            return [self.element() for _ in range(self.u2())]
        raise ValueError('bad element tag ' + tag)

    def signature(self, attrs):
        if 'Signature' not in attrs:
            return ''
        return self.utf(struct.unpack_from('>H', self.d, attrs['Signature'][0])[0])

    def param_names(self, method):
        attrs = method['attrs']
        if 'MethodParameters' in attrs:
            p = attrs['MethodParameters'][0]
            n = self.d[p]
            names = []
            for k in range(n):
                idx = struct.unpack_from('>H', self.d, p + 1 + k * 4)[0]
                names.append(self.utf(idx) if idx else '')
            return names
        if 'Code' not in attrs:
            return []
        p, _ = attrs['Code']
        code_len = struct.unpack_from('>I', self.d, p + 4)[0]
        q = p + 8 + code_len
        exc = struct.unpack_from('>H', self.d, q)[0]
        q += 2 + exc * 8
        slots = {}
        for _ in range(struct.unpack_from('>H', self.d, q)[0]):
            name = self.utf(struct.unpack_from('>H', self.d, q + 2)[0])
            length = struct.unpack_from('>I', self.d, q + 4)[0]
            if name == 'LocalVariableTable':
                r = q + 8
                for k in range(struct.unpack_from('>H', self.d, r)[0]):
                    _, _, ni, _, slot = struct.unpack_from('>HHHHH', self.d, r + 2 + k * 10)
                    slots[slot] = self.utf(ni)
            q += 6 + length
        types = parse_params(method['desc'])
        slot = 0 if method['access'] & 0x0008 else 1
        names = []
        for t in types:
            names.append(slots.get(slot, ''))
            slot += 2 if t in ('long', 'double') else 1
        return names


PRIMS = {'B': 'byte', 'C': 'char', 'D': 'double', 'F': 'float', 'I': 'int', 'J': 'long', 'S': 'short', 'Z': 'boolean', 'V': 'void'}


def read_type(desc, i):
    dims = 0
    while desc[i] == '[':
        dims += 1
        i += 1
    if desc[i] == 'L':
        depth = 0
        j = i
        while True:
            c = desc[j]
            if c == '<':
                depth += 1
            elif c == '>':
                depth -= 1
            elif c == ';' and depth == 0:
                break
            j += 1
        name = simple_type(desc[i + 1:j])
        i = j + 1
    elif desc[i] in 'T':
        j = desc.index(';', i)
        name = desc[i + 1:j]
        i = j + 1
    else:
        name = PRIMS.get(desc[i], desc[i])
        i += 1
    return name + '[]' * dims, i


def simple_type(raw):
    if '<' in raw:
        base, rest = raw.split('<', 1)
        inner = rest[:-1]
        args = []
        k = 0
        while k < len(inner):
            if inner[k] in '+-':
                k += 1
            if inner[k] == '*':
                args.append('?')
                k += 1
                continue
            t, k = read_type(inner, k)
            args.append(t)
        return base.split('/')[-1].split('$')[-1] + '<' + ','.join(args) + '>'
    return raw.split('/')[-1].split('$')[-1]


def parse_params(desc):
    types = []
    i = 1
    while desc[i] != ')':
        t, i = read_type(desc, i)
        types.append(t)
    return types


def param_raw_types(desc):
    raws = []
    i = 1
    while desc[i] != ')':
        start = i
        while desc[i] == '[':
            i += 1
        if desc[i] == 'L':
            i = desc.index(';', i) + 1
        else:
            i += 1
        raws.append(desc[start:i])
    return raws


HTTP_ANN = {
    'Lcom/tvd12/ezyhttp/server/core/annotation/DoGet;': 'GET',
    'Lcom/tvd12/ezyhttp/server/core/annotation/DoPost;': 'POST',
    'Lcom/tvd12/ezyhttp/server/core/annotation/DoPut;': 'PUT',
    'Lcom/tvd12/ezyhttp/server/core/annotation/DoDelete;': 'DELETE',
}
ANN_PKG = 'Lcom/tvd12/ezyhttp/server/core/annotation/'


def iter_classes(paths):
    for path in paths:
        if os.path.isdir(path):
            for root, _, files in os.walk(path):
                for f in files:
                    full = os.path.join(root, f)
                    if f.endswith('.jar'):
                        for item in iter_jar(full):
                            yield item
                    elif f.endswith('.class'):
                        with open(full, 'rb') as fh:
                            yield full, fh.read()
        elif path.endswith('.jar'):
            for item in iter_jar(path):
                yield item


def iter_jar(path):
    try:
        with zipfile.ZipFile(path) as zf:
            for name in zf.namelist():
                if name.endswith('.class') and not name.startswith('META-INF/'):
                    yield path + '!' + name, zf.read(name)
    except zipfile.BadZipFile:
        return


def join_uri(a, b):
    a = (a or '').rstrip('/')
    b = b or ''
    if b and not b.startswith('/'):
        b = '/' + b
    return (a + b) or '/'


def detect_admin_module(paths):
    for path in paths:
        norm = os.path.abspath(path).replace(os.sep, '/')
        m = re.search(r'/admin/plugins/([^/]+)', norm) or re.search(r'/([^/]+)/admin-plugin(/|$)', norm)
        if m:
            return m.group(1)
        m = re.search(r'/([a-z0-9-]+)-admin-plugin-[^/]*\.jar$', norm)
        if m:
            return m.group(1)
    return ''


def to_dash_case(name):
    return re.sub(r'([a-z0-9])([A-Z])', r'\1-\2', name).replace('_', '-').lower()


def cmd_api_scan(args):
    admin_module = args.admin_module if args.admin_module is not None else detect_admin_module(args.paths)
    prefix = '/' + to_dash_case(admin_module) if admin_module else ''
    if prefix:
        print('NOTE: admin plugin %s: the admin serves its URIs under %s (call them on the admin URL)' % (admin_module, prefix))
    classes = {}
    for src, data in iter_classes(args.paths):
        try:
            cf = ClassFile(data)
        except (ValueError, IndexError, struct.error):
            continue
        classes[cf.name] = cf
    if not classes:
        die('no class found in %s' % ', '.join(args.paths))
    bodies = set()
    lines = []
    for name in sorted(classes):
        cf = classes[name]
        cann = dict(cf.annotations(cf.attrs))
        ctrl = cann.get(ANN_PKG + 'Controller;')
        if ctrl is None:
            continue
        base = ctrl.get('value') or ctrl.get('uri') or ''
        auth_cls = any(k.endswith('/Authenticated;') for k in cann)
        for m in cf.methods:
            mann = dict(cf.annotations(m['attrs']))
            verb = None
            ann = None
            for key, v in HTTP_ANN.items():
                if key in mann:
                    verb, ann = v, mann[key]
            if not verb:
                continue
            uri = join_uri(base, ann.get('value') or ann.get('uri') or '')
            if prefix and not (uri == prefix or uri.startswith(prefix + '/')):
                uri = join_uri(prefix, uri)
            if args.filter and not any(f in uri for f in args.filter):
                continue
            if args.api_only and '/api/' not in uri:
                continue
            names = cf.param_names(m)
            types = parse_params(m['desc'])
            raws = param_raw_types(m['desc'])
            pann = cf.param_annotations(m['attrs'])
            query = []
            body = ''
            for idx, t in enumerate(types):
                anns = dict(pann[idx]) if idx < len(pann) else {}
                pname = names[idx] if idx < len(names) else 'p%d' % idx
                if ANN_PKG + 'RequestParam;' in anns:
                    a = anns[ANN_PKG + 'RequestParam;']
                    query.append('%s:%s' % (a.get('value') or a.get('name') or pname, t))
                elif ANN_PKG + 'RequestBody;' in anns:
                    body = t
                    raw = raws[idx]
                    if raw.startswith('L'):
                        bodies.add(raw[1:-1])
            auth = auth_cls or any(k.endswith('/Authenticated;') for k in mann)
            lines.append('%-6s %s%s%s  [%s#%s%s]' % (
                verb, uri, ('?' + '&'.join(query)) if query else '', (' body=' + body) if body else '',
                name.split('/')[-1], m['name'], ', auth' if auth else ''))
    for line in lines:
        print(line)
    out('RESULT_ENDPOINTS', len(lines))
    if args.fields:
        for raw in sorted(bodies):
            print('\n%s {%s}' % (raw.split('/')[-1], ', '.join(class_fields(classes, raw))))


def class_fields(classes, name, depth=0):
    cf = classes.get(name)
    if not cf or depth > 5:
        return []
    fields = class_fields(classes, cf.super, depth + 1)
    for f in cf.fields:
        if f['access'] & 0x0008:
            continue
        sig = cf.signature(f['attrs'])
        t, _ = read_type(sig or f['desc'], 0)
        fields.append('%s:%s' % (f['name'], t))
    return fields


def main():
    parser = argparse.ArgumentParser(description='EzyPlatform consulting demo helper')
    parser.add_argument('--client', help='client workspace name (default: the current one)')
    sub = parser.add_subparsers(dest='cmd')

    def add(name, fn, help_text):
        p = sub.add_parser(name, help=help_text)
        p.set_defaults(fn=fn)
        p.add_argument('--client', default=argparse.SUPPRESS, help=argparse.SUPPRESS)
        return p

    p = add('fetch-skills', cmd_fetch_skills, 'download helper skills from the EzyPlatform skill library')
    p.add_argument('names', nargs='*', help=', '.join(HELPER_SKILLS))
    p.add_argument('--dest', default=str(Path.home() / '.claude' / 'skills'))
    p.add_argument('--force', action='store_true')

    p = add('init', cmd_init, 'create or update a client workspace and make it current')
    p.add_argument('client')
    p.add_argument('--display-name')
    p.add_argument('--admin-url')
    p.add_argument('--web-url')
    p.add_argument('--lang')
    p.add_argument('--industry')

    p = add('use', cmd_use, 'switch the current client')
    p.add_argument('client')

    add('check', cmd_check, 'admin, EzyLogin CLI, token, web URL, EzyArticle; prints READY or NEED')

    p = add('market', cmd_market, 'search the market (cached a day)')
    p.add_argument('query', nargs='*')
    p.add_argument('--category')
    p.add_argument('--refresh', action='store_true')

    p = add('plugins', cmd_plugins, 'status of plugins on the demo site')
    p.add_argument('names', nargs='+')

    p = add('install', cmd_install, 'install/upgrade/activate plugins with dependencies, restart once')
    p.add_argument('names', nargs='+')
    p.add_argument('--paid-ok', action='store_true')
    p.add_argument('--no-restart', action='store_true')
    p.add_argument('--timeout', type=int, default=300)

    p = add('req-add', cmd_req_add, 'add requirements to the ledger')
    p.add_argument('text', nargs='*')
    p.add_argument('--file', help='one requirement per line')
    p.add_argument('--source', default='typed', choices=('typed', 'transcript', 'audio', 'document'))
    p.add_argument('--level', type=int, choices=(1, 2, 3))
    p.add_argument('--way', choices=REQ_WAYS)
    p.add_argument('--plugins')
    p.add_argument('--estimate')

    p = add('req-set', cmd_req_set, 'update requirements')
    p.add_argument('ids', nargs='+')
    p.add_argument('--status', choices=REQ_STATUSES)
    p.add_argument('--level', type=int, choices=(1, 2, 3))
    p.add_argument('--way', choices=REQ_WAYS)
    p.add_argument('--plugins')
    p.add_argument('--estimate')
    p.add_argument('--note')
    p.add_argument('--text')
    p.add_argument('--link', action='append')

    p = add('req-list', cmd_req_list, 'list requirements')
    p.add_argument('--status', help='comma separated')

    p = add('report', cmd_report, 'write the meeting report (markdown) from the ledger')
    p.add_argument('--lang', choices=tuple(REPORT_TEXT))
    p.add_argument('--out')
    p.add_argument('--with-admin', action='store_true')

    p = add('app-new', cmd_app_new, 'create a page app from the template')
    p.add_argument('slug')
    p.add_argument('--title')
    p.add_argument('--store', default='local', choices=('local', 'api'))
    p.add_argument('--req', action='append', help='requirement id it serves')
    p.add_argument('--force', action='store_true')

    p = add('app-build', cmd_app_build, 'build dist/content.html without saving')
    p.add_argument('slug')
    p.add_argument('--store', choices=('local', 'api'))

    p = add('app-push', cmd_app_push, 'build, back up the server version and save the page (published by default)')
    p.add_argument('slug')
    p.add_argument('--store', choices=('local', 'api'))
    p.add_argument('--draft', action='store_true')

    p = add('app-restore', cmd_app_restore, 'save a backup of the page again (latest by default)')
    p.add_argument('slug')
    p.add_argument('--backup')

    add('app-list', cmd_app_list, 'list page apps')

    p = add('call', cmd_call, 'call an admin API (or --web) with the token; writes are logged')
    p.add_argument('method')
    p.add_argument('path')
    p.add_argument('--json')
    p.add_argument('--json-file')
    p.add_argument('--web', action='store_true')
    p.add_argument('--backup-get', help='GET this path first and keep the answer as a backup')
    p.add_argument('--no-log-body', action='store_true')
    p.add_argument('--max-chars', type=int, default=6000)
    p.add_argument('--timeout', type=int, default=120)

    p = add('changes', cmd_changes, 'show the change log of the demo site')
    p.add_argument('--last', type=int, default=30)

    p = add('web-check', cmd_web_check, 'load public pages and look for errors')
    p.add_argument('--path', action='append', required=True)
    p.add_argument('--expect', action='append')

    p = add('transcribe', cmd_transcribe, 'turn a meeting recording into text (needs whisper)')
    p.add_argument('file')
    p.add_argument('--lang')
    p.add_argument('--model', default='small')

    p = add('local-bootstrap', cmd_local_bootstrap, 'local/Docker install of ezyplatform-install: install EzyLogin, '
            'enable CLI login, restart')
    p.add_argument('--dir', required=True, help='installation folder (RESULT_DIR of ezyplatform-install)')
    p.add_argument('--timeout', type=int, default=300)

    p = add('local-jars', cmd_local_jars, 'copy the jars of modules from a local/Docker install (for api-scan)')
    p.add_argument('modules', nargs='+')
    p.add_argument('--dir', required=True)
    p.add_argument('--out', required=True)

    p = add('api-scan', cmd_api_scan, 'list the HTTP APIs of plugin jars (no JDK needed)')
    p.add_argument('paths', nargs='+', help='jar files or folders (e.g. <home>/admin/plugins/ecommerce/lib)')
    p.add_argument('--filter', action='append', help='keep URIs containing this text')
    p.add_argument('--fields', action='store_true', help='also print the fields of request bodies')
    p.add_argument('--api-only', action='store_true', help='skip view (HTML page) routes')
    p.add_argument('--admin-module', help='admin plugin name whose URIs get the /<module> prefix (detected from the path; '
                   'pass "" for web plugins whose path looks like an admin one)')

    args = parser.parse_args()
    if not getattr(args, 'fn', None):
        parser.print_help()
        sys.exit(1)
    args.fn(args)


if __name__ == '__main__':
    main()
