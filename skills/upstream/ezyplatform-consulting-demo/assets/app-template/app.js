(function () {
  'use strict';
  var D = window.EzyDemo;
  var esc = D.escapeHtml;
  var lang = D.config.lang || 'vi';
  var RTL_LANGS = ['ar', 'he', 'fa', 'ur'];
  document.documentElement.lang = lang;
  document.documentElement.dir = RTL_LANGS.indexOf(lang) >= 0 ? 'rtl' : 'ltr';

  var MESSAGES = {
    vi: {
      brand: 'Công ty Demo', dashboard: 'Tổng quan', requests: 'Đề xuất mua sắm', add: 'Tạo đề xuất', search: 'Tìm kiếm...',
      all: 'Tất cả', code: 'Mã', title: 'Nội dung', requester: 'Người đề xuất', department: 'Phòng ban', amount: 'Số tiền',
      status: 'Trạng thái', created_at: 'Ngày tạo', save: 'Lưu', cancel: 'Huỷ', approve: 'Duyệt', reject: 'Từ chối',
      back: 'Quay lại', history: 'Lịch sử', empty: 'Chưa có dữ liệu', required: 'Bắt buộc', saved: 'Đã lưu',
      not_found: 'Không tìm thấy', total: 'Tổng số', pending_total: 'Đang chờ duyệt', approved_amount: 'Tổng tiền đã duyệt',
      status_PENDING: 'Chờ duyệt', status_APPROVED: 'Đã duyệt', status_REJECTED: 'Từ chối',
      action_CREATED: 'Tạo mới', action_APPROVED: 'Đã duyệt', action_REJECTED: 'Đã từ chối'
    },
    en: {
      brand: 'Demo Company', dashboard: 'Dashboard', requests: 'Purchase requests', add: 'New request', search: 'Search...',
      all: 'All', code: 'Code', title: 'Title', requester: 'Requester', department: 'Department', amount: 'Amount',
      status: 'Status', created_at: 'Created', save: 'Save', cancel: 'Cancel', approve: 'Approve', reject: 'Reject',
      back: 'Back', history: 'History', empty: 'No data yet', required: 'Required', saved: 'Saved',
      not_found: 'Not found', total: 'Total', pending_total: 'Waiting for approval', approved_amount: 'Approved amount',
      status_PENDING: 'Pending', status_APPROVED: 'Approved', status_REJECTED: 'Rejected',
      action_CREATED: 'Created', action_APPROVED: 'Approved', action_REJECTED: 'Rejected'
    }
  };
  var M = MESSAGES[lang] || MESSAGES.en;
  function msg(k) { return M[k] || k; }

  var CURRENCY = 'VND';
  var STATUS_CLASS = { PENDING: 'warn', APPROVED: 'ok', REJECTED: 'bad' };

  var NAV = [
    { path: 'dashboard', label: 'dashboard' },
    { path: 'requests', label: 'requests' }
  ];

  var view = document.getElementById('view');

  function toast(text) {
    var el = document.getElementById('toast');
    el.textContent = text;
    el.classList.add('show');
    clearTimeout(toast.timer);
    toast.timer = setTimeout(function () { el.classList.remove('show'); }, 2200);
  }

  function statusBadge(status) {
    return '<span class="badge ' + (STATUS_CLASS[status] || '') + '">' + esc(msg('status_' + status)) + '</span>';
  }

  function renderNav() {
    var current = (location.hash.replace(/^#\/?/, '').split('/')[0]) || NAV[0].path;
    document.getElementById('nav').innerHTML = NAV.map(function (n) {
      return '<a href="#/' + n.path + '"' + (n.path === current ? ' class="active"' : '') + '>' + esc(msg(n.label)) + '</a>';
    }).join('');
    document.querySelectorAll('[data-text]').forEach(function (el) { el.textContent = msg(el.getAttribute('data-text')); });
    var role = D.currentRole();
    document.getElementById('who').textContent = role ? role.name : '';
    document.title = msg('brand');
  }

  var ROUTES = {
    dashboard: function () {
      return D.list('requests').then(function (rows) {
        var pending = rows.filter(function (r) { return r.status === 'PENDING'; }).length;
        var approved = rows.filter(function (r) { return r.status === 'APPROVED'; })
          .reduce(function (s, r) { return s + (Number(r.amount) || 0); }, 0);
        view.innerHTML = '<div class="page-head"><h1>' + esc(msg('dashboard')) + '</h1></div>' +
          '<div class="stats">' +
          stat(msg('total'), String(rows.length)) +
          stat(msg('pending_total'), String(pending)) +
          stat(msg('approved_amount'), D.formatNumber(approved, CURRENCY)) +
          '</div>';
      });
    },
    requests: function (id) {
      return id ? requestDetails(id) : requestList();
    }
  };

  function stat(label, value) {
    return '<div class="card stat"><div class="label">' + esc(label) + '</div><div class="value">' + esc(value) + '</div></div>';
  }

  var listState = { keyword: '', status: '' };

  function requestList() {
    return D.list('requests', { sort: '-createdAt' }).then(function (rows) {
      var kw = listState.keyword.trim().toLowerCase();
      var shown = rows.filter(function (r) {
        return (!listState.status || r.status === listState.status) &&
          (!kw || [r.code, r.title, r.requester, r.department].join(' ').toLowerCase().indexOf(kw) >= 0);
      });
      view.innerHTML = '<div class="page-head"><h1>' + esc(msg('requests')) + '</h1><div class="actions">' +
        (D.can('request.create') ? '<button class="btn primary" type="button" data-action="add-request">' + esc(msg('add')) + '</button>' : '') +
        '</div></div>' +
        '<div class="toolbar"><input type="search" id="kw" placeholder="' + esc(msg('search')) + '" value="' + esc(listState.keyword) + '">' +
        '<select id="st"><option value="">' + esc(msg('all')) + '</option>' +
        ['PENDING', 'APPROVED', 'REJECTED'].map(function (s) {
          return '<option value="' + s + '"' + (s === listState.status ? ' selected' : '') + '>' + esc(msg('status_' + s)) + '</option>';
        }).join('') + '</select></div>' +
        '<div class="card table-wrap" style="padding:0">' + (shown.length ? '<table><thead><tr>' +
        ['code', 'title', 'requester', 'amount', 'status', 'created_at'].map(function (k) { return '<th>' + esc(msg(k)) + '</th>'; }).join('') +
        '</tr></thead><tbody>' + shown.map(function (r) {
          return '<tr class="clickable" data-href="#/requests/' + esc(String(r.id)) + '"><td>' + esc(r.code) + '</td><td>' + esc(r.title) +
            '</td><td>' + esc(r.requester) + '</td><td>' + esc(D.formatNumber(r.amount, CURRENCY)) + '</td><td>' + statusBadge(r.status) +
            '</td><td>' + esc(D.formatDate(r.createdAt)) + '</td></tr>';
        }).join('') + '</tbody></table>' : '<div class="empty">' + esc(msg('empty')) + '</div>') + '</div>';
      var kwEl = document.getElementById('kw');
      kwEl.addEventListener('input', function () {
        listState.keyword = kwEl.value;
        var pos = kwEl.selectionStart;
        requestList().then(function () {
          var again = document.getElementById('kw');
          again.focus();
          again.setSelectionRange(pos, pos);
        });
      });
      document.getElementById('st').addEventListener('change', function (e) { listState.status = e.target.value; requestList(); });
    });
  }

  function requestDetails(id) {
    return D.get('requests', id).then(function (r) {
      if (!r) {
        view.innerHTML = '<div class="empty">' + esc(msg('not_found')) + '</div>';
        return;
      }
      var canDecide = r.status === 'PENDING' && D.can('request.approve');
      view.innerHTML = '<div class="page-head"><a class="btn" href="#/requests">' + esc(msg('back')) + '</a><h1>' + esc(r.code) +
        '</h1>' + statusBadge(r.status) + '<div class="actions">' +
        (canDecide ? '<button class="btn primary" type="button" data-action="decide" data-id="' + esc(String(r.id)) +
          '" data-status="APPROVED">' + esc(msg('approve')) + '</button><button class="btn danger" type="button" data-action="decide" data-id="' +
          esc(String(r.id)) + '" data-status="REJECTED">' + esc(msg('reject')) + '</button>' : '') +
        '</div></div><div class="card"><dl class="details">' +
        [['title', r.title], ['requester', r.requester], ['department', r.department],
          ['amount', D.formatNumber(r.amount, CURRENCY)], ['created_at', D.formatDate(r.createdAt, true)]].map(function (p) {
          return '<dt>' + esc(msg(p[0])) + '</dt><dd>' + esc(p[1]) + '</dd>';
        }).join('') + '</dl></div><h2>' + esc(msg('history')) + '</h2><ul class="timeline card">' +
        (r.history || []).map(function (h) {
          return '<li><b>' + esc(msg('action_' + h.action)) + '</b> - ' + esc(h.by) + ' - ' + esc(D.formatDate(h.at, true)) + '</li>';
        }).join('') + '</ul>';
    });
  }

  var FORM_FIELDS = [
    { name: 'title', type: 'text', required: true },
    { name: 'department', type: 'text', required: true },
    { name: 'amount', type: 'number', required: true }
  ];

  function openForm(title, fields, onSubmit) {
    var modal = document.getElementById('modal');
    var form = document.getElementById('modal-form');
    document.getElementById('modal-title').textContent = title;
    form.innerHTML = fields.map(function (f) {
      var input = f.type === 'textarea'
        ? '<textarea name="' + f.name + '"></textarea>'
        : '<input name="' + f.name + '" type="' + f.type + '"' + (f.type === 'number' ? ' min="0" step="any"' : '') + '>';
      return '<label>' + esc(msg(f.name)) + input + '<span class="error" data-error="' + f.name + '"></span></label>';
    }).join('') + '<div class="form-actions"><button class="btn" type="button" data-action="close-modal">' + esc(msg('cancel')) +
      '</button><button class="btn primary" type="submit">' + esc(msg('save')) + '</button></div>';
    form.onsubmit = function (e) {
      e.preventDefault();
      var data = {};
      var ok = true;
      fields.forEach(function (f) {
        var v = form.elements[f.name].value.trim();
        form.querySelector('[data-error="' + f.name + '"]').textContent = '';
        if (f.required && !v) {
          form.querySelector('[data-error="' + f.name + '"]').textContent = msg('required');
          ok = false;
        }
        data[f.name] = f.type === 'number' ? Number(v) : v;
      });
      if (!ok) return;
      var btn = form.querySelector('[type=submit]');
      btn.disabled = true;
      Promise.resolve(onSubmit(data)).then(function () {
        modal.hidden = true;
        toast(msg('saved'));
      }).finally(function () { btn.disabled = false; });
    };
    modal.hidden = false;
    form.elements[fields[0].name].focus();
  }

  function addRequest() {
    openForm(msg('add'), FORM_FIELDS, function (data) {
      var role = D.currentRole();
      var who = role ? role.name : '';
      return D.list('requests').then(function (rows) {
        var now = Date.now();
        return D.save('requests', Object.assign(data, {
          code: 'REQ-' + String(rows.length + 1).padStart(3, '0'), requester: who, status: 'PENDING', createdAt: now,
          history: [{ at: now, by: who, action: 'CREATED' }]
        }));
      }).then(route);
    });
  }

  function decide(id, status) {
    return D.get('requests', id).then(function (r) {
      var role = D.currentRole();
      var history = (r.history || []).concat([{ at: Date.now(), by: role ? role.name : '', action: status }]);
      return D.save('requests', Object.assign({}, r, { status: status, history: history }));
    }).then(function () { toast(msg('saved')); route(); });
  }

  document.addEventListener('click', function (e) {
    var el = e.target.closest('[data-action], tr[data-href]');
    if (!el) return;
    if (el.matches('tr[data-href]')) { location.hash = el.getAttribute('data-href'); return; }
    var action = el.getAttribute('data-action');
    if (action === 'toggle-nav') document.querySelector('.shell').classList.toggle('nav-open');
    if (action === 'close-modal') document.getElementById('modal').hidden = true;
    if (action === 'add-request') addRequest();
    if (action === 'decide') decide(el.getAttribute('data-id'), el.getAttribute('data-status'));
  });
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape') document.getElementById('modal').hidden = true;
  });

  function route() {
    var parts = location.hash.replace(/^#\/?/, '').split('/');
    var page = ROUTES[parts[0]] ? parts[0] : NAV[0].path;
    document.querySelector('.shell').classList.remove('nav-open');
    renderNav();
    return Promise.resolve(ROUTES[page](parts[1] ? decodeURIComponent(parts[1]) : null)).catch(function (err) {
      console.error(err);
      view.innerHTML = '<div class="empty">' + esc(err.message || String(err)) + '</div>';
    });
  }

  D.onChange(function (e) { if (e.collection === '__role' || e.action === 'sync') route(); });
  window.addEventListener('hashchange', route);
  route();
})();
