#!/usr/bin/env python3
import argparse
import glob
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
MARKET_URL = os.environ.get('EZY_MARKET_URL', 'https://ezyplatform.com').rstrip('/')
OPS_HOME = os.path.expanduser(os.environ.get('EZYOPS_HOME', '~/.ezyplatform/ops'))
TOOLS_HOME = os.path.expanduser(os.environ.get('EZYOPS_TOOLS', '~/.ezyplatform/tools'))
CFR_VERSION = '0.152'
CFR_URL = 'https://repo1.maven.org/maven2/org/benf/cfr/{0}/cfr-{0}.jar'
USER_AGENT = 'ezyplatform-operator/1.0'
TARGETS = ('admin', 'web', 'socket')
HTTP_ANNOTATION = re.compile(
    r'@Do(Get|Post|Put|Delete)\(\s*(?:(?:value|uri)\s*=\s*)?"([^"]*)"', re.S
)
CONTROLLER_ANNOTATION = re.compile(
    r'@Controller\(\s*(?:(?:value|uri)\s*=\s*)?"([^"]*)"'
)
MODULE_PATH = re.compile(r'/(admin|web|socket)/(plugins|themes|apps)/([^/]+)/')
PROJECT_MODULE_DIR = re.compile(r'/([A-Za-z0-9_.-]+?)-(admin|web|socket)-(plugin|app|theme)(?:-[0-9][^/]*)?/')
BUNDLE_PATH = re.compile(r'/bundles/([^/]+)/')


def die(message, code=1):
    print('ERROR: ' + message, file=sys.stderr)
    sys.exit(code)


def load_ezylogin():
    skills = os.path.join(HERE, '..', '..')
    candidates = [
        os.environ.get('EZYLOGIN_PY'),
        os.path.join(skills, 'ezyplatform-ezylogin-cli-login', 'scripts', 'ezylogin.py'),
        os.path.join(skills, 'ezylogin-cli', 'scripts', 'ezylogin.py'),
        os.path.join(HERE, 'ezylogin.py'),
    ] + sorted(glob.glob(os.path.join(skills, '*', 'scripts', 'ezylogin.py')))
    for candidate in candidates:
        if candidate and os.path.isfile(candidate):
            spec = importlib.util.spec_from_file_location('ezylogin', candidate)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            return module
    die('ezylogin.py not found: install the EzyLogin CLI skill (ezyplatform-ezylogin-cli-login) next to this skill or set EZYLOGIN_PY')


def site_dir(base):
    host = urllib.parse.urlparse(base).netloc or base
    path = os.path.join(OPS_HOME, re.sub(r'[^A-Za-z0-9_.-]', '_', host))
    os.makedirs(path, exist_ok=True)
    return path


def parse_json(text):
    try:
        return json.loads(text)
    except ValueError:
        return text[:500]


def site_get(ez, base, token, path):
    result = ez.raw_request(base, 'GET', path, token=token)
    status, text = result[0], result[1]
    return {'status': status, 'data': parse_json(text) if status < 400 else text[:300]}


def require_token(ez, base):
    token = ez.load_token(base)
    if not token:
        die('no token for %s: run `ezylogin.py login --base-url %s` first (after the user agrees)' % (base, base))
    return token


def cmd_discover(a):
    ez = load_ezylogin()
    base = ez.norm_base(a.base_url)
    if a.admin:
        ez.FORCE_ADMIN = True
    if not a.admin and not ez.is_admin(base):
        die('discover needs the ADMIN site URL (e.g. https://admin.example.com), pass --admin if the host has no admin. prefix')
    token = require_token(ez, base)
    site = {'baseUrl': base}
    paths = {
        'me': '/api/v1/admins/me',
        'myRoles': '/api/v1/admins/me/roles',
        'myPermissions': '/api/v1/admins/me/permissions',
        'platform': '/api/v1/platform/version',
        'allFeatures': '/api/v1/admin/features',
        'targetsStatus': '/api/v1/targets/status',
        'projectVersionStatus': '/api/v1/projects/version-status',
    }
    for key, path in paths.items():
        site[key] = site_get(ez, base, token, path)
    if site['me']['status'] == 401:
        die('token rejected (401): run `ezylogin.py login --force --base-url %s`' % base)
    modules = {}
    for target in TARGETS:
        for active in ('true', 'false'):
            result = site_get(ez, base, token, '/api/v1/modules?target=%s&active=%s' % (target, active))
            if result['status'] >= 400 or not isinstance(result['data'], dict):
                continue
            for module_type, items in result['data'].items():
                modules.setdefault(module_type, []).extend(items or [])
    site['modules'] = modules
    out = os.path.join(site_dir(base), 'site.json')
    with open(out, 'w') as f:
        json.dump(site, f, ensure_ascii=False, indent=2)
    print_site_summary(site, out)


def print_site_summary(site, out):
    me = site['me'].get('data') or {}
    perms = site['myPermissions'].get('data') or {}
    platform = site['platform'].get('data') or {}
    roles = site['myRoles'].get('data') or []
    print('Site: %s' % site['baseUrl'])
    if isinstance(me, dict):
        print('Admin: %s (id %s)' % (me.get('username'), me.get('id')))
    if isinstance(roles, list):
        print('Roles: %s' % ', '.join(str(r.get('name', r)) if isinstance(r, dict) else str(r) for r in roles))
    if isinstance(perms, dict):
        print('Super admin: %s, special admin: %s, allowed features: %d' % (
            perms.get('superAdmin'), perms.get('specialAdmin'), len(perms.get('features') or {})))
    if isinstance(platform, dict):
        print('Platform: %s (latest %s), Java %s' % (
            platform.get('currentVersion'), platform.get('latestVersion'), platform.get('javaVersion')))
    for module_type, items in sorted(site['modules'].items()):
        print('%s:' % module_type)
        for m in sorted(items, key=lambda x: x.get('name', '')):
            print('  %-24s v%-10s %s%s' % (
                m.get('name'), m.get('version'),
                'active' if m.get('active') else 'INACTIVE',
                (' -> new ' + m['newVersion']) if m.get('newVersion') else ''))
    features = site['allFeatures']
    if features['status'] < 400 and isinstance(features['data'], dict):
        print('All features (%d): %s' % (len(features['data']), ', '.join(sorted(features['data']))))
    else:
        print('All features: HTTP %s (needs admin_management), use your own permissions instead' % features['status'])
    print('Saved: %s' % out)


def load_site(base):
    base = base.rstrip('/')
    path = os.path.join(site_dir(base), 'site.json')
    if not os.path.isfile(path):
        die('no %s: run `ezyops.py discover --base-url %s` first' % (path, base))
    with open(path) as f:
        return json.load(f)


def cmd_features(a):
    site = load_site(a.base_url)
    source = site['allFeatures']
    features = source['data'] if source['status'] < 400 and isinstance(source['data'], dict) else None
    mine = (site['myPermissions'].get('data') or {})
    my_features = mine.get('features') or {} if isinstance(mine, dict) else {}
    if features is None or a.mine:
        features = my_features
    needle = (a.grep or '').lower()
    for feature in sorted(features):
        uris = features[feature] or {}
        lines = []
        merged = {}
        for uri, methods in uris.items():
            merged.setdefault(uri.rstrip('/') or '/', set()).update(methods or [])
        for uri in sorted(merged):
            methods = merged[uri]
            if needle and needle not in feature.lower() and needle not in uri.lower():
                continue
            lines.append('    %-7s %s' % (','.join(sorted(methods)), uri))
        if lines:
            allowed = mine.get('superAdmin') or feature in my_features
            print('%s%s' % (feature, '' if allowed else '   [NOT ALLOWED for you]'))
            print('\n'.join(lines))


def http_get_json(url, token=None):
    request = urllib.request.Request(url, headers={'User-Agent': USER_AGENT})
    if token:
        request.add_header('Authorization', 'Bearer ' + token)
    try:
        with urllib.request.urlopen(request, timeout=120) as response:
            return response.status, json.loads(response.read().decode(errors='replace'))
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode(errors='replace')[:300]


def items_of(data):
    if isinstance(data, dict):
        for key in ('items', 'data', 'content'):
            if isinstance(data.get(key), list):
                return data[key]
    return data if isinstance(data, list) else []


def version_name(value):
    return (value.get('name') or '') if isinstance(value, dict) else (value or '')


def cmd_market_search(a):
    query = {'keyword': a.keyword, 'limit': a.limit}
    if a.module_type:
        query['moduleType'] = a.module_type
    status, data = http_get_json(MARKET_URL + '/api/v1/released-projects?' + urllib.parse.urlencode(query))
    if status >= 400:
        die('HTTP %s %s' % (status, data))
    for p in items_of(data):
        print('%-32s %-12s %s' % (
            p.get('name') or p.get('projectName'),
            version_name(p.get('latestVersion') or p.get('version')),
            (p.get('displayName') or p.get('title') or '') + (
                '  ' + p['formattedPrice'] if p.get('formattedPrice') else '')))


def cmd_skill_search(a):
    query = {'keyword': a.keyword, 'limit': a.limit}
    status, data = http_get_json(MARKET_URL + '/api/v1/skill-library/skills?' + urllib.parse.urlencode(query))
    if status >= 400:
        die('HTTP %s %s' % (status, data))
    for s in items_of(data):
        print('#%-6s %-40s %-24s %-10s %s/skill-library/%s' % (
            s.get('id'), s.get('title'), s.get('categoryName') or '',
            s.get('formattedPrice') or ('free' if not s.get('forSale') else ''),
            MARKET_URL, s.get('slug')))


def download(url, folder, token=None, headers=None, default_name='download.zip'):
    os.makedirs(folder, exist_ok=True)
    request = urllib.request.Request(url, headers={'User-Agent': USER_AGENT})
    for key, value in (headers or {}).items():
        request.add_header(key, value)
    if token:
        request.add_header('Authorization', 'Bearer ' + token)
    try:
        with urllib.request.urlopen(request, timeout=1800) as response:
            disposition = response.headers.get('Content-Disposition') or ''
            match = re.search(r'filename="?([^";]+)"?', disposition)
            name = os.path.basename(match.group(1)) if match else default_name
            path = os.path.join(folder, name)
            with open(path, 'wb') as f:
                shutil.copyfileobj(response, f)
            return 200, path
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode(errors='replace')[:300]


def safe_extract(zip_path, dest):
    root = os.path.realpath(dest)
    with zipfile.ZipFile(zip_path) as z:
        for info in z.infolist():
            target = os.path.realpath(os.path.join(root, info.filename))
            if not target.startswith(root + os.sep) and target != root:
                die('unsafe path in %s: %s' % (zip_path, info.filename))
        z.extractall(root)


def market_token(ez):
    return ez.load_token(MARKET_URL) if ez else None


def cmd_local_setup(a):
    ez = load_ezylogin()
    site = load_site(a.base_url) if a.base_url else None
    platform = (site or {}).get('platform', {}).get('data') or {}
    platform_version = a.platform_version or (platform.get('currentVersion') if isinstance(platform, dict) else None) or 'latest'
    java_version = a.java_version or (platform.get('javaVersion') if isinstance(platform, dict) else None) or '17'
    root = os.path.abspath(a.dir or os.path.join(site_dir(a.base_url or MARKET_URL), 'local'))
    downloads = os.path.join(root, 'downloads')
    token = market_token(ez)
    if not token:
        print('note: no %s token, paid projects and source code need `ezylogin.py login --base-url %s`' % (MARKET_URL, MARKET_URL))
    if not a.skip_platform:
        status, result = download(
            '%s/api/v1/platforms/%s/download' % (MARKET_URL, platform_version), downloads,
            default_name='ezyplatform-%s.zip' % platform_version)
        if status != 200:
            die('platform %s: HTTP %s %s' % (platform_version, status, result))
        safe_extract(result, os.path.join(root, 'platform'))
        print('platform %s -> %s' % (platform_version, os.path.join(root, 'platform')))
    projects = {}
    if a.projects:
        for item in a.projects.split(','):
            name, _, version = item.strip().partition('@')
            projects[name] = version or None
    elif site:
        installed = (site.get('projectVersionStatus') or {}).get('data')
        for p in installed if isinstance(installed, list) else []:
            if p.get('projectName') and p.get('status', 'INSTALLED') == 'INSTALLED':
                projects.setdefault(p['projectName'], p.get('version'))
        if not projects:
            for items in site.get('modules', {}).values():
                for m in items:
                    projects.setdefault(m['name'], m.get('version'))
    for name, version in sorted(projects.items()):
        if not version:
            status, data = http_get_json('%s/api/v1/released-projects/%s/latest-version' % (MARKET_URL, name))
            version = version_name(data.get('version') or data.get('name') or data) if isinstance(data, dict) else None
            if not version:
                print('%-30s SKIP: no version (HTTP %s)' % (name, status))
                continue
        source_status = None
        if token and not a.no_sources:
            source_status, result = download(
                '%s/api/v1/projects/%s/versions/%s/source-code' % (MARKET_URL, name, version),
                downloads, token=token, default_name='%s-%s-sources.zip' % (name, version))
            if source_status == 200:
                safe_extract(result, os.path.join(root, 'sources', name))
                print('%-30s v%-10s source code -> sources/%s' % (name, version, name))
                continue
        status, result = download(
            '%s/api/v1/released-projects/%s/%s/download?%s' % (
                MARKET_URL, name, version,
                urllib.parse.urlencode({'platformVersion': platform_version, 'javaVersion': java_version})),
            downloads, token=token, headers={'platformKey': ''},
            default_name='%s-%s.zip' % (name, version))
        if status != 200:
            print('%-30s v%-10s FAILED: HTTP %s %s (paid/not purchased or unlisted: ask the site owner for the bundle)' % (
                name, version, status, result))
            continue
        safe_extract(result, os.path.join(root, 'bundles', name))
        print('%-30s v%-10s bundle -> bundles/%s%s' % (
            name, version, name, '' if source_status in (None, 200) else (
                ' (no source code uploaded for this version)' if source_status == 404
                else ' (no source code: HTTP %s)' % source_status)))
    print('Local copy: %s (not started; decompile with `ezyops.py decompile %s`)' % (root, root))


def ensure_cfr():
    path = os.path.join(TOOLS_HOME, 'cfr-%s.jar' % CFR_VERSION)
    if not os.path.isfile(path):
        status, result = download(CFR_URL.format(CFR_VERSION), TOOLS_HOME, default_name='cfr-%s.jar' % CFR_VERSION)
        if status != 200:
            die('cannot download CFR: HTTP %s' % status)
    return path


def own_jars(root, include):
    pattern = re.compile(include) if include else None
    for folder, _, files in os.walk(root):
        if '/decompiled' in folder or '/sources/' in folder + '/':
            continue
        normalized = folder.replace(os.sep, '/') + '/'
        module = MODULE_PATH.search(normalized)
        bundle = BUNDLE_PATH.search(normalized)
        for name in files:
            if not name.endswith('.jar') or name.endswith('-sources.jar'):
                continue
            mine = name.startswith('ezyplatform-')
            if module:
                mine = mine or name.startswith(module.group(3))
            if bundle:
                mine = mine or name.startswith(bundle.group(1))
            if pattern:
                mine = mine or bool(pattern.search(name))
            if mine:
                if module:
                    rel = os.path.join(module.group(1), module.group(2), module.group(3))
                elif bundle:
                    rel = os.path.join('bundles', bundle.group(1))
                else:
                    rel = 'platform'
                yield os.path.join(folder, name), rel


def cmd_decompile(a):
    if not shutil.which('java'):
        die('java is not installed (needed for CFR)')
    root = os.path.abspath(a.dir)
    out_root = os.path.join(root, 'decompiled')
    cfr = None
    count = 0
    seen = set()
    for jar, rel in own_jars(root, a.include):
        if os.path.basename(jar) in seen:
            continue
        seen.add(os.path.basename(jar))
        out = os.path.join(out_root, rel, os.path.basename(jar)[:-4])
        if os.path.isdir(out) and not a.force:
            continue
        sources = jar[:-4] + '-sources.jar'
        if os.path.isfile(sources):
            safe_extract(sources, out)
        else:
            cfr = cfr or ensure_cfr()
            subprocess.run(['java', '-jar', cfr, jar, '--outputdir', out, '--silent', 'true'],
                           check=False, stdout=subprocess.DEVNULL)
        count += 1
        print('%s -> %s' % (os.path.relpath(jar, root), os.path.relpath(out, root)))
    print('decompiled %d jar(s) into %s' % (count, out_root))


def guess_module(path):
    p = path.replace(os.sep, '/')
    match = MODULE_PATH.search(p)
    if match:
        return match.group(1), match.group(3)
    match = PROJECT_MODULE_DIR.search(p)
    if match:
        return match.group(2), match.group(1)
    return None, None


def method_after(text, start):
    match = re.compile(r'public\s+[\w<>\[\], ?.]+\s+(\w+)\s*\(([^)]*(?:\([^)]*\)[^)]*)*)\)', re.S).search(text, start)
    if not match:
        return None, None
    body = re.search(r'@RequestBody\s+(?:final\s+)?(\w+)', match.group(2))
    return match.group(1), body.group(1) if body else None


def feature_before(text, start):
    block_start = max(text.rfind(';', 0, start), text.rfind('}', 0, start))
    match = re.findall(r'@EzyFeature\(\s*(?:value\s*=\s*)?"([^"]*)"', text[block_start:start])
    return match[-1] if match else ''


def cmd_index(a):
    root = os.path.abspath(a.dir)
    apis, views, tables, constants = [], [], [], {}
    for folder, _, files in os.walk(root):
        for name in files:
            if not name.endswith('.java'):
                continue
            path = os.path.join(folder, name)
            with open(path, errors='replace') as f:
                text = f.read()
            for constant in re.finditer(r'\b([A-Z0-9_]*TABLE[A-Z0-9_]*)\s*=\s*"([^"]+)"', text):
                constants[constant.group(1)] = constant.group(2)
            for table in re.finditer(r'@Table\(\s*name\s*=\s*(?:"([^"]+)"|([\w.]+))', text):
                tables.append((table.group(1) or table.group(2), name[:-5], os.path.relpath(path, root)))
            controller = CONTROLLER_ANNOTATION.search(text)
            if not HTTP_ANNOTATION.search(text):
                continue
            prefix = controller.group(1) if controller else ''
            target, module = guess_module(path)
            module_prefix = '/' + module if target == 'admin' and module else ''
            is_api = '@Api' in text or '/api/' in prefix
            class_pos = re.search(r'\bclass\s+\w+', text)
            class_feature = feature_before(text, class_pos.start()) if class_pos else ''
            for match in HTTP_ANNOTATION.finditer(text):
                method_name, body = method_after(text, match.end())
                line = text.count('\n', 0, match.start()) + 1
                tail = text[match.end():text.find(')', match.end()) + 1]
                others = re.search(r'otherUris\s*=\s*\{([^}]*)\}', tail)
                for raw_uri in [match.group(2)] + (re.findall(r'"([^"]*)"', others.group(1)) if others else []):
                    uri = (module_prefix + '/' + prefix.strip('/') + '/' + raw_uri.strip('/')).replace('//', '/')
                    uri = uri.rstrip('/') or '/'
                    row = (match.group(1).upper(), uri, feature_before(text, match.start()) or class_feature,
                           '%s#%s' % (name[:-5], method_name), body or '',
                           '%s:%d' % (os.path.relpath(path, root), line), target or '?', module or 'platform')
                    (apis if is_api else views).append(row)
    out = os.path.abspath(a.out or os.path.join(root, 'api-index.md'))
    with open(out, 'w') as f:
        f.write('# API index of %s\n\nAdmin plugin URIs get the `/<module>` prefix; confirm real URIs with `ezyops.py features`.\n\n' % root)
        for title, rows in (('APIs', apis), ('Pages (view controllers)', views)):
            f.write('## %s\n\n| target | module | method | uri | feature | handler | request body | source |\n|---|---|---|---|---|---|---|---|\n' % title)
            for r in sorted(rows, key=lambda x: (x[6], x[7], x[1], x[0])):
                f.write('| %s | %s | %s | `%s` | %s | %s | %s | %s |\n' % (r[6], r[7], r[0], r[1], r[2], r[3], r[4], r[5]))
            f.write('\n')
        f.write('## Tables\n\n| table | entity | source |\n|---|---|---|\n')
        tables = sorted(set((constants.get(t.split('.')[-1], t), e, src) for t, e, src in tables))
        for t in tables:
            f.write('| %s | %s | %s |\n' % t)
    print('%d APIs, %d pages, %d tables -> %s' % (len(apis), len(views), len(set(tables)), out))


def main():
    parser = argparse.ArgumentParser(prog='ezyops.py', description='Discover and understand an EzyPlatform site for operating it')
    sub = parser.add_subparsers(dest='cmd', required=True)

    p = sub.add_parser('discover', help='read the admin site: me, roles, permissions, platform, modules, features')
    p.add_argument('--base-url', required=True)
    p.add_argument('--admin', action='store_true', help='the host has no admin. prefix but is an admin site')
    p.set_defaults(fn=cmd_discover)

    p = sub.add_parser('features', help='list features -> URIs -> methods from the saved discovery')
    p.add_argument('--base-url', required=True)
    p.add_argument('--grep')
    p.add_argument('--mine', action='store_true', help='only the features your roles allow')
    p.set_defaults(fn=cmd_features)

    p = sub.add_parser('market-search', help='search released plugins/themes on the market')
    p.add_argument('keyword')
    p.add_argument('--module-type', help='admin-plugin, web-plugin, theme, socket-plugin, socket-app')
    p.add_argument('--limit', type=int, default=20)
    p.set_defaults(fn=cmd_market_search)

    p = sub.add_parser('skill-search', help='search AI skills in the market skill library')
    p.add_argument('keyword')
    p.add_argument('--limit', type=int, default=20)
    p.set_defaults(fn=cmd_skill_search)

    p = sub.add_parser('local-setup', help='download (not start) the platform + projects of a site for code reading')
    p.add_argument('--base-url', help='admin site already discovered: use its platform version and projects')
    p.add_argument('--projects', help='name[@version],... instead of the site projects')
    p.add_argument('--platform-version')
    p.add_argument('--java-version')
    p.add_argument('--dir')
    p.add_argument('--skip-platform', action='store_true')
    p.add_argument('--no-sources', action='store_true', help='do not try the source code download first')
    p.set_defaults(fn=cmd_local_setup)

    p = sub.add_parser('decompile', help='decompile platform/plugin jars of a local copy with CFR (sources jars are unzipped)')
    p.add_argument('dir')
    p.add_argument('--include', help='extra regex of jar names to decompile')
    p.add_argument('--force', action='store_true')
    p.set_defaults(fn=cmd_decompile)

    p = sub.add_parser('index', help='index controllers (method, uri, feature, handler, body) and tables of java sources')
    p.add_argument('dir')
    p.add_argument('--out')
    p.set_defaults(fn=cmd_index)

    args = parser.parse_args()
    args.fn(args)


if __name__ == '__main__':
    main()
