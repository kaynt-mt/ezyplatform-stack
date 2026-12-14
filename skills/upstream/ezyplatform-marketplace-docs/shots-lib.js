'use strict';

const fs = require('fs');
const path = require('path');

const PAGE_HELPERS = () => {
  const find = (s) => {
    if (s.startsWith('text:')) {
      const t = s.slice(5);
      return [...document.querySelectorAll('a,button,label,span,h1,h2,h3,p,div')]
        .filter(e => e.offsetParent !== null && e.textContent.trim() === t)
        .pop() || null;
    }
    const e = document.querySelector(s);
    return e && e.getClientRects().length ? e : null;
  };
  const toDoc = (r) => ({ x: r.left + scrollX, y: r.top + scrollY, r: r.right + scrollX, b: r.bottom + scrollY });
  const rectOf = (sel, closest) => {
    let e = find(sel);
    if (!e) return null;
    if (closest) e = e.closest(closest) || e;
    if (closest === '.form-group') {
      const rs = [...e.children]
        .filter(c => c.getClientRects().length && !c.classList.contains('d-none'))
        .map(c => c.getBoundingClientRect());
      if (rs.length) {
        return toDoc({
          left: Math.min(...rs.map(r => r.left)),
          top: Math.min(...rs.map(r => r.top)),
          right: Math.max(...rs.map(r => r.right)),
          bottom: Math.max(...rs.map(r => r.bottom))
        });
      }
    }
    return toDoc(e.getBoundingClientRect());
  };
  const union = (sels, closest) => sels.map(s => rectOf(s, closest)).filter(Boolean).reduce((a, c) => a
    ? { x: Math.min(a.x, c.x), y: Math.min(a.y, c.y), r: Math.max(a.r, c.r), b: Math.max(a.b, c.b) }
    : c, null);
  window.__shotsUnion = union;
  window.__shotsClear = () => document.querySelectorAll('.shots-mark').forEach(e => e.remove());
  window.__shotsMark = (items) => {
    window.__shotsClear();
    const host = document.querySelector('dialog[open]');
    let ox = 0, oy = 0;
    if (host) {
      host.style.overflow = 'visible';
      const hr = host.getBoundingClientRect();
      ox = hr.left + scrollX + host.clientLeft - host.scrollLeft;
      oy = hr.top + scrollY + host.clientTop - host.scrollTop;
    }
    const container = host || document.body;
    for (const it of items) {
      const u = union(it.sels, it.closest);
      if (!u) continue;
      if (it.rightOf) {
        const rr = rectOf(it.rightOf);
        if (rr) u.r = rr.r;
      }
      const pad = it.pad ?? 6;
      u.x -= ox; u.r -= ox; u.y -= oy; u.b -= oy;
      const box = document.createElement('div');
      box.className = 'shots-mark';
      box.style.cssText = `position:absolute;z-index:2147483646;pointer-events:none;border:3px solid #e11d48;border-radius:8px;box-shadow:0 0 0 2px rgba(255,255,255,.7);left:${u.x - pad}px;top:${u.y - pad}px;width:${u.r - u.x + pad * 2}px;height:${u.b - u.y + pad * 2}px`;
      const badge = document.createElement('div');
      badge.className = 'shots-mark';
      const bx = it.side === 'right' ? u.r + pad - 13 : u.x - pad - 13;
      badge.style.cssText = `position:absolute;z-index:2147483647;pointer-events:none;width:26px;height:26px;border-radius:50%;background:#e11d48;color:#fff;font:700 15px/26px -apple-system,system-ui,sans-serif;text-align:center;box-shadow:0 2px 6px rgba(0,0,0,.35);left:${bx}px;top:${u.y - pad - 13}px`;
      badge.textContent = it.n;
      container.appendChild(box);
      container.appendChild(badge);
    }
  };
  window.__shotsBlur = (sels) => sels.forEach(s => document.querySelectorAll(s).forEach(e => { e.style.filter = 'blur(5px)'; }));
  window.__shotsHideFloating = () => [...document.querySelectorAll('body *')].forEach(e => {
    if (getComputedStyle(e).position === 'fixed' && e.getBoundingClientRect().left > innerWidth - 120) e.style.display = 'none';
  });
  window.__shotsOnlyAdminMenu = (label) => {
    const items = [...document.querySelectorAll('.nav-sidebar > li.nav-item, .nav-sidebar > li.nav-header')];
    items.forEach(li => {
      const text = (li.querySelector('p') || {}).textContent || '';
      if (!text.includes(label)) li.style.display = 'none';
      else li.id = 'shotsMenu';
    });
  };
};

const installShots = async (context) => context.addInitScript(PAGE_HELPERS);

const createShooter = (page, outDir) => {
  fs.mkdirSync(outDir, { recursive: true });
  return async (name, marks, clip) => {
    await page.evaluate(() => window.__shotsHideFloating());
    if (clip.blur) await page.evaluate(sels => window.__shotsBlur(sels), clip.blur);
    await page.evaluate(m => window.__shotsMark(m), marks);
    const c = await page.evaluate(([sels, closest, m]) => {
      const u = window.__shotsUnion(sels, closest);
      return u && { x: Math.max(0, u.x - m), y: Math.max(0, u.y - m), width: u.r - u.x + m * 2, height: u.b - u.y + m * 2 };
    }, [clip.sels, clip.closest || null, clip.margin ?? 24]);
    if (!c) throw new Error(`no clip area for ${name}`);
    await page.evaluate(() => { const d = document.getElementById('e2e-banner'); if (d) d.style.visibility = 'hidden'; });
    const file = path.join(outDir, `${name}.png`);
    await page.screenshot({ path: file, clip: c });
    await page.evaluate(() => {
      window.__shotsClear();
      const d = document.getElementById('e2e-banner');
      if (d) d.style.visibility = '';
    });
    return file;
  };
};

module.exports = { installShots, createShooter };
