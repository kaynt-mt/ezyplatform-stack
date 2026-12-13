(function () {
  'use strict';
  var cfg = window.EZY_DEMO || {};
  var appName = cfg.app || 'app';
  var prefix = 'ezydemo:' + appName + ':';
  var listeners = [];
  var apiHooks = {};

  var TEXT = {
    vi: {
      demo: 'Bản demo', local: 'Dữ liệu lưu trên trình duyệt này', api: 'Dữ liệu thật trên hệ thống',
      role: 'Vai trò', reset: 'Đặt lại dữ liệu mẫu', confirmReset: 'Xoá mọi thay đổi và nạp lại dữ liệu mẫu?'
    },
    en: {
      demo: 'Demo', local: 'Data is kept in this browser', api: 'Live data on the system',
      role: 'Role', reset: 'Reset sample data', confirmReset: 'Discard all changes and reload the sample data?'
    }
  };
  var t = TEXT[cfg.lang] || TEXT.en;

  function key(name) { return prefix + name; }

  function readJson(name, fallback) {
    try {
      var raw = localStorage.getItem(key(name));
      return raw ? JSON.parse(raw) : fallback;
    } catch (e) {
      return fallback;
    }
  }

  function writeJson(name, value) {
    localStorage.setItem(key(name), JSON.stringify(value));
  }

  function uid() {
    return Date.now().toString(36) + Math.random().toString(36).slice(2, 8);
  }

  function seedData() {
    var el = document.getElementById('ezy-demo-seed');
    if (!el) return {};
    try { return JSON.parse(el.textContent || '{}') || {}; } catch (e) { return {}; }
  }

  function loadSeed(force) {
    if (!force && readJson('__seedVersion', null) === cfg.seedVersion) return;
    var seed = seedData();
    Object.keys(localStorage).forEach(function (k) {
      if (k.indexOf(prefix) === 0) localStorage.removeItem(k);
    });
    Object.keys(seed).forEach(function (col) {
      if (col.charAt(0) === '_') return;
      var rows = (seed[col] || []).map(function (row) {
        var copy = Object.assign({}, row);
        if (copy.id === undefined || copy.id === null) copy.id = uid();
        return copy;
      });
      writeJson('col:' + col, rows);
    });
    writeJson('__seedVersion', cfg.seedVersion);
  }

  function emit(col, action, item) {
    listeners.forEach(function (fn) {
      try { fn({ collection: col, action: action, item: item }); } catch (e) { console.error(e); }
    });
  }

  function matches(row, filter) {
    if (!filter) return true;
    if (typeof filter === 'function') return filter(row);
    return Object.keys(filter).every(function (k) { return row[k] === filter[k]; });
  }

  var local = {
    list: function (col, opts) {
      opts = opts || {};
      var rows = readJson('col:' + col, []).filter(function (r) { return matches(r, opts.filter); });
      if (opts.sort) {
        var field = opts.sort.replace(/^-/, '');
        var dir = opts.sort.charAt(0) === '-' ? -1 : 1;
        rows.sort(function (a, b) { return a[field] > b[field] ? dir : a[field] < b[field] ? -dir : 0; });
      }
      if (opts.limit) rows = rows.slice(opts.offset || 0, (opts.offset || 0) + opts.limit);
      return Promise.resolve(rows);
    },
    get: function (col, id) {
      var row = readJson('col:' + col, []).filter(function (r) { return String(r.id) === String(id); })[0];
      return Promise.resolve(row || null);
    },
    save: function (col, item) {
      var rows = readJson('col:' + col, []);
      var now = Date.now();
      var copy = Object.assign({}, item);
      var idx = -1;
      if (copy.id !== undefined && copy.id !== null) {
        idx = rows.findIndex(function (r) { return String(r.id) === String(copy.id); });
      }
      if (idx >= 0) {
        copy = Object.assign({}, rows[idx], copy, { updatedAt: now });
        rows[idx] = copy;
      } else {
        copy = Object.assign({ id: uid(), createdAt: now }, copy, { updatedAt: now });
        rows.push(copy);
      }
      writeJson('col:' + col, rows);
      emit(col, idx >= 0 ? 'update' : 'create', copy);
      return Promise.resolve(copy);
    },
    remove: function (col, id) {
      var rows = readJson('col:' + col, []);
      writeJson('col:' + col, rows.filter(function (r) { return String(r.id) !== String(id); }));
      emit(col, 'remove', { id: id });
      return Promise.resolve(true);
    }
  };

  function apiBase() { return ((cfg.api && cfg.api.base) || '').replace(/\/$/, ''); }

  function request(method, url, body) {
    var opts = { method: method, credentials: 'same-origin', headers: { 'Accept': 'application/json' } };
    if (body !== undefined) {
      opts.headers['Content-Type'] = 'application/json';
      opts.body = JSON.stringify(body);
    }
    return fetch(url, opts).then(function (res) {
      if (res.status === 204) return null;
      return res.text().then(function (txt) {
        var data = null;
        try { data = txt ? JSON.parse(txt) : null; } catch (e) { data = txt; }
        if (!res.ok) {
          var err = new Error('HTTP ' + res.status);
          err.status = res.status;
          err.data = data;
          throw err;
        }
        return data;
      });
    });
  }

  function qs(params) {
    var parts = [];
    Object.keys(params || {}).forEach(function (k) {
      if (params[k] !== undefined && params[k] !== null && params[k] !== '') {
        parts.push(encodeURIComponent(k) + '=' + encodeURIComponent(params[k]));
      }
    });
    return parts.length ? '?' + parts.join('&') : '';
  }

  var api = {
    list: function (col, opts) {
      var hook = apiHooks[col] || {};
      if (hook.list) return Promise.resolve(hook.list(opts || {}, request));
      opts = opts || {};
      return request('GET', apiBase() + '/' + col + qs(Object.assign({ limit: opts.limit || 50 }, opts.params))).then(function (data) {
        var rows = Array.isArray(data) ? data : (data && data.items) || [];
        if (hook.fromApi) rows = rows.map(hook.fromApi);
        return rows.filter(function (r) { return matches(r, opts.filter); });
      });
    },
    get: function (col, id) {
      var hook = apiHooks[col] || {};
      if (hook.get) return Promise.resolve(hook.get(id, request));
      return request('GET', apiBase() + '/' + col + '/' + encodeURIComponent(id)).then(function (row) {
        return hook.fromApi && row ? hook.fromApi(row) : row;
      });
    },
    save: function (col, item) {
      var hook = apiHooks[col] || {};
      var body = hook.toApi ? hook.toApi(item) : item;
      var p = hook.save ? Promise.resolve(hook.save(item, request))
        : (item.id !== undefined && item.id !== null
          ? request('PUT', apiBase() + '/' + col + '/' + encodeURIComponent(item.id), body)
          : request('POST', apiBase() + '/' + col, body));
      return p.then(function (saved) {
        var row = saved && typeof saved === 'object' ? (hook.fromApi ? hook.fromApi(saved) : saved) : item;
        emit(col, item.id ? 'update' : 'create', row);
        return row;
      });
    },
    remove: function (col, id) {
      var hook = apiHooks[col] || {};
      var p = hook.remove ? Promise.resolve(hook.remove(id, request))
        : request('DELETE', apiBase() + '/' + col + '/' + encodeURIComponent(id));
      return p.then(function () { emit(col, 'remove', { id: id }); return true; });
    }
  };

  function adapter(col) {
    if (cfg.store === 'api') return api;
    if (apiHooks[col] && apiHooks[col].always) return api;
    return local;
  }

  var roles = cfg.roles || [];

  function currentRole() {
    var saved = readJson('__role', null);
    var found = roles.filter(function (r) { return r.code === saved; })[0];
    return found || roles[0] || null;
  }

  function setRole(code) {
    writeJson('__role', code);
    emit('__role', 'update', currentRole());
  }

  function badge() {
    if (cfg.badge === false || document.getElementById('ezy-demo-badge')) return;
    var css = '#ezy-demo-badge{position:fixed;inset-block-end:12px;inset-inline-end:12px;z-index:2147483000;' +
      'display:flex;gap:8px;align-items:center;flex-wrap:wrap;max-width:calc(100vw - 24px);padding:6px 10px;' +
      'border-radius:999px;background:rgba(17,24,39,.88);color:#fff;font:12px/1.4 system-ui,sans-serif;' +
      'box-shadow:0 4px 16px rgba(0,0,0,.25)}#ezy-demo-badge b{color:#fbbf24}' +
      '#ezy-demo-badge select,#ezy-demo-badge button{font:inherit;border:0;border-radius:999px;padding:2px 8px;' +
      'background:#374151;color:#fff;cursor:pointer}@media print{#ezy-demo-badge{display:none}}';
    var style = document.createElement('style');
    style.textContent = css;
    document.head.appendChild(style);
    var el = document.createElement('div');
    el.id = 'ezy-demo-badge';
    var label = document.createElement('span');
    label.innerHTML = '<b></b> ';
    label.querySelector('b').textContent = t.demo;
    label.appendChild(document.createTextNode(cfg.store === 'api' ? t.api : t.local));
    el.appendChild(label);
    if (roles.length > 1) {
      var sel = document.createElement('select');
      sel.setAttribute('aria-label', t.role);
      roles.forEach(function (r) {
        var o = document.createElement('option');
        o.value = r.code;
        o.textContent = t.role + ': ' + r.name;
        sel.appendChild(o);
      });
      var cur = currentRole();
      if (cur) sel.value = cur.code;
      sel.addEventListener('change', function () { setRole(sel.value); });
      el.appendChild(sel);
    }
    if (cfg.store !== 'api') {
      var btn = document.createElement('button');
      btn.type = 'button';
      btn.textContent = t.reset;
      btn.addEventListener('click', function () {
        if (window.confirm(t.confirmReset)) {
          loadSeed(true);
          location.reload();
        }
      });
      el.appendChild(btn);
    }
    document.body.appendChild(el);
  }

  window.addEventListener('storage', function (e) {
    if (e.key && e.key.indexOf(prefix + 'col:') === 0) {
      emit(e.key.slice((prefix + 'col:').length), 'sync', null);
    }
  });

  if (cfg.store !== 'api') loadSeed(false);

  window.EzyDemo = {
    config: cfg,
    list: function (col, opts) { return adapter(col).list(col, opts); },
    get: function (col, id) { return adapter(col).get(col, id); },
    save: function (col, item) { return adapter(col).save(col, item); },
    remove: function (col, id) { return adapter(col).remove(col, id); },
    onChange: function (fn) { listeners.push(fn); },
    defineApi: function (col, hooks) { apiHooks[col] = hooks || {}; },
    request: request,
    roles: roles,
    currentRole: currentRole,
    setRole: setRole,
    can: function (permission) {
      var r = currentRole();
      return !r || !r.permissions || r.permissions.indexOf(permission) >= 0 || r.permissions.indexOf('*') >= 0;
    },
    uid: uid,
    seed: seedData,
    resetSeed: function () { loadSeed(true); },
    escapeHtml: function (value) {
      return String(value === undefined || value === null ? '' : value)
        .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
        .replace(/"/g, '&quot;').replace(/'/g, '&#39;');
    },
    formatDate: function (ms, withTime) {
      if (!ms) return '';
      var d = new Date(ms);
      var o = withTime ? { dateStyle: 'medium', timeStyle: 'short' } : { dateStyle: 'medium' };
      try { return new Intl.DateTimeFormat(cfg.lang || undefined, o).format(d); } catch (e) { return d.toLocaleString(); }
    },
    formatNumber: function (n, currency) {
      try {
        return new Intl.NumberFormat(cfg.lang || undefined,
          currency ? { style: 'currency', currency: currency, maximumFractionDigits: 0 } : {}).format(n || 0);
      } catch (e) { return String(n); }
    }
  };

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', badge);
  } else {
    badge();
  }
})();
