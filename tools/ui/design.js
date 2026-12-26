/* Design check on the rendered pages (APP_MAKER/design/README.md), run inside the real app by tools/ui_test.py through
   tools/live/drive.mjs, at desktop (1280) and phone (390) width. It measures what a source scan can't:
   - ban:  a tiny uppercase label right above a heading (eyebrow/kicker), gradient text
   - fail: content still invisible after the page settled, sideways scroll on the page
   - warn: text under 11px (12px for running text), lines over ~85 characters, body text touching the screen edge,
           tight line-height on paragraphs, touch targets under 24px on phone, transition: all, a heading sitting closer
           to the block above than to its own content
   - note: fonts that are on every generated site, touch targets under 44px on phone
   Bans and fails make the run fail; warnings are listed for the facelift to fix (or explain).
   The master copy is APP_MAKER/design/design.js; apps copy it into tools/ui/. Add the app's pages to PUBLIC/MEMBER.
   Resolves to {ok, log}. Keep log lines ASCII (the Windows console). */
(async function () {
  const PUBLIC = ['#landing', '#auth/signup', '#join', '#join/CAKE42', '#tasks', '#plan', '#themes', '#school'];
  // member pages: memberPages() below (they need ids)

  // PhotoHunt: pages with ids in the address are made through the app's own server calls (window.phCall, startup.py)
  const phCall = async (n, ...a) => JSON.parse(await window.phCall(n, JSON.stringify(a)));
  async function playPages() {  // a visitor's game in the Try-me Hunt: the Go screen, then the hunt itself
    const j = await phCall('join_hunt', 'CAKE42', 'Page Tester', 'star', 'pink');
    return j.token;
  }
  async function bingoPage(cells) {  // photo bingo (BINGO9) with a finished row: snapped with the (fake) camera
    const qa = (s) => Array.from(document.querySelectorAll(s));
    const shown = (e) => e && e.getBoundingClientRect().width > 0;
    const b = (await phCall('join_hunt', 'BINGO9', 'Little Sam', 'heart', 'pink')).token;
    await phCall('go', b);
    window.UI_READY = false; location.hash = '#play/' + b;
    await until(() => window.UI_READY && qa('.pt.bingo').length === 9, 'bingo card', 40000);
    const todo = cells || [0, 1, 2];
    for (let n = 0; n < todo.length; n++) {
      qa('.pt.bingo')[todo[n]].click();
      (await until(() => qa('.anvil-modal button').find((x) => shown(x) && /I found it/.test(x.textContent)), 'bingo find dialog')).click();
      await until(() => { const v = document.querySelector('.anvil-modal .ph-cam video'); return v && v.videoWidth > 0; }, 'camera', 20000);
      document.querySelector('.anvil-modal .anvil-role-ph-shutter button').click();
      await until(() => !qa('.anvil-modal').some((m) => shown(m) && m.querySelector('.fn')) && qa('.pt.bingo.is-found').length === n + 1, 'bingo stamp', 30000);
    }
    await sleep(1800);  // the BINGO! banner has gone
    return b;
  }
  async function memberPages() {
    const hq = await phCall('get_hq');
    const demo = (hq.examples.find((h) => h.birthday_name === 'Mia') || hq.examples[0]).id;
    const mine = (await phCall('create_hunt', { title: 'Check hunt for Maximilian-Alexander-Geburtstagskuchen', kind: 'mix', birthday_name: 'Maximilian', birthday_age: 7, time_limit: 10 })).hunt;
    await phCall('add_library_tasks', mine.id, ['m01', 'f01', 'k02']);
    await phCall('start_hunt', mine.id);
    const kid = (await phCall('add_kid', 'Mimi', 'heart', 'pink')).kid;
    await phCall('kid_join', kid.token, mine.code);
    const e = encodeURIComponent;
    return ['#home', '#family', '#tasks', '#hunt/' + e(demo), '#album/' + e(demo), '#hunt/' + e(mine.id), '#live/' + e(mine.id), '#kid/' + kid.token, '#profile', '#print/' + e(demo), '#book/' + e(demo)];
  }
  const OVERUSED = ['inter', 'roboto', 'plus jakarta sans', 'geist', 'space grotesk', 'fraunces'];
  const phone = window.innerWidth < 600;
  const log = [], bad = [];
  let warns = 0;
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
  async function until(fn, what, ms) {
    const end = Date.now() + (ms || 30000);
    while (Date.now() < end) { try { const v = fn(); if (v) return v; } catch (e) {} await sleep(150); }
    throw new Error('timed out waiting for: ' + what);
  }
  const $ = (s) => document.querySelector(s), $$ = (s) => Array.from(document.querySelectorAll(s));
  const ascii = (s) => String(s).normalize('NFD').replace(/[^\x20-\x7e]/g, '').replace(/\s+/g, ' ').trim();
  const cs = (e) => getComputedStyle(e);
  function shown(e) {
    const r = e.getBoundingClientRect();
    if (r.width < 1 || r.height < 1) return false;
    for (let n = e; n && n !== document.body; n = n.parentElement) {
      const s = cs(n);
      if (s.display === 'none' || s.visibility === 'hidden' || +s.opacity === 0) return false;
      if (n.inert || n.getAttribute('aria-hidden') === 'true') return false;
    }
    return true;
  }
  function name(e) {
    const c = (e.className && typeof e.className === 'string') ? '.' + e.className.trim().split(/\s+/).slice(0, 2).join('.') : '';
    return e.tagName.toLowerCase() + c + ' "' + ascii(e.textContent).slice(0, 30) + '"';
  }
  function ownText(e) { return Array.from(e.childNodes).filter((n) => n.nodeType === 3).map((n) => n.textContent).join('').trim(); }
  function type(input, value) {
    input.focus(); input.value = value;
    input.dispatchEvent(new Event('input', { bubbles: true })); input.dispatchEvent(new Event('change', { bubbles: true }));
  }
  async function page(hash, ready) {
    if (location.hash !== hash) window.UI_READY = false;
    location.hash = hash;
    await until(() => window.UI_READY && location.hash === hash && (!ready || ready()), hash, 60000);
    await sleep(1400);  // entrances finish
  }
  function report(level, where, what, items) {
    if (!items.length) return;
    const line = level.toUpperCase().padEnd(4) + ' ' + where + ' ' + what + ' (' + items.length + 'x): ' + items.slice(0, 3).join(' | ');
    log.push(line.slice(0, 400));
    if (level === 'ban' || level === 'fail') bad.push(where + ' ' + what); else if (level === 'warn') warns++;
  }

  function scan(where) {
    const texts = $$('body *').filter((e) => ownText(e).length > 1 && !/^(SCRIPT|STYLE|NOSCRIPT|OPTION|SVG|TEXT|TSPAN|TITLE|CODE|PRE|KBD|SUP|SUB)$/i.test(e.tagName));
    const vis = texts.filter(shown);
    // content hidden at rest (failed reveal)
    const hidden = texts.filter((e) => !shown(e) && e.getBoundingClientRect().width > 0 && +cs(e).opacity === 0 && !e.closest('[aria-hidden=true],[inert],.anvil-spinner,#loadingSpinner'));
    const share = hidden.reduce((n, e) => n + ownText(e).length, 0) / Math.max(1, vis.reduce((n, e) => n + ownText(e).length, 0));
    if (share > 0.25) report('fail', where, 'text still invisible after load', hidden.slice(0, 3).map(name));
    // sideways scroll
    const over = document.documentElement.scrollWidth - window.innerWidth;
    if (over > 1) {
      const wide = $$('body *').filter((e) => shown(e) && e.getBoundingClientRect().right > window.innerWidth + 1).slice(-3);
      report('fail', where, 'page scrolls sideways by ' + over + 'px', wide.map(name));
    }
    const tiny = [], measure = [], edge = [], leading = [], kicker = [], gradient = [], small = [], smallish = [], all = [], fonts = new Set();
    for (const e of vis) {
      const s = cs(e), fs = parseFloat(s.fontSize), txt = ownText(e);
      const running = /^(P|LI|DD|BLOCKQUOTE|FIGCAPTION|TD)$/.test(e.tagName) && txt.length > 60;
      if (fs < 11 || (running && fs < 12)) if (!e.closest('.lk-root,#lk-root,footer,.ui-footer,[class*=legal]') || fs < 10) tiny.push(name(e) + ' ' + fs + 'px');
      if (running) {
        const r = e.getBoundingClientRect(), lh = parseFloat(s.lineHeight) || fs * 1.2;
        if (r.width / (fs * 0.5) > 92 && r.height > lh * 1.8) measure.push(name(e) + ' ~' + Math.round(r.width / (fs * 0.5)) + 'ch');
        if (r.left < (phone ? 12 : 16) || window.innerWidth - r.right < (phone ? 12 : 16)) edge.push(name(e));
        if (lh / fs < 1.3 && r.height > lh * 1.8) leading.push(name(e) + ' ' + (lh / fs).toFixed(2));
      }
      if (s.backgroundClip === 'text' || s.webkitBackgroundClip === 'text' || (s.webkitTextFillColor === 'rgba(0, 0, 0, 0)' && /gradient/.test(s.backgroundImage))) gradient.push(name(e));
      fonts.add(s.fontFamily.split(',')[0].replace(/["']/g, '').trim().toLowerCase());
    }
    // kicker / eyebrow: small, tracked, uppercase line directly above a heading
    for (const h of $$('h1, h2, h3, [role=heading]').filter(shown)) {
      const prev = h.previousElementSibling;
      if (!prev || !shown(prev)) continue;
      const ps = cs(prev), hs = cs(h);
      const t = ascii(prev.textContent);
      if (t && t.length < 48 && parseFloat(ps.fontSize) < parseFloat(hs.fontSize) * 0.6 &&
          (ps.textTransform === 'uppercase' || (t === t.toUpperCase() && /[A-Z]/.test(t))) && parseFloat(ps.letterSpacing || 0) > parseFloat(ps.fontSize) * 0.04)
        kicker.push(name(prev) + ' above "' + ascii(h.textContent).slice(0, 30) + '"');
    }
    // touch targets on phone
    if (phone) {
      for (const e of $$('button, a[href], input:not([type=hidden]), select, textarea, [role=button], [role=tab], [role=link]').filter(shown)) {
        if (e.closest('p, li p, .lk-root, #lk-root') && e.tagName === 'A') continue;  // inline links in text are exempt
        if (cs(e).display === 'inline' && e.parentElement && ownText(e.parentElement).length > 20) continue;  // WCAG 2.5.8 inline exception: a word inside a sentence
        const r = e.getBoundingClientRect();
        const lab = e.closest('label');
        const lr = lab ? lab.getBoundingClientRect() : r;
        const w = Math.round(Math.max(r.width, lr.width)), h = Math.round(Math.max(r.height, lr.height));
        if (w < 24 || h < 24) small.push(name(e) + ' ' + Math.round(w) + 'x' + Math.round(h));
        else if (w < 44 || h < 44) smallish.push(name(e) + ' ' + Math.round(w) + 'x' + Math.round(h));
      }
    }
    // transition: all
    for (const e of $$('body *').filter(shown)) {
      const s = cs(e);
      if (/(^|,\s*)all\b/.test(s.transitionProperty) && s.transitionDuration.split(',').some((d) => parseFloat(d) > 0)) all.push(name(e));
      if (all.length > 5) break;
    }
    // heading rhythm: more space above a heading than below it
    let tight = 0, total = 0;
    const tightEx = [];
    for (const h of $$('h2, h3').filter(shown)) {
      const prev = h.previousElementSibling, next = h.nextElementSibling;
      if (!prev || !next || !shown(prev) || !shown(next)) continue;
      const r = h.getBoundingClientRect(), above = r.top - prev.getBoundingClientRect().bottom, below = next.getBoundingClientRect().top - r.bottom;
      if (above < 0 || below < 0 || above > 400) continue;
      total++;
      if (above <= below) { tight++; tightEx.push('"' + ascii(h.textContent).slice(0, 26) + '" ' + Math.round(above) + '/' + Math.round(below) + 'px'); }
    }
    report('ban', where, 'eyebrow/kicker label above a heading', kicker);
    report('ban', where, 'gradient text', gradient);
    report('warn', where, 'text too small', tiny);
    report('warn', where, 'lines too long (aim 45-75 characters)', measure);
    report('warn', where, 'running text touches the screen edge', edge);
    report('warn', where, 'tight line-height on running text', leading);
    report('warn', where, 'touch targets under 24px', small);
    report('warn', where, 'transition: all', all);
    if (total >= 2 && tight / total > 0.5) report('warn', where, 'headings closer to the block above than to their content (above/below)', tightEx);
    report('note', where, 'touch targets under 44px', smallish);
    const over_ = Array.from(fonts).filter((f) => OVERUSED.includes(f));
    if (over_.length) report('note', where, 'fonts on every generated site', over_);
    if (!log.some((l) => l.includes(' ' + where + ' '))) log.push('ok   ' + where);
  }

  try {
    const w = phone ? 'phone' : 'desktop';
    for (const h of PUBLIC) { await page(h); scan(h + ' ' + w); }
    const tok = await playPages();
    await page('#play/' + tok); scan('#play (go) ' + w);
    await phCall('go', tok);
    await page('#landing');
    await page('#play/' + tok); await until(() => $$('.pt').length === 5, 'tiles'); scan('#play (hunt) ' + w);
    const btok = await bingoPage();
    await page('#play/' + btok); await until(() => $$('.pt.bingo.in-line').length === 3, 'bingo card'); await sleep(1800); scan('#play (bingo) ' + w);
    await page('#auth/signup', () => $$('.au-card input').length >= 3);
    const inputs = $$('.au-card input[type=text], .au-card input[type=email], .au-card input[type=password]');
    type(inputs[0], 'Design Tester'); type(inputs[1], 'design' + Date.now() + '@example.com'); type(inputs[2], 'Hb-' + Math.random().toString(36).slice(2) + '-Kq7');
    const box = $('.au-card input[type=checkbox]'); if (box && !box.checked) box.click();
    $$('.anvil-role-btn-block button').find((b) => /Create account/.test(b.textContent)).click();
    await until(() => location.hash === '#home' && window.UI_READY, 'signed in', 30000);
    for (const h of await memberPages()) { await page(h); scan(h.split('/')[0] + ' ' + w); }
    log.push((bad.length ? 'PROBLEMS: ' + bad.join(' | ') : 'PASSED') + ' (' + warns + ' warnings to fix or explain)');
    return { ok: !bad.length, log: log };
  } catch (e) {
    log.push(String(e && e.message || e));
    return { ok: false, log: log };
  }
})();
