/* Ajudante injetado na página só durante a gravação do vídeo (não faz parte do portal). */
(() => {
  const PRESET = window.__REC_PRESET || {};
  try {
    const ids = ['course','questoes','flash','material','desempenho','lesson','quiz','quizRun','cursos','live','podcast','certs','agenda','notifs','perfil','financeiro','ajuda','salvos','produto','evento','quizResult'];
    localStorage.setItem('gt-tour-done', '1');
    ids.forEach((i) => localStorage.setItem('gt-tour-' + i, '1'));
    localStorage.setItem('gt-theme', PRESET.theme || 'dark');
    ['gt-feed', 'gt-feed-seen', 'gt-feed-v', 'gt-notes', 'gt-quiz-hist', 'gt-dl', 'gt-watched'].forEach((k) => localStorage.removeItem(k));
    sessionStorage.clear();
  } catch (e) {}

  const css = `
    html{scroll-behavior:auto !important}
    .demo-btn{display:none !important}
    ${PRESET.showTourBtn ? '' : '.tour-btn{display:none !important}'}
    ${PRESET.hidePush ? '.push{display:none !important}' : ''}
    *{cursor:none !important}
    #rec-cursor{position:fixed;left:0;top:0;width:26px;height:26px;z-index:2147483647;pointer-events:none;transform:translate(-200px,-200px);filter:drop-shadow(0 2px 3px rgba(0,0,0,.45))}
    #rec-cursor.touch{width:46px;height:46px}
    .rec-ripple{position:fixed;z-index:2147483646;pointer-events:none;width:14px;height:14px;margin:-7px 0 0 -7px;border-radius:50%;background:rgba(255,255,255,.55);box-shadow:0 0 0 2px rgba(245,22,39,.55);animation:recrip .55s ease-out forwards}
    @keyframes recrip{to{transform:scale(4.2);opacity:0}}`;
  const addCss = () => { const st = document.createElement('style'); st.textContent = css; document.head.appendChild(st); };
  if (document.head) addCss(); else document.addEventListener('DOMContentLoaded', addCss);

  const R = {};
  const SLOW = PRESET.slow || 1; R.SLOW = SLOW;
  let cx = PRESET.cx ?? 900, cy = PRESET.cy ?? 600, cur;
  const ensureCursor = () => {
    if (cur && document.body.contains(cur)) return cur;
    cur = document.createElement('div'); cur.id = 'rec-cursor';
    if (PRESET.touch) { cur.className = 'touch'; cur.innerHTML = '<svg viewBox="0 0 46 46" width="46" height="46"><circle cx="23" cy="23" r="17" fill="rgba(255,255,255,.35)" stroke="rgba(255,255,255,.9)" stroke-width="2"/></svg>'; }
    else cur.innerHTML = '<svg viewBox="0 0 26 26" width="26" height="26"><path d="M5 2.5v19.2l4.9-4.6 3.2 7.1 3.3-1.5-3.2-7h6.8z" fill="#111" stroke="#fff" stroke-width="1.6" stroke-linejoin="round"/></svg>';
    document.body.appendChild(cur); place(); return cur;
  };
  const place = () => { if (!cur) return; const o = PRESET.touch ? 23 : 4; cur.style.transform = `translate(${cx - o}px, ${cy - o}px)`; };
  R.wait = (ms) => new Promise((r) => setTimeout(r, ms * SLOW));
  const ease = (t) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);
  R.el = (q, text, root = document) => {
    if (q instanceof Element) return q;
    const list = [...root.querySelectorAll(q)].filter((e) => { const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0; });
    if (text == null) return list[0];
    const t = text.toLowerCase();
    return list.find((e) => (e.textContent || '').trim().toLowerCase() === t) || list.find((e) => (e.textContent || '').toLowerCase().includes(t) || (e.getAttribute('aria-label') || '').toLowerCase().includes(t));
  };
  R.moveXY = async (x, y, ms = 750) => {
    ensureCursor(); ms *= SLOW; const x0 = cx, y0 = cy; const bend = (Math.random() - 0.5) * 80; const t0 = performance.now();
    await new Promise((res) => { const step = () => { const n = performance.now(); const k = Math.min(1, (n - t0) / ms), e = ease(k); cx = x0 + (x - x0) * e + Math.sin(Math.PI * e) * bend * 0.3; cy = y0 + (y - y0) * e + Math.sin(Math.PI * e) * bend * 0.15; place(); k < 1 ? requestAnimationFrame(step) : res(); }; requestAnimationFrame(step); });
  };
  R.move = async (q, text, ms = 750, dx = 0, dy = 0) => {
    const e = R.el(q, text); if (!e) { console.warn('REC: não achei', q, text); return null; }
    const r = e.getBoundingClientRect();
    if (r.top < 70 || r.bottom > innerHeight - 40) { await R.scrollBy(r.top - innerHeight * 0.4, 700); }
    const r2 = e.getBoundingClientRect();
    await R.moveXY(r2.left + r2.width / 2 + dx, r2.top + Math.min(r2.height / 2, 28) + dy, ms); return e;
  };
  R.ripple = () => { const d = document.createElement('div'); d.className = 'rec-ripple'; d.style.left = cx + 'px'; d.style.top = cy + 'px'; document.body.appendChild(d); setTimeout(() => d.remove(), 700); };
  R.click = async (q, text, ms = 750, opts = {}) => {
    const e = await R.move(q, text, ms, opts.dx || 0, opts.dy || 0); if (!e) return null;
    await R.wait(opts.pre ?? 140);
    if (cur) { cur.style.transition = 'transform .08s'; }
    R.ripple();
    const target = document.elementFromPoint(cx, cy);
    const clickEl = target && e.contains(target) ? target : e;
    clickEl.dispatchEvent(new MouseEvent('mousedown', { bubbles: true, clientX: cx, clientY: cy }));
    clickEl.dispatchEvent(new MouseEvent('mouseup', { bubbles: true, clientX: cx, clientY: cy }));
    clickEl.dispatchEvent(new MouseEvent('click', { bubbles: true, cancelable: true, clientX: cx, clientY: cy, view: window }));
    if (cur) cur.style.transition = '';
    await R.wait(opts.post ?? 380); return e;
  };
  R.type = async (q, text, cps = 14) => {
    const e = R.el(q); if (!e) return; e.focus();
    const proto = e.tagName === 'TEXTAREA' ? HTMLTextAreaElement.prototype : HTMLInputElement.prototype;
    const set = Object.getOwnPropertyDescriptor(proto, 'value').set;
    for (const ch of text) { set.call(e, e.value + ch); e.dispatchEvent(new Event('input', { bubbles: true })); await R.wait(1000 / cps * (0.6 + Math.random() * 0.8)); }
  };
  R.key = (q, key) => { const e = R.el(q) || document.activeElement; e.dispatchEvent(new KeyboardEvent('keydown', { key, bubbles: true })); };
  R.scrollTo = async (y, ms = 1200) => {
    ms *= SLOW;
    const y0 = scrollY, t0 = performance.now();
    await new Promise((res) => { const step = () => { const n = performance.now(); const k = Math.min(1, (n - t0) / ms); window.scrollTo(0, y0 + (y - y0) * ease(k)); k < 1 ? requestAnimationFrame(step) : res(); }; requestAnimationFrame(step); });
  };
  R.scrollBy = (dy, ms = 1200) => R.scrollTo(Math.max(0, scrollY + dy), ms);
  R.scrollToEl = async (q, text, offset = 110, ms = 1200) => { const e = R.el(q, text); if (!e) return; await R.scrollTo(scrollY + e.getBoundingClientRect().top - offset, ms); };
  R.railTo = async (q, x, ms = 1000) => { ms *= SLOW; const e = R.el(q); if (!e) return; const x0 = e.scrollLeft, t0 = performance.now(); e.style.scrollSnapType = 'none'; await new Promise((res) => { const step = () => { const n = performance.now(); const k = Math.min(1, (n - t0) / ms); e.scrollLeft = x0 + (x - x0) * ease(k); k < 1 ? requestAnimationFrame(step) : res(); }; requestAnimationFrame(step); }); };
  R.cursor = ensureCursor;
  window.REC = R;
  document.addEventListener('DOMContentLoaded', () => ensureCursor());
})();
