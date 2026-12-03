// Pogue Digital Solutions site script.
// Mobile navigation drawer, subscribe-box sizing, and cookie-free click counts.
(function () {
  // ---- Mobile nav ----
  var toggle = document.querySelector('.nav-toggle');
  var drawer = document.querySelector('.nav-drawer');
  if (toggle && drawer) {
    var setOpen = function (open) {
      toggle.setAttribute('aria-expanded', open ? 'true' : 'false');
      drawer.classList.toggle('open', open);
      document.body.classList.toggle('nav-locked', open);
    };
    toggle.addEventListener('click', function () {
      setOpen(toggle.getAttribute('aria-expanded') !== 'true');
    });
    drawer.querySelectorAll('a').forEach(function (a) {
      a.addEventListener('click', function () { setOpen(false); });
    });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape') setOpen(false);
    });
    window.addEventListener('resize', function () {
      if (window.innerWidth > 1080) setOpen(false);
    });
  }

  // ---- Subscribe box: size each framed signup card to its content ----
  document.querySelectorAll('iframe.sub-frame').forEach(function (f) {
    var fit = function () {
      try {
        var root = f.contentDocument && f.contentDocument.querySelector('.sub-root');
        if (root && root.offsetHeight) f.style.height = root.offsetHeight + 'px';
      } catch (e) {}
    };
    f.addEventListener('load', function () {
      fit();
      try { new ResizeObserver(fit).observe(f.contentDocument.querySelector('.sub-root')); } catch (e) {}
    });
    fit();
  });
})();

// Read & Print: remember where the reader was, so Back (button or browser arrow) returns to the same spot.
(function () {
  var key = 'pds-scroll:' + location.pathname;
  document.querySelectorAll('.print-link').forEach(function (a) {
    a.addEventListener('click', function () {
      try { sessionStorage.setItem(key, String(window.scrollY)); } catch (e) {}
    });
  });
  function restore() {
    var y = null;
    try { y = sessionStorage.getItem(key); sessionStorage.removeItem(key); } catch (e) {}
    if (y === null) return;
    var nav = (performance.getEntriesByType && performance.getEntriesByType('navigation')[0]) || {};
    if (nav.type && nav.type !== 'back_forward') return;
    window.scrollTo(0, parseInt(y, 10) || 0);
  }
  window.addEventListener('pageshow', function (e) { if (!e.persisted) restore(); });
})();

// Amazon link clicks: count which book or product was clicked, on which page. Cookie-free.
// Sends only the page path, the product ID (ASIN), and the tracking ID in the link. Report: /clicks-admin
(function () {
  if (!navigator.sendBeacon) return;
  function record(e) {
    var a = e.target && e.target.closest ? e.target.closest('a[href]') : null;
    if (!a) return;
    var url;
    try { url = new URL(a.href); } catch (err) { return; }
    var host = url.hostname.replace(/^www\./, ''), item = null;
    if (host === 'amazon.com' || host === 'smile.amazon.com') {
      var m = url.pathname.match(/\/(?:dp|gp\/product|gp\/aw\/d)\/([A-Z0-9]{10})/i);
      if (m) item = m[1].toUpperCase();
    } else if (host === 'amzn.to' || host === 'link.amazon') {
      var code = url.pathname.replace(/^\/+|\/+$/g, '');
      if (/^[A-Za-z0-9]{4,16}$/.test(code)) item = host + '/' + code;
    }
    if (!item) return;
    var body = JSON.stringify({ page: location.pathname, item: item, tag: url.searchParams.get('tag') || '' });
    try { navigator.sendBeacon('/api/click', new Blob([body], { type: 'text/plain' })); } catch (err) {}
  }
  document.addEventListener('click', record, true);
  document.addEventListener('auxclick', function (e) { if (e.button === 1) record(e); }, true);
})();

// Free offers and tagged links: cookie-free counts. Report: /clicks-admin
//   1. A visit that arrives through a tagged link (utm_source / utm_medium) is counted by tag and
//      landing page, then the tag is removed from the address bar.
//   2. A click on a link to an offer or next step (Quick Check, assessments, blog signup, contact,
//      strategy call) is counted by page and by where the link sits (top, body, end, nav, footer).
//   3. A signup form being sent is counted against the page and link that led to it.
// To connect a form to the page that led to it, the tab keeps a short note in sessionStorage
// (page, link position, arrival tag). It is not a cookie and is gone when the tab closes.
// Sends only the page path, the offer name, the position, and the tag. Nothing about the visitor.
(function () {
  if (!navigator.sendBeacon) return;
  var SRC = 'pds-src', FROM = 'pds-from';
  function get(k) { try { return sessionStorage.getItem(k) || ''; } catch (e) { return ''; } }
  function set(k, v) { try { sessionStorage.setItem(k, v); } catch (e) {} }
  function send(data) {
    try { navigator.sendBeacon('/api/event', new Blob([JSON.stringify(data)], { type: 'text/plain' })); } catch (e) {}
  }
  function word(s) { return String(s || '').toLowerCase().replace(/[^a-z0-9._-]/g, '').replace(/^[._-]+/, '').slice(0, 40); }
  var framed = window.top !== window.self;

  // ---- 1. Tagged arrival ----
  if (!framed) {
    try {
      var q = new URLSearchParams(location.search), source = word(q.get('utm_source'));
      if (source) {
        var medium = word(q.get('utm_medium'));
        send({ type: 'arrive', page: location.pathname, source: source, medium: medium, content: word(q.get('utm_content')) });
        set(SRC, source + (medium ? '/' + medium : ''));
        ['utm_source', 'utm_medium', 'utm_campaign', 'utm_content', 'utm_term'].forEach(function (k) { q.delete(k); });
        var rest = q.toString();
        history.replaceState(history.state, '', location.pathname + (rest ? '?' + rest : '') + location.hash);
      }
    } catch (e) {}
  }

  // ---- 2. Offer clicks ----
  function offerOf(a) {
    if (a.dataset.offer) return a.dataset.offer;
    var url;
    try { url = new URL(a.href); } catch (e) { return ''; }
    if (/(^|\.)calendly\.com$/.test(url.hostname)) return 'strategy-call';
    if (url.origin !== location.origin) return '';
    var p = url.pathname.replace(/\.html$/, '').replace(/\/+$/, '');
    if (p === location.pathname.replace(/\.html$/, '').replace(/\/+$/, '')) return '';  // already on that page
    if (p === '/brand-voice-quick-check') return 'quick-check';
    if (p === '/assessments') return 'assessments';
    if (p === '/subscribe') return 'subscribe';
    if (p === '/contact') return 'contact';
    return '';
  }
  function posOf(a) {
    if (a.dataset.pos) return a.dataset.pos;
    if (a.closest('.site-header, .nav-drawer')) return 'nav';
    if (a.closest('.site-footer')) return 'footer';
    if (a.closest('.article-body')) return 'body';
    return document.body.classList.contains('post-page') ? 'end' : 'page';
  }
  function onClick(e) {
    var a = e.target && e.target.closest ? e.target.closest('a[href]') : null;
    if (!a || framed) return;
    var offer = offerOf(a);
    if (!offer) return;
    var pos = posOf(a);
    send({ type: 'offer', kind: 'click', page: location.pathname, offer: offer, pos: pos, src: get(SRC) });
    set(FROM, JSON.stringify({ page: location.pathname, pos: pos }));
  }
  document.addEventListener('click', onClick, true);
  document.addEventListener('auxclick', function (e) { if (e.button === 1) onClick(e); }, true);

  // ---- 3. Signup forms sent (ClickFunnels runs the forms; this only counts that one was sent) ----
  document.addEventListener('submit', function (e) {
    var f = e.target;
    if (!f || !f.matches) return;
    var offer = f.matches('.sub-form') ? 'subscribe' : f.matches('.qc-form') ? 'quick-check' : '';
    if (!offer) return;
    var page = '', pos = '';
    if (offer === 'subscribe' && framed) {
      // The signup box framed on a blog page: credit that page.
      try { page = window.top.location.pathname; pos = 'box'; } catch (err) {}
    }
    if (!page) {
      var from = {};
      try { from = JSON.parse(get(FROM) || '{}') || {}; } catch (err) {}
      page = from.page || location.pathname;
      pos = from.page ? (from.pos || 'direct') : 'direct';
    }
    send({ type: 'offer', kind: 'signup', page: page, offer: offer, pos: pos, src: get(SRC) });
  }, true);
})();
