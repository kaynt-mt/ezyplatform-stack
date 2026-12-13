#!/usr/bin/env node
'use strict';

const fs = require('fs');
const os = require('os');
const path = require('path');
const http = require('http');
const crypto = require('crypto');
const { spawn } = require('child_process');

const HOME_DIR = path.join(os.homedir(), '.ezyplatform');
const CREDENTIALS_FILE = path.join(HOME_DIR, 'credentials.json');
const CLI_CLIENT_NAME = 'ezydocs';
const DEFAULT_BASE_URL = 'https://ezyplatform.com';
const MARKETPLACE_DIR = path.resolve(process.env.EZYDOCS_MARKETPLACE_DIR || 'marketplace');
const PROJECT_FILE = path.join(MARKETPLACE_DIR, 'project.json');
const DOC_TYPES = ['PROJECT_DOCUMENT', 'PROJECT_TECHNICAL_DOCUMENT'];
const DEFAULT_LANG = 'default';
const MEDIA_PREFIX = '/api/v1/media/';
const LOGIN_TIMEOUT_MS = 10 * 60 * 1000;
const PROJECT_INFO_DIR = path.join(MARKETPLACE_DIR, '_project');
const PROJECT_DESCRIPTION_FILE = 'description.md';
const PROJECT_INFO_FILE = 'project-info.json';

const die = (message, code = 1) => {
  console.error(`ERROR: ${message}`);
  process.exit(code);
};

const readJson = (file, fallback) => {
  if (!fs.existsSync(file)) return fallback;
  return JSON.parse(fs.readFileSync(file, 'utf8'));
};

const writeJson = (file, value, mode) => {
  fs.mkdirSync(path.dirname(file), { recursive: true });
  fs.writeFileSync(file, JSON.stringify(value, null, 2) + '\n', mode ? { mode } : undefined);
};

const sha1 = (text) => crypto.createHash('sha1').update(text).digest('hex');

const parseArgs = (argv) => {
  const args = { _: [] };
  for (let i = 0; i < argv.length; ++i) {
    const a = argv[i];
    if (a.startsWith('--')) {
      const key = a.slice(2);
      const next = argv[i + 1];
      if (next !== undefined && !next.startsWith('--')) {
        args[key] = next;
        ++i;
      } else {
        args[key] = true;
      }
    } else {
      args._.push(a);
    }
  }
  return args;
};

const loadProject = () => {
  const project = readJson(PROJECT_FILE);
  if (!project || !project.projectId) {
    die(`missing ${PROJECT_FILE}, run: init <projectName>`);
  }
  return project;
};

const baseUrlOf = (args) => {
  if (args['base-url']) return String(args['base-url']).replace(/\/+$/, '');
  const project = readJson(PROJECT_FILE);
  return (project && project.baseUrl) || DEFAULT_BASE_URL;
};

const loadToken = (baseUrl) => {
  const credentials = readJson(CREDENTIALS_FILE, {});
  return credentials[baseUrl] && credentials[baseUrl].accessToken;
};

const saveToken = (baseUrl, accessToken) => {
  const credentials = readJson(CREDENTIALS_FILE, {});
  credentials[baseUrl] = { accessToken, savedAt: new Date().toISOString() };
  writeJson(CREDENTIALS_FILE, credentials, 0o600);
  fs.chmodSync(CREDENTIALS_FILE, 0o600);
};

const base64Url = (buffer) => buffer.toString('base64').replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');

const openBrowser = (url) => {
  const command = process.platform === 'darwin' ? 'open' : process.platform === 'win32' ? 'cmd' : 'xdg-open';
  const args = process.platform === 'win32' ? ['/c', 'start', '', url] : [url];
  try {
    spawn(command, args, { stdio: 'ignore', detached: true }).unref();
  } catch (e) {
    console.log(`Cannot open the browser automatically: ${e.message}`);
  }
};

const CALLBACK_HTML = (title, message) => `<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>${title}</title></head><body style="margin:0;min-height:100vh;display:flex;flex-direction:column;align-items:center;justify-content:center;box-sizing:border-box;padding:24px;font-family:sans-serif;text-align:center"><h2 style="margin:0 0 12px">${title}</h2><p style="margin:0">${message}</p></body></html>`;

const startCallbackServer = (state) => new Promise((resolveServer, rejectServer) => {
  let resolveCode;
  let rejectCode;
  const codePromise = new Promise((resolve, reject) => {
    resolveCode = resolve;
    rejectCode = reject;
  });
  const server = http.createServer((req, res) => {
    const url = new URL(req.url, 'http://127.0.0.1');
    if (url.pathname !== '/callback') {
      res.writeHead(404);
      res.end();
      return;
    }
    const code = url.searchParams.get('code');
    if (url.searchParams.get('state') !== state || !code) {
      res.writeHead(400, { 'Content-Type': 'text/html; charset=utf-8' });
      res.end(CALLBACK_HTML('Login failed', 'Invalid state or missing code. Please run the login command again.'));
      return;
    }
    res.writeHead(200, { 'Content-Type': 'text/html; charset=utf-8' });
    res.end(CALLBACK_HTML('Logged in', 'You can close this tab and return to the terminal.'));
    clearTimeout(timer);
    server.close();
    resolveCode(code);
  });
  const timer = setTimeout(() => {
    server.close();
    rejectCode(new Error('login timeout'));
  }, LOGIN_TIMEOUT_MS);
  server.on('error', rejectServer);
  server.listen(0, '127.0.0.1', () => {
    resolveServer({
      redirectUri: `http://127.0.0.1:${server.address().port}/callback`,
      codePromise
    });
  });
});

const isTokenValid = async (baseUrl, token) => {
  if (!token) return false;
  const res = await fetch(`${baseUrl}/api/v1/account/projects?limit=1`, {
    headers: { Authorization: `Bearer ${token}` }
  });
  return res.status !== 401 && res.status !== 403;
};

const login = async (baseUrl, force) => {
  const oldToken = loadToken(baseUrl);
  if (!force && await isTokenValid(baseUrl, oldToken)) {
    console.log('Token is still valid.');
    return oldToken;
  }
  const codeVerifier = base64Url(crypto.randomBytes(32));
  const codeChallenge = base64Url(crypto.createHash('sha256').update(codeVerifier).digest());
  const state = base64Url(crypto.randomBytes(16));
  const { redirectUri, codePromise } = await startCallbackServer(state);
  const query = new URLSearchParams({
    client_name: CLI_CLIENT_NAME,
    redirect_uri: redirectUri,
    state,
    code_challenge: codeChallenge,
    code_challenge_method: 'S256'
  });
  const authorizeUrl = `${baseUrl}/ezylogin/cli/authorize?${query}`;
  console.log(`Opening the browser to log in. If it does not open, visit:\n${authorizeUrl}`);
  openBrowser(authorizeUrl);
  let code;
  try {
    code = await codePromise;
  } catch (e) {
    die(e.message, 3);
  }
  const res = await fetch(`${baseUrl}/ezylogin/api/v1/cli/token`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ code, codeVerifier, redirectUri })
  });
  if (!res.ok) {
    die(`token exchange failed: ${res.status} ${await res.text()}`, 3);
  }
  const { accessToken } = await res.json();
  saveToken(baseUrl, accessToken);
  console.log('Logged in.');
  return accessToken;
};

const createApi = (baseUrl) => {
  let token = loadToken(baseUrl);
  const call = async (method, uri, { json, form, raw, html } = {}, retried = false) => {
    if (!token) token = await login(baseUrl, false);
    const headers = { Authorization: `Bearer ${token}` };
    let body;
    if (json !== undefined) {
      headers['Content-Type'] = 'application/json';
      body = JSON.stringify(json);
    } else if (form) {
      body = form;
    }
    const res = await fetch(`${baseUrl}${uri}`, { method, headers, body });
    if ((res.status === 401 || res.status === 403) && !retried) {
      token = await login(baseUrl, true);
      return call(method, uri, { json, form, raw, html }, true);
    }
    if (!res.ok) {
      const text = await res.text();
      throw new Error(`${method} ${uri} -> ${res.status} ${text}`);
    }
    if (raw) return Buffer.from(await res.arrayBuffer());
    const text = await res.text();
    if (html) return text;
    const contentType = res.headers.get('content-type') || '';
    if (text && (contentType.includes('html') || (!contentType.includes('json') && /^\s*</.test(text)))) {
      const title = (/<title>([\s\S]*?)<\/title>/i.exec(text) || [])[1];
      throw new Error(`${method} ${uri} -> ${res.status} non-JSON response${title ? ` (page "${title.trim()}")` : ''}: the API is probably not deployed on ${baseUrl}`);
    }
    return text ? JSON.parse(text) : null;
  };
  return call;
};

const docsUri = (project, suffix = '') => `/api/v1/account/projects/${project.projectId}/docs${suffix}`;

const fetchAllDocs = async (api, project) => {
  const docs = [];
  let nextPageToken;
  for (;;) {
    const query = new URLSearchParams({ limit: '30' });
    if (nextPageToken) query.set('nextPageToken', nextPageToken);
    const page = await api('GET', `${docsUri(project)}?${query}`);
    docs.push(...(page.items || []));
    if (!page.continuation || !page.continuation.hasNext) break;
    nextPageToken = page.pageToken && page.pageToken.next;
    if (!nextPageToken) break;
  }
  return docs;
};

const fetchDocContent = (api, project, docId, lang) => {
  const query = lang && lang !== DEFAULT_LANG ? `?docLang=${encodeURIComponent(lang)}` : '';
  return api('GET', `${docsUri(project, `/${docId}/simple`)}${query}`);
};

const contentFileOf = (lang) => lang === DEFAULT_LANG ? 'content.md' : `content.${lang}.md`;

const langOfContentFile = (file) => {
  if (file === 'content.md') return DEFAULT_LANG;
  const m = /^content\.([A-Za-z_-]+)\.md$/.exec(file);
  return m ? m[1] : null;
};

const listDocDirs = () => {
  if (!fs.existsSync(MARKETPLACE_DIR)) return [];
  return fs.readdirSync(MARKETPLACE_DIR, { withFileTypes: true })
    .filter(it => it.isDirectory() && fs.existsSync(path.join(MARKETPLACE_DIR, it.name, 'meta.json')))
    .map(it => path.join(MARKETPLACE_DIR, it.name));
};

const resolveDocDir = (nameOrPath) => {
  const candidates = [path.resolve(nameOrPath), path.join(MARKETPLACE_DIR, nameOrPath)];
  const dir = candidates.find(it => fs.existsSync(path.join(it, 'meta.json')));
  if (!dir) die(`doc folder not found (needs meta.json): ${nameOrPath}`);
  return dir;
};

const metaFileOf = (dir) => path.join(dir, 'meta.json');

const loadMeta = (dir) => {
  const meta = readJson(metaFileOf(dir), {});
  meta.titles = meta.titles || {};
  meta.media = meta.media || [];
  meta.sync = meta.sync || {};
  meta.sync.hashes = meta.sync.hashes || {};
  return meta;
};

const saveMeta = (dir, meta) => writeJson(metaFileOf(dir), meta);

const localLangs = (dir) => fs.readdirSync(dir)
  .map(langOfContentFile)
  .filter(Boolean)
  .sort((a, b) => (a === DEFAULT_LANG ? -1 : b === DEFAULT_LANG ? 1 : a.localeCompare(b)));

const readContent = (dir, lang) => {
  const file = path.join(dir, contentFileOf(lang));
  return fs.existsSync(file) ? fs.readFileSync(file, 'utf8') : null;
};

const hashOf = (title, content) => sha1(`${title || ''}\n\u0000\n${content || ''}`);

const localStateOf = (dir, meta, lang) => {
  const content = readContent(dir, lang);
  if (content === null) return 'missing';
  if (!meta.id || !meta.sync.hashes[lang]) return 'new';
  return hashOf(meta.titles[lang], content) === meta.sync.hashes[lang] ? 'clean' : 'modified';
};

const mediaNamesInContent = (content) => {
  const names = new Set();
  const regex = /\/api\/v1\/media\/([A-Za-z0-9._~%-]+)/g;
  let m;
  while ((m = regex.exec(content)) !== null) names.add(decodeURIComponent(m[1]));
  return [...names];
};

const escapeRegex = (text) => text.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');

const replaceMediaLinks = (content, originalName, serverName) => {
  const original = escapeRegex(originalName);
  return content.replace(
    new RegExp(`(\\]\\(|src=["']|href=["'])(?:\\./)?(?:media/|${escapeRegex(MEDIA_PREFIX)})${original}(?=[)"'\\s?#])`, 'g'),
    `$1${MEDIA_PREFIX}${serverName}`
  );
};

const uploadMedia = async (api, dir, meta, dryRun, contentFiles = localLangs(dir).map(contentFileOf)) => {
  const mediaDir = path.join(dir, 'media');
  if (!fs.existsSync(mediaDir)) return [];
  const known = new Set(meta.media.map(it => it.name));
  const uploaded = [];
  for (const file of fs.readdirSync(mediaDir)) {
    if (file.startsWith('.') || known.has(file)) continue;
    const filePath = path.join(mediaDir, file);
    if (!fs.statSync(filePath).isFile()) continue;
    if (dryRun) {
      uploaded.push({ original: file, name: '(pending)' });
      continue;
    }
    const form = new FormData();
    form.append('file', new Blob([fs.readFileSync(filePath)]), file);
    const media = await api('POST', '/api/v1/media/add', { form });
    fs.renameSync(filePath, path.join(mediaDir, media.name));
    const entry = { original: file, name: media.name, id: media.id };
    meta.media.push(entry);
    for (const fileName of contentFiles) {
      const contentFile = path.join(dir, fileName);
      const content = fs.readFileSync(contentFile, 'utf8');
      const replaced = replaceMediaLinks(content, file, media.name);
      if (replaced !== content) fs.writeFileSync(contentFile, replaced);
    }
    uploaded.push(entry);
    saveMeta(dir, meta);
  }
  return uploaded;
};

const downloadMedia = async (api, dir, meta, content) => {
  const mediaDir = path.join(dir, 'media');
  for (const name of mediaNamesInContent(content)) {
    const file = path.join(mediaDir, name);
    if (!fs.existsSync(file)) {
      try {
        const bytes = await api('GET', `${MEDIA_PREFIX}${encodeURIComponent(name)}`, { raw: true });
        fs.mkdirSync(mediaDir, { recursive: true });
        fs.writeFileSync(file, bytes);
      } catch (e) {
        console.warn(`  WARN cannot download media ${name}: ${e.message}`);
        continue;
      }
    }
    if (!meta.media.some(it => it.name === name)) {
      meta.media.push({ original: name, name, id: 0 });
    }
  }
};

const validateDoc = (dir, meta, pendingMedia = []) => {
  const errors = [];
  if (!DOC_TYPES.includes(meta.type)) errors.push(`type must be one of ${DOC_TYPES.join(', ')}`);
  const langs = localLangs(dir);
  if (!langs.includes(DEFAULT_LANG)) errors.push('content.md (default language) is required');
  for (const lang of langs) {
    const title = meta.titles[lang] || '';
    const content = readContent(dir, lang) || '';
    if (title.trim().length < 3 || title.length > 150) errors.push(`titles.${lang} length must be 3..150`);
    if (/<script/i.test(title)) errors.push(`titles.${lang} must not contain script`);
    if (content.trim().length < 3 || content.length > 50000) errors.push(`${contentFileOf(lang)} length must be 3..50000`);
    const missingMedia = (content.match(/\]\((?:\.\/)?media\/[^)]+\)/g) || [])
      .filter(link => !pendingMedia.includes(link.replace(/^\]\((?:\.\/)?media\//, '').replace(/[)\s].*$/, '')));
    if (missingMedia.length) errors.push(`${contentFileOf(lang)} still has local media links: ${missingMedia.join(', ')}`);
  }
  return errors;
};

const cmdLogin = async (args) => {
  await login(baseUrlOf(args), !!args.force);
};

const cmdInit = async (args) => {
  const projectName = args._[1];
  if (!projectName) die('usage: init <projectName> [--base-url URL]');
  const baseUrl = baseUrlOf(args);
  const api = createApi(baseUrl);
  const project = await api('GET', `/api/v1/account/projects/${encodeURIComponent(projectName)}/simple`);
  const data = {
    baseUrl,
    projectId: project.id,
    projectName: project.name,
    displayName: project.displayName
  };
  writeJson(PROJECT_FILE, data);
  console.log(`Saved ${PROJECT_FILE}`);
  console.log(JSON.stringify(data, null, 2));
};

const cmdList = async (args) => {
  const project = loadProject();
  const api = createApi(project.baseUrl);
  const docs = await fetchAllDocs(api, project);
  const localById = new Map(listDocDirs().map(dir => [loadMeta(dir).id, path.basename(dir)]));
  for (const doc of docs) {
    console.log([
      doc.id,
      doc.type,
      doc.status,
      `priority=${doc.priority}`,
      `slug=${doc.slug}`,
      `local=${localById.get(doc.id) || '-'}`,
      doc.title
    ].join('\t'));
  }
  console.log(`Total: ${docs.length}`);
};

const cmdPull = async (args) => {
  const project = loadProject();
  const api = createApi(project.baseUrl);
  const docs = await fetchAllDocs(api, project);
  const selectors = args._.slice(1);
  const extraLangs = args.langs ? String(args.langs).split(',').map(it => it.trim()).filter(Boolean) : [];
  const dirById = new Map(listDocDirs().map(dir => [loadMeta(dir).id, dir]));
  const selected = selectors.length
    ? docs.filter(doc => selectors.some(s => String(doc.id) === s || doc.slug === s || (dirById.get(doc.id) && path.basename(dirById.get(doc.id)) === s)))
    : docs;
  if (selectors.length && !selected.length) die(`no server doc matches: ${selectors.join(', ')}`);
  for (const doc of selected) {
    const dir = dirById.get(doc.id) || path.join(MARKETPLACE_DIR, doc.slug || String(doc.id));
    fs.mkdirSync(dir, { recursive: true });
    const meta = loadMeta(dir);
    const langs = [DEFAULT_LANG, ...new Set([
      ...localLangs(dir).filter(it => it !== DEFAULT_LANG),
      ...Object.keys(meta.titles).filter(it => it !== DEFAULT_LANG),
      ...extraLangs
    ])];
    const dirty = langs.filter(lang => localStateOf(dir, meta, lang) === 'modified');
    if (dirty.length && !args.force) {
      console.log(`SKIP ${path.basename(dir)}: local changes in ${dirty.map(contentFileOf).join(', ')} (use --force to overwrite)`);
      continue;
    }
    const defaultDoc = await fetchDocContent(api, project, doc.id, DEFAULT_LANG);
    const pulled = { [DEFAULT_LANG]: defaultDoc };
    for (const lang of langs.slice(1)) {
      const translated = await fetchDocContent(api, project, doc.id, lang);
      if (translated.title === defaultDoc.title && translated.content === defaultDoc.content) {
        console.log(`  ${path.basename(dir)}: no "${lang}" translation on server`);
        continue;
      }
      pulled[lang] = translated;
    }
    for (const [lang, it] of Object.entries(pulled)) {
      const content = it.content || '';
      fs.writeFileSync(path.join(dir, contentFileOf(lang)), content);
      meta.titles[lang] = it.title;
      meta.sync.hashes[lang] = hashOf(it.title, content);
      await downloadMedia(api, dir, meta, content);
    }
    Object.assign(meta, {
      id: doc.id,
      type: doc.type,
      status: doc.status,
      priority: doc.priority,
      slug: doc.slug
    });
    meta.sync.updatedAt = doc.updatedAt;
    saveMeta(dir, orderMeta(meta));
    console.log(`PULLED ${path.basename(dir)} (id=${doc.id}, langs=${Object.keys(pulled).join(',')})`);
  }
};

const orderMeta = (meta) => ({
  id: meta.id || 0,
  type: meta.type,
  status: meta.status || 'DRAFT',
  priority: meta.priority || 0,
  slug: meta.slug || '',
  titles: meta.titles,
  media: meta.media,
  sync: meta.sync
});

const cmdStatus = async (args) => {
  const project = loadProject();
  const offline = !!args.offline;
  const docs = offline ? [] : await fetchAllDocs(createApi(project.baseUrl), project);
  const docById = new Map(docs.map(doc => [doc.id, doc]));
  const seen = new Set();
  for (const dir of listDocDirs()) {
    const meta = loadMeta(dir);
    const states = localLangs(dir).map(lang => `${contentFileOf(lang)}=${localStateOf(dir, meta, lang)}`);
    const pendingMedia = fs.existsSync(path.join(dir, 'media'))
      ? fs.readdirSync(path.join(dir, 'media')).filter(f => !f.startsWith('.') && !meta.media.some(it => it.name === f))
      : [];
    let server = offline ? 'offline' : 'not-on-server';
    const doc = meta.id && docById.get(meta.id);
    if (doc) {
      seen.add(doc.id);
      server = `${doc.status}${doc.updatedAt > (meta.sync.updatedAt || 0) ? ' server-changed' : ''}`;
    } else if (!meta.id) {
      server = 'new';
    }
    console.log([
      path.basename(dir),
      `id=${meta.id || '-'}`,
      `server=${server}`,
      ...states,
      pendingMedia.length ? `media-to-upload=${pendingMedia.join(',')}` : ''
    ].filter(Boolean).join('\t'));
  }
  for (const doc of docs) {
    if (!seen.has(doc.id)) console.log(`(server only)\tid=${doc.id}\t${doc.status}\tslug=${doc.slug}\t${doc.title}`);
  }
};

const cmdNew = async (args) => {
  const slug = args._[1];
  if (!slug || !/^[a-z0-9][a-z0-9-]*$/.test(slug)) die('usage: new <slug> [--type PROJECT_DOCUMENT|PROJECT_TECHNICAL_DOCUMENT] [--title "..."] [--priority N]');
  const dir = path.join(MARKETPLACE_DIR, slug);
  if (fs.existsSync(dir)) die(`${dir} already exists`);
  const type = args.type || 'PROJECT_DOCUMENT';
  if (!DOC_TYPES.includes(type)) die(`invalid type ${type}`);
  fs.mkdirSync(path.join(dir, 'media'), { recursive: true });
  fs.writeFileSync(path.join(dir, 'media', '.gitkeep'), '');
  fs.writeFileSync(path.join(dir, 'content.md'), '');
  saveMeta(dir, orderMeta({
    type,
    priority: Number(args.priority || 0),
    titles: { [DEFAULT_LANG]: args.title || '' },
    media: [],
    sync: { hashes: {} }
  }));
  console.log(`Created ${dir}`);
};

const cmdUploadMedia = async (args) => {
  const project = loadProject();
  const api = createApi(project.baseUrl);
  for (const dir of args._.slice(1).map(resolveDocDir)) {
    const meta = loadMeta(dir);
    const uploaded = await uploadMedia(api, dir, meta, !!args['dry-run']);
    saveMeta(dir, orderMeta(meta));
    for (const it of uploaded) console.log(`MEDIA ${path.basename(dir)}: ${it.original} -> ${MEDIA_PREFIX}${it.name}`);
    if (!uploaded.length) console.log(`MEDIA ${path.basename(dir)}: nothing to upload`);
  }
};

const cmdPush = async (args) => {
  const project = loadProject();
  const api = createApi(project.baseUrl);
  const dryRun = !!args['dry-run'];
  if (args.publish && args.draft) die('use either --publish or --draft');
  const dirs = args._.slice(1).map(resolveDocDir);
  if (!dirs.length) die('usage: push <slug|dir>... [--draft|--publish] [--dry-run] [--langs default,vi]');
  const onlyLangs = args.langs ? String(args.langs).split(',').map(it => it.trim()) : null;
  for (const dir of dirs) {
    const name = path.basename(dir);
    const meta = loadMeta(dir);
    const uploaded = await uploadMedia(api, dir, meta, dryRun);
    for (const it of uploaded) console.log(`  media ${it.original} -> ${MEDIA_PREFIX}${it.name}`);
    const errors = validateDoc(dir, meta, dryRun ? uploaded.map(it => it.original) : []);
    if (errors.length && !dryRun) {
      console.log(`FAIL ${name}:\n  - ${errors.join('\n  - ')}`);
      process.exitCode = 1;
      continue;
    }
    const isNew = !meta.id;
    const status = args.draft ? 'DRAFT' : (meta.status && !isNew ? meta.status : 'DRAFT');
    const langs = localLangs(dir).filter(lang => !onlyLangs || onlyLangs.includes(lang) || (isNew && lang === DEFAULT_LANG));
    const changedLangs = langs.filter(lang => isNew || args.all || localStateOf(dir, meta, lang) !== 'clean');
    const willPublish = !!args.publish && (isNew || meta.status !== 'PUBLISHED' || changedLangs.length > 0);
    const statusChanged = !isNew && args.draft && meta.status !== 'DRAFT';
    const plan = [
      isNew ? 'CREATE' : 'UPDATE',
      `langs=${changedLangs.join(',') || '-'}`,
      `status=${status}`,
      willPublish ? 'then PUBLISH' : ''
    ].filter(Boolean).join(' ');
    if (dryRun) {
      console.log(`DRY-RUN ${name}: ${plan}${errors.length ? `\n  validation errors:\n  - ${errors.join('\n  - ')}` : ''}`);
      continue;
    }
    if (!changedLangs.length && !willPublish && !statusChanged) {
      console.log(`UNCHANGED ${name}`);
      continue;
    }
    const bodyOf = (lang) => {
      const body = {
        title: meta.titles[lang],
        content: readContent(dir, lang),
        status,
        postType: meta.type,
        priority: meta.priority || 0
      };
      if (lang !== DEFAULT_LANG) body.language = lang;
      return body;
    };
    const ordered = changedLangs.includes(DEFAULT_LANG) || (statusChanged && !changedLangs.length)
      ? [DEFAULT_LANG, ...changedLangs.filter(it => it !== DEFAULT_LANG)]
      : changedLangs;
    for (const lang of ordered) {
      if (!meta.id) {
        const created = await api('POST', docsUri(project, '/create'), { json: bodyOf(lang) });
        meta.id = created.createdId;
      } else {
        await api('PUT', docsUri(project, `/${meta.id}`), { json: bodyOf(lang) });
      }
      meta.sync.hashes[lang] = hashOf(meta.titles[lang], readContent(dir, lang));
      meta.status = status;
      saveMeta(dir, orderMeta(meta));
    }
    if (willPublish) {
      await api('PUT', docsUri(project, `/${meta.id}/publish`));
    }
    const doc = (await fetchAllDocs(api, project)).find(it => it.id === meta.id);
    if (doc) {
      Object.assign(meta, { status: doc.status, priority: doc.priority, slug: doc.slug });
      meta.sync.updatedAt = doc.updatedAt;
    }
    saveMeta(dir, orderMeta(meta));
    console.log(`PUSHED ${name}: ${plan} -> id=${meta.id} status=${meta.status} slug=${meta.slug}`);
    console.log(`  edit: ${project.baseUrl}/account/projects/${project.projectName}/docs/${meta.id}/edit`);
  }
};

const cmdPriority = async (args) => {
  const project = loadProject();
  const api = createApi(project.baseUrl);
  const [, target, value] = args._;
  const priority = Number(value);
  if (!target || value === undefined || !Number.isInteger(priority)) die('usage: priority <folder> <N>');
  const dir = resolveDocDir(target);
  const meta = loadMeta(dir);
  if (!meta.id) die(`${path.basename(dir)} is not on server yet, push it first`);
  if (args['dry-run']) {
    console.log(`DRY-RUN ${path.basename(dir)}: priority ${meta.priority} -> ${priority}`);
    return;
  }
  await api('PUT', docsUri(project, `/${meta.id}/priority`), { json: { priority } });
  meta.priority = priority;
  saveMeta(dir, orderMeta(meta));
  console.log(`PRIORITY ${path.basename(dir)} (id=${meta.id}) = ${priority}`);
};

const cmdPublish = async (args) => {
  const project = loadProject();
  const api = createApi(project.baseUrl);
  for (const dir of args._.slice(1).map(resolveDocDir)) {
    const meta = loadMeta(dir);
    if (!meta.id) die(`${path.basename(dir)} is not on server yet, push it first`);
    await api('PUT', docsUri(project, `/${meta.id}/publish`));
    meta.status = 'PUBLISHED';
    saveMeta(dir, orderMeta(meta));
    console.log(`PUBLISHED ${path.basename(dir)} (id=${meta.id})`);
  }
};

const projectInfoUri = (project) => `/api/v1/account/projects/${encodeURIComponent(project.projectName)}`;

const editableProjectInfoOf = (server) => ({
  shortDescription: server.shortDescription || '',
  introYouTubeVideoId: server.introYouTubeVideoId || '',
  tags: server.tagNames || [],
  description: server.description || ''
});

const projectInfoHashOf = (info) => sha1(JSON.stringify([
  info.shortDescription,
  info.introYouTubeVideoId,
  [...info.tags].sort(),
  info.description
]));

const loadProjectInfo = () => {
  const info = readJson(path.join(PROJECT_INFO_DIR, PROJECT_INFO_FILE));
  if (!info) die(`missing ${path.join(PROJECT_INFO_DIR, PROJECT_INFO_FILE)}, run: project-pull`);
  info.media = info.media || [];
  info.sync = info.sync || {};
  return info;
};

const localEditableProjectInfo = (info) => {
  const file = path.join(PROJECT_INFO_DIR, PROJECT_DESCRIPTION_FILE);
  return {
    shortDescription: info.shortDescription || '',
    introYouTubeVideoId: info.introYouTubeVideoId || '',
    tags: info.tags || [],
    description: fs.existsSync(file) ? fs.readFileSync(file, 'utf8') : ''
  };
};

const saveProjectInfo = (server, editable, media) => {
  fs.mkdirSync(PROJECT_INFO_DIR, { recursive: true });
  fs.writeFileSync(path.join(PROJECT_INFO_DIR, PROJECT_DESCRIPTION_FILE), editable.description);
  writeJson(path.join(PROJECT_INFO_DIR, PROJECT_INFO_FILE), {
    shortDescription: editable.shortDescription,
    introYouTubeVideoId: editable.introYouTubeVideoId,
    tags: editable.tags,
    media,
    readonly: {
      id: server.id,
      name: server.name,
      displayName: server.displayName,
      packageName: server.packageName,
      category: server.category ? server.category.displayName || server.category.name || server.category.id : null,
      price: server.price,
      originalPrice: server.originalPrice,
      iconImage: server.iconImage ? server.iconImage.name : null,
      bannerImage: server.bannerImage ? server.bannerImage.name : null
    },
    sync: { hash: projectInfoHashOf(editableProjectInfoOf(server)) }
  });
};

const validateProjectInfo = (info, pendingMedia = []) => {
  const errors = [];
  const shortLength = info.shortDescription.trim().length;
  if (shortLength < 9 || shortLength > 40) errors.push('shortDescription length must be 9..40');
  const length = info.description.trim().length;
  if (length < 100 || info.description.length > 6000) errors.push(`${PROJECT_DESCRIPTION_FILE} length must be 100..6000 (now ${info.description.length})`);
  if (/<script/i.test(info.description)) errors.push(`${PROJECT_DESCRIPTION_FILE} must not contain script`);
  for (const tag of info.tags) {
    if (typeof tag !== 'string' || tag.length < 2 || tag.length > 32) errors.push(`tag "${tag}" length must be 2..32`);
    else if (!/^[a-z0-9\-\s]+$/.test(tag)) errors.push(`tag "${tag}" must match [a-z0-9-\\s]+ (lowercase ASCII, no accents)`);
  }
  const missingMedia = (info.description.match(/\]\((?:\.\/)?media\/[^)]+\)/g) || [])
    .filter(link => !pendingMedia.includes(link.replace(/^\]\((?:\.\/)?media\//, '').replace(/[)\s].*$/, '')));
  if (missingMedia.length) errors.push(`${PROJECT_DESCRIPTION_FILE} still has local media links: ${missingMedia.join(', ')}`);
  return errors;
};

const changedProjectFields = (from, to) => ['shortDescription', 'introYouTubeVideoId', 'tags', 'description']
  .filter(key => JSON.stringify(key === 'tags' ? [...from[key]].sort() : from[key])
    !== JSON.stringify(key === 'tags' ? [...to[key]].sort() : to[key]));

const cmdProjectPull = async (args) => {
  const project = loadProject();
  const api = createApi(project.baseUrl);
  const server = await api('GET', projectInfoUri(project));
  const existing = readJson(path.join(PROJECT_INFO_DIR, PROJECT_INFO_FILE));
  if (existing && !args.force) {
    const local = localEditableProjectInfo(existing);
    if (projectInfoHashOf(local) !== (existing.sync || {}).hash) {
      die(`${PROJECT_INFO_DIR} has local changes (${changedProjectFields(editableProjectInfoOf(server), local).join(', ') || 'unknown'}), use --force to overwrite`);
    }
  }
  const editable = editableProjectInfoOf(server);
  const media = (existing && existing.media) || [];
  const fakeMeta = { media };
  await downloadMedia(api, PROJECT_INFO_DIR, fakeMeta, editable.description);
  saveProjectInfo(server, editable, fakeMeta.media);
  console.log(`PULLED project ${server.name} (id=${server.id}) -> ${PROJECT_INFO_DIR}`);
};

const cmdProjectPush = async (args) => {
  const project = loadProject();
  const api = createApi(project.baseUrl);
  const dryRun = !!args['dry-run'];
  const info = loadProjectInfo();
  const server = await api('GET', projectInfoUri(project));
  const serverEditable = editableProjectInfoOf(server);
  if (projectInfoHashOf(serverEditable) !== info.sync.hash && !args.force) {
    die('project info changed on server since last pull, run project-pull (or use --force to overwrite)');
  }
  const meta = { media: info.media };
  const uploaded = await uploadMedia(api, PROJECT_INFO_DIR, meta, dryRun, [PROJECT_DESCRIPTION_FILE]);
  for (const it of uploaded) console.log(`  media ${it.original} -> ${MEDIA_PREFIX}${it.name}`);
  if (!dryRun && uploaded.length) {
    info.media = meta.media;
    writeJson(path.join(PROJECT_INFO_DIR, PROJECT_INFO_FILE), info);
  }
  const local = localEditableProjectInfo(info);
  const errors = validateProjectInfo(local, dryRun ? uploaded.map(it => it.original) : []);
  const changed = changedProjectFields(serverEditable, local);
  let bannerImageId = server.bannerImage ? server.bannerImage.id : 0;
  if (info.bannerFile) {
    const bannerPath = path.resolve(PROJECT_INFO_DIR, info.bannerFile);
    if (!fs.existsSync(bannerPath)) die(`banner file not found: ${bannerPath}`);
    changed.push('bannerImage');
    if (!dryRun) {
      const form = new FormData();
      form.append('file', new Blob([fs.readFileSync(bannerPath)]), path.basename(bannerPath));
      const media = await api('POST', '/api/v1/media/add', { form });
      console.log(`  banner ${path.basename(bannerPath)} -> ${MEDIA_PREFIX}${media.name}`);
      bannerImageId = media.id;
    }
  }
  const plan = changed.map(key => key === 'description'
    ? `description (${serverEditable.description.length} -> ${local.description.length} chars)`
    : key === 'bannerImage' ? `bannerImage: ${server.bannerImage ? server.bannerImage.name : null} -> ${info.bannerFile}`
    : `${key}: ${JSON.stringify(serverEditable[key])} -> ${JSON.stringify(local[key])}`);
  if (dryRun) {
    console.log(`DRY-RUN project ${server.name}: ${changed.length ? `UPDATE\n  - ${plan.join('\n  - ')}` : 'UNCHANGED'}`);
    if (errors.length) console.log(`  validation errors:\n  - ${errors.join('\n  - ')}`);
    return;
  }
  if (errors.length) die(`project info invalid:\n  - ${errors.join('\n  - ')}`);
  if (!changed.length) {
    console.log(`UNCHANGED project ${server.name}`);
    return;
  }
  await api('PUT', `/api/v1/account/projects/${server.id}`, {
    json: {
      projectName: server.displayName,
      packageName: server.packageName,
      iconImageId: server.iconImage ? server.iconImage.id : 0,
      bannerImageId,
      introYouTubeVideoId: local.introYouTubeVideoId,
      categoryId: server.category ? server.category.id : 0,
      tags: local.tags,
      price: server.price,
      originalPrice: server.originalPrice,
      description: local.description,
      shortDescription: local.shortDescription
    }
  });
  const updated = await api('GET', projectInfoUri(project));
  saveProjectInfo(updated, editableProjectInfoOf(updated), info.media);
  console.log(`PUSHED project ${server.name}:\n  - ${plan.join('\n  - ')}`);
  console.log(`  view: ${project.baseUrl}/market/items/${server.name}`);
  console.log(`  edit: ${project.baseUrl}/account/projects/${server.name}/edit`);
};

const PROJECT_GALLERY_FILE = 'gallery.json';
const MAX_GALLERY_COUNT = 12;

const fetchServerGallery = async (api, project) => {
  const html = await api('GET', `/account/projects/${encodeURIComponent(project.projectName)}`, { html: true });
  if (!html.includes('productMediaListBody')) {
    die(`cannot read the gallery from ${project.baseUrl}/account/projects/${project.projectName} (no media list on the page)`);
  }
  const items = [];
  const re = /id="mediaItem(\d+)"[\s\S]*?src="[^"]*?\/api\/v1\/media\/([^"?]+)"/g;
  let m;
  while ((m = re.exec(html))) items.push({ id: Number(m[1]), name: decodeURIComponent(m[2]) });
  return items;
};

const galleryFileOf = () => path.join(PROJECT_INFO_DIR, PROJECT_GALLERY_FILE);

const findDocMedia = (from) => {
  const slash = from.lastIndexOf('/');
  if (slash < 0) die(`gallery item "${from}" must be <doc folder>/<file>`);
  const dir = resolveDocDir(from.slice(0, slash));
  const file = from.slice(slash + 1);
  const meta = loadMeta(dir);
  const media = meta.media.find(it => it.original === file || it.name === file);
  const local = path.join(dir, 'media', media ? media.name : file);
  return { media, local };
};

const resolveGalleryItem = async (api, item, dryRun) => {
  if (item.id) return item;
  let source;
  if (item.from) {
    const { media, local } = findDocMedia(item.from);
    if (media && media.id) return { ...item, id: media.id, name: media.name };
    source = local;
  } else if (item.file) {
    source = path.resolve(PROJECT_INFO_DIR, item.file);
  } else {
    die(`gallery item ${JSON.stringify(item)} needs one of id, from, file`);
  }
  if (!fs.existsSync(source)) die(`gallery file not found: ${source}`);
  if (dryRun) return { ...item, id: 0, name: '(upload)' };
  const form = new FormData();
  form.append('file', new Blob([fs.readFileSync(source)]), path.basename(source));
  const media = await api('POST', '/api/v1/media/add', { form });
  console.log(`  media ${path.basename(source)} -> ${MEDIA_PREFIX}${media.name}`);
  return { ...item, id: media.id, name: media.name };
};

const cmdGalleryPull = async (args) => {
  const project = loadProject();
  const api = createApi(project.baseUrl);
  const server = await fetchServerGallery(api, project);
  const file = galleryFileOf();
  const existing = readJson(file);
  if (existing && !args.force && JSON.stringify(existing.items.map(it => it.id)) !== JSON.stringify((existing.sync || {}).ids)) {
    die(`${file} has local changes, use --force to overwrite`);
  }
  writeJson(file, { items: server, sync: { ids: server.map(it => it.id) } });
  console.log(`PULLED gallery (${server.length} images) -> ${file}`);
  for (const it of server) console.log(`  ${it.id} ${project.baseUrl}${MEDIA_PREFIX}${it.name}`);
};

const cmdGalleryPush = async (args) => {
  const project = loadProject();
  const api = createApi(project.baseUrl);
  const dryRun = !!args['dry-run'];
  const file = galleryFileOf();
  const gallery = readJson(file);
  if (!gallery) die(`missing ${file}, run: gallery-pull`);
  if (gallery.items.length > MAX_GALLERY_COUNT) die(`gallery has ${gallery.items.length} images, max ${MAX_GALLERY_COUNT}`);
  const server = await fetchServerGallery(api, project);
  if (!args.force && JSON.stringify(server.map(it => it.id)) !== JSON.stringify((gallery.sync || {}).ids)) {
    die('gallery changed on server since last pull, run gallery-pull (or use --force)');
  }
  const desired = [];
  for (const item of gallery.items) desired.push(await resolveGalleryItem(api, item, dryRun));
  let keep = 0;
  while (keep < server.length && keep < desired.length && server[keep].id === desired[keep].id) ++keep;
  const removes = server.slice(keep);
  const adds = desired.slice(keep);
  const label = (it) => `${it.id || '(new)'} ${it.from || it.file || it.name}`;
  const plan = [
    ...removes.map(it => `remove ${it.id} ${it.name}`),
    ...adds.map(it => `add    ${label(it)}`)
  ];
  if (dryRun) {
    console.log(`DRY-RUN gallery: keep ${keep}, ${plan.length ? `\n  - ${plan.join('\n  - ')}` : 'UNCHANGED'}`);
    return;
  }
  if (!gallery.items.every((it, i) => it.id === desired[i].id && it.name === desired[i].name)) {
    gallery.items = desired;
    writeJson(file, gallery);
  }
  for (const it of removes) await api('DELETE', `/api/v1/account/projects/${project.projectId}/medias/${it.id}`);
  for (const it of adds) await api('PUT', `/api/v1/account/projects/${project.projectId}/medias/${it.id}`);
  const updated = await fetchServerGallery(api, project);
  writeJson(file, { items: desired.map((it, i) => ({ ...it, name: (updated[i] || it).name })), sync: { ids: updated.map(it => it.id) } });
  console.log(`PUSHED gallery (${updated.length} images):\n  - ${plan.join('\n  - ') || 'unchanged'}`);
  console.log(`  view: ${project.baseUrl}/market/items/${project.projectName}`);
};

const PREVIEW_DIR = path.join(HOME_DIR, 'ezydocs-preview');
const MD_TO_HTML_SOURCE = path.join(__dirname, 'preview', 'MdToHtml.java');
const TOC_NUMBERING_OLD = 'numbering[level - 1] = (numbering[level - 1] || 0) + 1;\n        numbering = numbering.slice(0, level);';
const TOC_NUMBERING_NEW = 'var depth = level - topHeadingLevel;\n        for (var i = 0; i < depth; ++i) {\n            numbering[i] = numbering[i] || 1;\n        }\n        numbering[depth] = (numbering[depth] || 0) + 1;\n        numbering = numbering.slice(0, depth + 1);';

const latestJar = (dir, prefix) => {
  if (!fs.existsSync(dir)) return null;
  const jars = fs.readdirSync(dir).filter(f => f.startsWith(prefix) && f.endsWith('.jar')).sort();
  return jars.length ? path.join(dir, jars[jars.length - 1]) : null;
};

const prepareMarkdownRenderer = (args) => {
  const { execFileSync } = require('child_process');
  const home = args['ezyplatform-home'] || process.env.EZYPLATFORM_HOME;
  if (!home) {
    die('preview needs a local EzyPlatform installation: set EZYPLATFORM_HOME or pass --ezyplatform-home DIR');
  }
  const markdownJar = latestJar(path.join(home, 'web/plugins/markdown/lib'), 'markdown-sdk-');
  const ezyarticleJar = latestJar(path.join(home, 'web/plugins/ezyarticle/lib'), 'ezyarticle-sdk-');
  if (!markdownJar || !ezyarticleJar || !fs.existsSync(path.join(home, 'lib'))) {
    die(`cannot find markdown-sdk / ezyarticle-sdk jars under ${home}, set EZYPLATFORM_HOME or --ezyplatform-home`);
  }
  const libClasspath = [markdownJar, ezyarticleJar, path.join(home, 'lib', '*')].join(path.delimiter);
  const classesDir = path.join(PREVIEW_DIR, 'classes');
  const classFile = path.join(classesDir, 'MdToHtml.class');
  if (!fs.existsSync(classFile) || fs.statSync(classFile).mtimeMs < fs.statSync(MD_TO_HTML_SOURCE).mtimeMs) {
    fs.mkdirSync(classesDir, { recursive: true });
    execFileSync('javac', ['-cp', libClasspath, '-d', classesDir, MD_TO_HTML_SOURCE], { stdio: 'inherit' });
  }
  const classpath = [classesDir, libClasspath].join(path.delimiter);
  return (markdownFile) => {
    const outFile = path.join(PREVIEW_DIR, 'content.html');
    execFileSync('java', ['-cp', classpath, 'MdToHtml', markdownFile, outFile], { stdio: ['ignore', 'ignore', 'pipe'] });
    return fs.readFileSync(outFile, 'utf8');
  };
};

const findMatchingDivClose = (html, from) => {
  const re = /<\/?div\b[^>]*>/g;
  re.lastIndex = from;
  let depth = 1;
  let m;
  while ((m = re.exec(html))) {
    depth += m[0][1] === '/' ? -1 : 1;
    if (depth === 0) return m.index;
  }
  return -1;
};

const fetchPreviewShell = async (project, meta, lang, layoutUrl) => {
  if (layoutUrl) {
    const res = await fetch(layoutUrl);
    if (!res.ok) die(`cannot load --layout-url ${layoutUrl}: HTTP ${res.status}`);
    return { html: await res.text(), slug: layoutUrl };
  }
  const query = lang === DEFAULT_LANG ? '' : `?lang=${lang}`;
  const docsUrl = (slug) => `${project.baseUrl}/market/items/${project.projectName}/docs/${encodeURIComponent(slug)}${query}`;
  const candidates = [];
  if (meta.slug && meta.status === 'PUBLISHED') candidates.push(meta.slug);
  const docs = await fetchAllDocs(createApi(project.baseUrl), project);
  candidates.push(...docs.filter(it => it.status === 'PUBLISHED').map(it => it.slug));
  for (const slug of candidates) {
    const res = await fetch(docsUrl(slug));
    if (res.ok) return { html: await res.text(), slug };
  }
  die('cannot find any published doc page of this project to use as the preview layout, pass --layout-url <a published doc URL of another project>');
};

const cmdPreview = async (args) => {
  const project = loadProject();
  const dir = resolveDocDir(args._[1] || die('usage: preview <folder> [--lang vi] [--port 8765] [--no-open]'));
  const meta = loadMeta(dir);
  const lang = args.lang || DEFAULT_LANG;
  const contentFile = path.join(dir, contentFileOf(lang));
  if (!fs.existsSync(contentFile)) die(`missing ${contentFile}`);
  const port = Number(args.port || 8765);
  const local = `http://127.0.0.1:${port}`;
  const render = prepareMarkdownRenderer(args);
  const shell = await fetchPreviewShell(project, meta, lang, args['layout-url']);
  const assets = new Map();
  let page = shell.html
    .replace(/<head>/i, `<head>\n<base href="${project.baseUrl}/">`)
    .replace(/<script[^>]*googletagmanager[\s\S]*?<\/script>/gi, '')
    .replace(/<script>(?:(?!<\/script>)[\s\S])*gtag\((?:(?!<\/script>)[\s\S])*<\/script>/gi, '')
    .replace(TOC_NUMBERING_OLD, TOC_NUMBERING_NEW)
    .replace(/<body([^>]*)>/i, `<body$1>\n<div style="position:fixed;left:12px;bottom:12px;z-index:99999;background:#b45309;color:#fff;padding:6px 12px;border-radius:6px;font:600 13px system-ui">PREVIEW LOCAL - ${path.basename(dir)}${lang === DEFAULT_LANG ? '' : ` (${lang})`}</div>`);
  const fontsLink = page.match(/href="(\/css\/fonts\.css[^"]*)"/);
  if (fontsLink) {
    const css = await (await fetch(project.baseUrl + fontsLink[1])).text();
    assets.set('/css/fonts.css', { type: 'text/css', body: Buffer.from(css) });
    for (const [, font] of css.matchAll(/url\((\/fonts\/[^)]+)\)/g)) {
      const res = await fetch(project.baseUrl + font);
      if (res.ok) assets.set(font, { type: 'font/woff2', body: Buffer.from(await res.arrayBuffer()) });
    }
    page = page.replace(fontsLink[0], `href="${local}/css/fonts.css"`);
  }
  const open = page.match(/<div[^>]*id="post-content-body"[^>]*>/);
  const start = open ? open.index + open[0].length : -1;
  const end = start < 0 ? -1 : findMatchingDivClose(page, start);
  if (end < 0) die('cannot find post-content-body in the layout page');
  const mediaDir = path.join(dir, 'media');
  const buildPage = () => {
    const currentMeta = loadMeta(dir);
    const title = currentMeta.titles[lang] || currentMeta.titles[DEFAULT_LANG] || currentMeta.slug;
    const localMedia = new Set(fs.existsSync(mediaDir) ? fs.readdirSync(mediaDir) : []);
    const content = render(contentFile).replace(/src="(?:\.\/)?(?:\/api\/v1\/)?media\/([^"]+)"/g, (m, name) =>
      localMedia.has(name) ? `src="${local}/media/${name}"` : `src="${project.baseUrl}${MEDIA_PREFIX}${name}"`);
    return (page.slice(0, start) + content + page.slice(end))
      .replace(/(<h1 class="post-title">)[\s\S]*?(<\/h1>)/, `$1${title}$2`);
  };
  buildPage();
  const server = http.createServer((req, res) => {
    const uri = decodeURIComponent(new URL(req.url, local).pathname);
    try {
      if (uri === '/' || uri === '/index.html') {
        res.writeHead(200, { 'Content-Type': 'text/html; charset=utf-8', 'Cache-Control': 'no-store' });
        return res.end(buildPage());
      }
      if (uri.startsWith('/media/')) {
        const file = path.join(mediaDir, path.basename(uri));
        if (fs.existsSync(file)) {
          res.writeHead(200, { 'Cache-Control': 'no-store' });
          return res.end(fs.readFileSync(file));
        }
      }
      const asset = assets.get(uri);
      if (asset) {
        res.writeHead(200, { 'Content-Type': asset.type, 'Access-Control-Allow-Origin': '*' });
        return res.end(asset.body);
      }
      res.writeHead(404);
      res.end('not found');
    } catch (e) {
      res.writeHead(500, { 'Content-Type': 'text/plain; charset=utf-8' });
      res.end(String(e.stderr || e.message));
    }
  });
  await new Promise((resolve, reject) => server.on('error', reject).listen(port, '127.0.0.1', resolve));
  console.log(`PREVIEW ${path.basename(dir)} (layout from docs/${shell.slug}): ${local}/`);
  console.log('  edit content*.md / meta.json / media and reload the page; Ctrl+C to stop');
  if (!args['no-open']) openBrowser(`${local}/`);
};

const USAGE = `Usage: node ezydocs.js <command> [...]
  login [--force] [--base-url URL]       open the browser for EzyLogin CLI approval, save accessToken
  init <projectName> [--base-url URL]    write marketplace/project.json
  list                                   list server docs of the project
  status [--offline]                     compare local folders with server
  pull [id|slug|folder]... [--langs vi] [--force]
  new <slug> [--type T] [--title "..."] [--priority N]
  upload-media <folder>... [--dry-run]
  push <folder>... [--draft|--publish] [--langs default,vi] [--all] [--dry-run]
  publish <folder>...
  priority <folder> <N> [--dry-run]
  preview <folder> [--lang vi] [--port 8765] [--no-open] [--ezyplatform-home DIR] [--layout-url URL]
  project-pull [--force]                 pull project description/short description/tags/YouTube into marketplace/_project
  project-push [--dry-run] [--force]     update those fields on the server, keep every other field as it is
  gallery-pull [--force]                 pull the project's demo images (market item gallery) into marketplace/_project/gallery.json
  gallery-push [--dry-run] [--force]     make the server gallery match gallery.json (same images, same order)`;

const main = async () => {
  const args = parseArgs(process.argv.slice(2));
  const commands = {
    login: cmdLogin,
    init: cmdInit,
    list: cmdList,
    status: cmdStatus,
    pull: cmdPull,
    new: cmdNew,
    'upload-media': cmdUploadMedia,
    push: cmdPush,
    publish: cmdPublish,
    priority: cmdPriority,
    preview: cmdPreview,
    'project-pull': cmdProjectPull,
    'project-push': cmdProjectPush,
    'gallery-pull': cmdGalleryPull,
    'gallery-push': cmdGalleryPush
  };
  const command = commands[args._[0]];
  if (!command) {
    console.log(USAGE);
    process.exit(args._[0] ? 1 : 0);
  }
  await command(args);
};

main().catch(e => die(e.stack || e.message));
