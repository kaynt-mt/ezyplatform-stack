#!/usr/bin/env node
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';
import { pathToFileURL } from 'node:url';

const USAGE = `usage:
  node compare_sites.mjs capture --urls pairs.json --side wp|ezy --out DIR [options]
  node compare_sites.mjs compare --pairs pairs.json --out DIR [options]
  node compare_sites.mjs urls --urls url-map.json --base https://new-site --out DIR [--concurrency 5]
options: --viewports 1440x900,390x844  --wait 1500  --headed  --only name1,name2  --min-text 0.9
pairs.json: [{"name":"home","wp":"https://old/","ezy":"https://new/"}]
url-map.json: [{"old":"https://old/a/","new":"/posts/a"}] or {"https://old/a/":"/posts/a"}
Run it from the folder where playwright-core is installed (npm i playwright-core; optional: pixelmatch pngjs).`;

function parseArgs(argv) {
  const args = { _: [] };
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (a.startsWith('--')) {
      const key = a.slice(2);
      const next = argv[i + 1];
      if (next === undefined || next.startsWith('--')) args[key] = true;
      else { args[key] = next; i++; }
    } else args._.push(a);
  }
  return args;
}

const cwdRequire = createRequire(path.join(process.cwd(), 'noop.js'));

async function optionalModule(name) {
  try {
    const resolved = cwdRequire.resolve(name);
    const mod = await import(pathToFileURL(resolved).href);
    return mod.default || mod;
  } catch {
    return null;
  }
}

async function launchBrowser(headed) {
  let pw;
  try {
    pw = cwdRequire('playwright-core');
  } catch {
    throw new Error('playwright-core not found in ' + process.cwd() + ': run npm i playwright-core here');
  }
  const opts = { headless: !headed };
  const attempts = [];
  if (process.env.CHROME_PATH) attempts.push({ ...opts, executablePath: process.env.CHROME_PATH });
  attempts.push({ ...opts, channel: 'chrome' }, { ...opts, channel: 'msedge' }, opts);
  let lastError;
  for (const o of attempts) {
    try {
      return await pw.chromium.launch(o);
    } catch (e) {
      lastError = e;
    }
  }
  throw new Error('cannot start Chrome/Edge (set CHROME_PATH): ' + (lastError && lastError.message));
}

function viewportsOf(args) {
  return String(args.viewports || '1440x900,390x844').split(',').map(v => {
    const [w, h] = v.split('x').map(Number);
    return { name: w >= 1000 ? 'desktop' : (w >= 700 ? 'tablet' : 'mobile'), width: w, height: h };
  });
}

function readJson(file) {
  return JSON.parse(fs.readFileSync(file, 'utf8'));
}

function selectPairs(pairs, args) {
  if (!args.only) return pairs;
  const names = new Set(String(args.only).split(','));
  return pairs.filter(p => names.has(p.name));
}

function safeName(s) {
  return String(s).replace(/[^a-zA-Z0-9._-]+/g, '-').slice(0, 80);
}

const METRICS_SCRIPT = () => {
  const q = s => document.querySelector(s);
  const body = document.body ? document.body.innerText || '' : '';
  const imgs = Array.from(document.images);
  return {
    title: document.title.trim(),
    description: (q('meta[name="description"]') || {}).content || '',
    canonical: (q('link[rel="canonical"]') || {}).href || '',
    h1: Array.from(document.querySelectorAll('h1')).map(e => e.innerText.trim()).filter(Boolean),
    headings: document.querySelectorAll('h2,h3').length,
    text: body.replace(/\s+/g, ' ').trim(),
    images: imgs.length,
    brokenImages: imgs
      .filter(i => i.getAttribute('src') && i.complete && i.naturalWidth === 0)
      .map(i => i.currentSrc || i.src)
      .slice(0, 10),
    links: document.querySelectorAll('a[href]').length,
    rawShortcodes: (body.match(/\[\/?[a-z_][a-z0-9_-]*(?:\s[^\]\n]{0,80})?\]/gi) || []).slice(0, 10),
    wpBlockComments: document.documentElement.innerHTML.includes('<!-- wp:'),
    horizontalScroll: document.documentElement.scrollWidth > window.innerWidth + 1,
    pageHeight: document.documentElement.scrollHeight
  };
};

const STYLES_SCRIPT = () => {
  const pick = el => {
    if (!el) return null;
    const s = getComputedStyle(el);
    const r = el.getBoundingClientRect();
    return {
      color: s.color, background: s.backgroundColor, fontFamily: s.fontFamily, fontSize: s.fontSize,
      fontWeight: s.fontWeight, lineHeight: s.lineHeight, letterSpacing: s.letterSpacing,
      textTransform: s.textTransform, padding: s.padding, margin: s.margin, borderRadius: s.borderRadius,
      boxShadow: s.boxShadow, position: s.position, width: Math.round(r.width), height: Math.round(r.height)
    };
  };
  const selectors = {
    body: 'body', header: 'header, .site-header, #masthead', nav: 'nav, .main-navigation',
    navLink: 'nav a, .main-navigation a', h1: 'h1', h2: 'h2', h3: 'h3', paragraph: 'main p, article p, p',
    link: 'main a, article a', button: '.wp-block-button__link, button, .button, input[type=submit]',
    container: '.container, .site-content, main, #content', sidebar: 'aside, .sidebar, #secondary',
    footer: 'footer, .site-footer, #colophon', card: 'article, .post, .hentry'
  };
  const out = { styles: {}, rootVariables: {} };
  for (const [key, sel] of Object.entries(selectors)) out.styles[key] = pick(document.querySelector(sel));
  try {
    for (const sheet of Array.from(document.styleSheets)) {
      let rules;
      try { rules = sheet.cssRules; } catch { continue; }
      for (const rule of Array.from(rules || [])) {
        if (rule.selectorText && /(^|,)\s*(:root|body)\s*(,|$)/.test(rule.selectorText)) {
          for (const prop of Array.from(rule.style)) {
            if (prop.startsWith('--') && Object.keys(out.rootVariables).length < 200) {
              out.rootVariables[prop] = rule.style.getPropertyValue(prop).trim();
            }
          }
        }
      }
    }
  } catch {}
  const header = document.querySelector('header, .site-header, #masthead');
  const footer = document.querySelector('footer, .site-footer, #colophon');
  const logo = document.querySelector('.custom-logo, .site-logo img, header img');
  const icon = document.querySelector('link[rel~="icon"]');
  out.logo = logo ? logo.currentSrc || logo.src : '';
  out.favicon = icon ? icon.href : '';
  out.fonts = Array.from(document.querySelectorAll('link[href*="fonts.googleapis"], link[href*="fonts.bunny"]')).map(l => l.href);
  out.headerHtml = header ? header.outerHTML.replace(/\s+/g, ' ').slice(0, 4000) : '';
  out.footerHtml = footer ? footer.outerHTML.replace(/\s+/g, ' ').slice(0, 4000) : '';
  out.menu = Array.from(document.querySelectorAll('nav a, .main-navigation a')).slice(0, 60)
    .map(a => ({ text: a.innerText.trim(), href: a.getAttribute('href') }));
  return out;
};

async function autoScroll(page) {
  await page.evaluate(async () => {
    const step = Math.max(200, Math.floor(window.innerHeight * 0.8));
    for (let y = 0; y < document.documentElement.scrollHeight && y < 30000; y += step) {
      window.scrollTo(0, y);
      await new Promise(r => setTimeout(r, 80));
    }
    window.scrollTo(0, 0);
  });
}

async function visit(browser, url, viewport, wait, shotFile, withStyles) {
  const context = await browser.newContext({ viewport: { width: viewport.width, height: viewport.height }, ignoreHTTPSErrors: true });
  const page = await context.newPage();
  const consoleErrors = [];
  page.on('console', m => { if (m.type() === 'error') consoleErrors.push(m.text().slice(0, 200)); });
  page.on('pageerror', e => consoleErrors.push(String(e.message || e).slice(0, 200)));
  let status = 0;
  let finalUrl = url;
  let error = '';
  let metrics = null;
  let styles = null;
  try {
    const response = await page.goto(url, { waitUntil: 'domcontentloaded', timeout: 45000 });
    status = response ? response.status() : 0;
    finalUrl = page.url();
    await page.waitForLoadState('load', { timeout: 15000 }).catch(() => {});
    await autoScroll(page);
    await page.waitForTimeout(wait);
    metrics = await page.evaluate(METRICS_SCRIPT);
    if (withStyles) styles = await page.evaluate(STYLES_SCRIPT);
    await page.screenshot({ path: shotFile, fullPage: true, timeout: 30000 }).catch(async () => {
      await page.screenshot({ path: shotFile, timeout: 30000 });
    });
  } catch (e) {
    error = String(e.message || e).split('\n')[0];
  }
  await context.close();
  return { url, finalUrl, status, error, consoleErrors: consoleErrors.slice(0, 10), metrics, styles, screenshot: path.basename(shotFile) };
}

function words(text) {
  return (String(text || '').toLowerCase().match(/[\p{L}\p{N}]+/gu) || []);
}

function similarity(a, b) {
  const grams = t => {
    const w = words(t);
    const s = new Set();
    for (let i = 0; i < w.length - 1; i++) s.add(w[i] + ' ' + w[i + 1]);
    if (w.length === 1) s.add(w[0]);
    return s;
  };
  const A = grams(a);
  const B = grams(b);
  if (!A.size && !B.size) return 1;
  let inter = 0;
  for (const g of A) if (B.has(g)) inter++;
  return inter / (A.size + B.size - inter);
}

async function pixelDiff(fileA, fileB, outFile) {
  const pixelmatch = await optionalModule('pixelmatch');
  const pngjs = await optionalModule('pngjs');
  if (!pixelmatch || !pngjs || !fs.existsSync(fileA) || !fs.existsSync(fileB)) return null;
  const PNG = pngjs.PNG || pngjs;
  const a = PNG.sync.read(fs.readFileSync(fileA));
  const b = PNG.sync.read(fs.readFileSync(fileB));
  const width = Math.min(a.width, b.width);
  const height = Math.min(a.height, b.height, 12000);
  const crop = img => {
    const out = new PNG({ width, height });
    PNG.bitblt(img, out, 0, 0, width, height, 0, 0);
    return out;
  };
  const ca = crop(a);
  const cb = crop(b);
  const diff = new PNG({ width, height });
  const count = pixelmatch(ca.data, cb.data, diff.data, width, height, { threshold: 0.15 });
  fs.writeFileSync(outFile, PNG.sync.write(diff));
  return Math.round((count / (width * height)) * 1000) / 1000;
}

function esc(s) {
  return String(s == null ? '' : s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
}

function evaluatePair(wp, ezy, minText) {
  const issues = [];
  const m1 = wp.metrics || {};
  const m2 = ezy.metrics || {};
  if (ezy.error) issues.push('ezy_error');
  const okStatus = s => s >= 200 && s < 300;
  if (okStatus(wp.status) ? !okStatus(ezy.status) : ezy.status !== wp.status) issues.push('ezy_status_' + ezy.status);
  const text = similarity(m1.text, m2.text);
  if (text < minText) issues.push('text');
  if ((m1.title || '') !== (m2.title || '')) issues.push('title');
  if (JSON.stringify(m1.h1 || []) !== JSON.stringify(m2.h1 || [])) issues.push('h1');
  if ((m2.brokenImages || []).length) issues.push('broken_images');
  if ((m2.images || 0) < (m1.images || 0)) issues.push('fewer_images');
  if ((m2.rawShortcodes || []).length) issues.push('raw_shortcodes');
  if (m2.wpBlockComments) issues.push('wp_block_comments');
  if (m2.horizontalScroll) issues.push('horizontal_scroll');
  if ((ezy.consoleErrors || []).length) issues.push('console_errors');
  return { text: Math.round(text * 100) / 100, issues };
}

async function cmdCapture(args) {
  const pairs = selectPairs(readJson(args.urls), args);
  const side = args.side === 'ezy' ? 'ezy' : 'wp';
  const out = path.resolve(args.out);
  fs.mkdirSync(out, { recursive: true });
  const browser = await launchBrowser(!!args.headed);
  const wait = Number(args.wait || 1500);
  const results = [];
  try {
    for (const pair of pairs) {
      for (const vp of viewportsOf(args)) {
        const shot = path.join(out, `${safeName(pair.name)}-${vp.name}.png`);
        const r = await visit(browser, pair[side], vp, wait, shot, vp.name === 'desktop');
        const entry = { name: pair.name, viewport: vp.name, ...r };
        results.push(entry);
        if (r.styles) fs.writeFileSync(path.join(out, `${safeName(pair.name)}-styles.json`), JSON.stringify(r.styles, null, 2));
        console.log(`CAPTURE ${pair.name} ${vp.name} status=${r.status}${r.error ? ' error=' + r.error : ''} shot=${path.basename(shot)}`);
      }
    }
  } finally {
    await browser.close();
  }
  const slim = results.map(r => ({ ...r, styles: undefined, metrics: r.metrics && { ...r.metrics, text: r.metrics.text.slice(0, 2000) } }));
  fs.writeFileSync(path.join(out, 'capture.json'), JSON.stringify(slim, null, 2));
  console.log('RESULT_DIR=' + out);
}

async function cmdCompare(args) {
  const pairs = selectPairs(readJson(args.pairs), args);
  const out = path.resolve(args.out);
  fs.mkdirSync(out, { recursive: true });
  const minText = Number(args['min-text'] || 0.9);
  const wait = Number(args.wait || 1500);
  const browser = await launchBrowser(!!args.headed);
  const rows = [];
  let failed = 0;
  try {
    for (const pair of pairs) {
      for (const vp of viewportsOf(args)) {
        const base = `${safeName(pair.name)}-${vp.name}`;
        const wp = await visit(browser, pair.wp, vp, wait, path.join(out, base + '-wp.png'), false);
        const ezy = await visit(browser, pair.ezy, vp, wait, path.join(out, base + '-ezy.png'), false);
        const pixel = await pixelDiff(path.join(out, base + '-wp.png'), path.join(out, base + '-ezy.png'), path.join(out, base + '-diff.png')).catch(() => null);
        const ev = evaluatePair(wp, ezy, minText);
        const ok = ev.issues.length === 0;
        if (!ok) failed++;
        const m1 = wp.metrics || {};
        const m2 = ezy.metrics || {};
        rows.push({ name: pair.name, viewport: vp.name, base, wp, ezy, pixel, ...ev, ok });
        console.log([
          'PAIR', pair.name, vp.name,
          `status=${wp.status}/${ezy.status}`,
          `title=${m1.title === m2.title ? 'same' : 'diff'}`,
          `h1=${JSON.stringify(m1.h1 || []) === JSON.stringify(m2.h1 || []) ? 'same' : 'diff'}`,
          `text=${ev.text}`,
          `img=${m1.images ?? '-'}/${m2.images ?? '-'}`,
          `broken=${(m1.brokenImages || []).length}/${(m2.brokenImages || []).length}`,
          `links=${m1.links ?? '-'}/${m2.links ?? '-'}`,
          `height=${m1.pageHeight ?? '-'}/${m2.pageHeight ?? '-'}`,
          `console=${wp.consoleErrors.length}/${ezy.consoleErrors.length}`,
          pixel == null ? 'pixel=-' : `pixel=${pixel}`,
          ok ? 'RESULT=ok' : `RESULT=check:${ev.issues.join(',')}`
        ].join(' '));
      }
    }
  } finally {
    await browser.close();
  }
  const html = [
    '<!doctype html><meta charset="utf-8"><title>WordPress vs EzyPlatform</title>',
    '<style>body{font:14px system-ui;margin:16px}table{border-collapse:collapse;width:100%}td,th{border:1px solid #ddd;padding:6px;vertical-align:top}',
    '.bad{color:#b00020}.ok{color:#11793b}.shots{display:flex;gap:8px}.shots figure{margin:0;flex:1;max-height:900px;overflow:auto;border:1px solid #ccc}.shots img{width:100%}</style>',
    `<h1>WordPress vs EzyPlatform</h1><p>${rows.length - failed}/${rows.length} ok</p>`
  ];
  for (const r of rows) {
    const m1 = r.wp.metrics || {};
    const m2 = r.ezy.metrics || {};
    html.push(`<h2 class="${r.ok ? 'ok' : 'bad'}">${esc(r.name)} · ${esc(r.viewport)} · ${r.ok ? 'ok' : esc(r.issues.join(', '))}</h2>`);
    html.push('<table><tr><th></th><th>WordPress</th><th>EzyPlatform</th></tr>');
    const line = (k, a, b) => html.push(`<tr><td>${esc(k)}</td><td>${esc(a)}</td><td>${esc(b)}</td></tr>`);
    line('URL', r.wp.finalUrl, r.ezy.finalUrl);
    line('status', r.wp.status + (r.wp.error ? ' ' + r.wp.error : ''), r.ezy.status + (r.ezy.error ? ' ' + r.ezy.error : ''));
    line('title', m1.title, m2.title);
    line('description', m1.description, m2.description);
    line('h1', (m1.h1 || []).join(' | '), (m2.h1 || []).join(' | '));
    line('text similarity', '', r.text);
    line('images / broken', `${m1.images} / ${(m1.brokenImages || []).join(' ')}`, `${m2.images} / ${(m2.brokenImages || []).join(' ')}`);
    line('raw shortcodes', (m1.rawShortcodes || []).join(' '), (m2.rawShortcodes || []).join(' '));
    line('console errors', r.wp.consoleErrors.join(' | '), r.ezy.consoleErrors.join(' | '));
    line('pixel diff', '', r.pixel == null ? 'install pixelmatch + pngjs' : r.pixel);
    html.push('</table><div class="shots">');
    html.push(`<figure><img loading="lazy" src="${esc(r.base)}-wp.png"><figcaption>WordPress</figcaption></figure>`);
    html.push(`<figure><img loading="lazy" src="${esc(r.base)}-ezy.png"><figcaption>EzyPlatform</figcaption></figure>`);
    if (r.pixel != null) html.push(`<figure><img loading="lazy" src="${esc(r.base)}-diff.png"><figcaption>diff</figcaption></figure>`);
    html.push('</div>');
  }
  fs.writeFileSync(path.join(out, 'report.html'), html.join('\n'));
  const slim = rows.map(r => ({ name: r.name, viewport: r.viewport, ok: r.ok, issues: r.issues, text: r.text, pixel: r.pixel,
    wp: { url: r.wp.finalUrl, status: r.wp.status, title: (r.wp.metrics || {}).title, h1: (r.wp.metrics || {}).h1 },
    ezy: { url: r.ezy.finalUrl, status: r.ezy.status, title: (r.ezy.metrics || {}).title, h1: (r.ezy.metrics || {}).h1,
      brokenImages: (r.ezy.metrics || {}).brokenImages, rawShortcodes: (r.ezy.metrics || {}).rawShortcodes, consoleErrors: r.ezy.consoleErrors } }));
  fs.writeFileSync(path.join(out, 'report.json'), JSON.stringify(slim, null, 2));
  console.log(`RESULT_OK=${rows.length - failed}/${rows.length}`);
  console.log('RESULT_REPORT=' + path.join(out, 'report.html'));
  process.exitCode = failed ? 2 : 0;
}

function pathOf(u) {
  try {
    const x = new URL(u, 'http://x');
    return x.pathname.replace(/\/+$/, '') + x.search || '/';
  } catch {
    return u;
  }
}

async function cmdUrls(args) {
  const raw = readJson(args.urls);
  const entries = Array.isArray(raw) ? raw : Object.entries(raw).map(([o, n]) => ({ old: o, new: n }));
  const base = String(args.base || '').replace(/\/+$/, '');
  if (!base) throw new Error('--base is required');
  const out = path.resolve(args.out);
  fs.mkdirSync(out, { recursive: true });
  const concurrency = Number(args.concurrency || 5);
  const results = [];
  let index = 0;
  async function worker() {
    while (index < entries.length) {
      const e = entries[index++];
      const oldUrl = new URL(e.old, 'http://x');
      const target = base + oldUrl.pathname + oldUrl.search;
      const expected = pathOf(e.new);
      let status = 0;
      let location = '';
      let error = '';
      try {
        const res = await fetch(target, { redirect: 'manual', signal: AbortSignal.timeout(30000) });
        status = res.status;
        location = res.headers.get('location') || '';
      } catch (err) {
        error = String(err.message || err);
      }
      const gotPath = location ? pathOf(location) : pathOf(target);
      const ok = (status === 200 && pathOf(target) === expected)
        || ([301, 302, 307, 308].includes(status) && gotPath === expected);
      results.push({ old: e.old, target, expected, status, location, ok, error });
    }
  }
  await Promise.all(Array.from({ length: Math.max(1, concurrency) }, worker));
  const bad = results.filter(r => !r.ok);
  fs.writeFileSync(path.join(out, 'urls.json'), JSON.stringify(results, null, 2));
  for (const r of bad.slice(0, 40)) {
    console.log(`URL_FAIL ${r.status || 'ERR'} ${r.target} -> ${r.location || '-'} expected=${r.expected}${r.error ? ' ' + r.error : ''}`);
  }
  if (bad.length > 40) console.log(`... ${bad.length - 40} more in urls.json`);
  console.log(`RESULT_OK=${results.length - bad.length}/${results.length}`);
  console.log('RESULT_FILE=' + path.join(out, 'urls.json'));
  process.exitCode = bad.length ? 2 : 0;
}

async function main() {
  const args = parseArgs(process.argv.slice(2));
  const cmd = args._[0];
  if (cmd === 'capture' && args.urls && args.out) return cmdCapture(args);
  if (cmd === 'compare' && args.pairs && args.out) return cmdCompare(args);
  if (cmd === 'urls' && args.urls && args.out) return cmdUrls(args);
  console.log(USAGE);
  process.exitCode = 1;
}

main().catch(e => {
  console.error('ERROR ' + (e && e.message ? e.message : e));
  process.exitCode = 1;
});
