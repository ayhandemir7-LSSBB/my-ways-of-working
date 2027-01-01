/* The building blocks of every screen. How they look: ui.css. When to use which: docs/design.md.
   Gradio supplies `element` and `server`. The screens never calculate: they ask Python with send() and show the answer. */
const app = element.querySelector('#app');
const $ = (selector, root = app) => root.querySelector(selector);
const $$ = (selector, root = app) => [...root.querySelectorAll(selector)];
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
const wait = ms => new Promise(done => setTimeout(done, ms));
const safe = text => String(text ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);

// one element from a piece of html
function make(html) {
  const box = document.createElement('template');
  box.innerHTML = html.trim();
  return box.content.firstElementChild;
}

// ask Python. A problem comes back as an error with a text that a person understands
async function send(action, data = {}) {
  let note;
  const slow = setTimeout(() => note = notice('One moment. After a pause the server needs up to a minute to wake up.', 0), 4000);
  try {
    const answer = await server.command({ action, ...data });
    if (!answer) throw new Error('No answer. Check the internet and try again.');
    if (answer.error) throw new Error(answer.error);
    return answer;
  } finally { clearTimeout(slow); note?.remove(); }
}

// ---------- buttons ----------
// kind: '' (line), 'main' (one per screen), 'quiet'
function button(text, kind, run) {
  const box = make(`<button type="button" class="button ${kind}"><em></em><span>${safe(text)}</span></button>`);
  box.onclick = () => run(box);
  return box;
}
// run something that can fail. The button waits, and a problem is shown in words
async function attempt(box, work, wrong = text => text && notice(text)) {
  if (box.getAttribute('aria-busy') === 'true') return;
  box.setAttribute('aria-busy', true);
  wrong('');
  try { await work(); } catch (problem) { wrong(problem.message); } finally { box.removeAttribute('aria-busy'); }
}
// the button itself shows how far it is: progress(box, 5, k => loadPart(k), 'Up to date')
async function progress(box, count, step, doneText) {
  if (box.getAttribute('aria-busy') === 'true') return;
  const text = $('span', box), fill = $('em', box), before = text.textContent;
  await attempt(box, async () => {
    for (let k = 1; k <= count; k++) {
      await step(k);
      text.textContent = `${k} of ${count}`;
      fill.style.transform = `scaleX(${k / count})`;
    }
    text.textContent = doneText;
    await wait(1200);
  });
  fill.style.transform = 'scaleX(0)';
  text.textContent = before;
}
// for deleting and everything that cannot be taken back. Letting go early changes nothing
function hold(text, done) {
  const box = make(`<button type="button" class="hold"><span>${safe(text)}</span><em aria-hidden="true">${safe(text)}</em></button>`), words = [$('span', box), $('em', box)];
  let timer;
  const start = event => {
    // a key that stays down repeats itself. One hold is one action
    if (timer || event.repeat || box.matches('.done') || (event.type === 'keydown' && !['Enter', ' '].includes(event.key))) return;
    event.preventDefault();
    box.classList.add('on');
    timer = setTimeout(async () => {
      timer = null;
      box.classList.replace('on', 'done');
      try { await done(box); } finally { box.classList.remove('done'); } // it did not work? Then hold again
    }, 900);
  };
  const stop = () => {
    if (!timer) return;
    clearTimeout(timer);
    timer = null;
    box.classList.remove('on');
    words.forEach(w => w.textContent = 'Keep holding');
    setTimeout(() => { if (!box.classList.contains('done')) words.forEach(w => w.textContent = text); }, 1100);
  };
  for (const type of ['pointerdown', 'keydown']) box.addEventListener(type, start);
  for (const type of ['pointerup', 'pointerleave', 'pointercancel', 'keyup', 'blur']) box.addEventListener(type, stop);
  box.addEventListener('contextmenu', event => event.preventDefault());
  return box;
}

// ---------- one choice out of a few: the pill glides to it. Also the tabs of the app ----------
function pills(box, items, pick, start = 0, icons = []) {
  const isNav = box.matches('nav');
  box.classList.add('pills');
  box.innerHTML = '<i></i>' + items.map((text, k) => `<button type="button">${icons[k] ? icon(icons[k], 22) : ''}<span>${safe(text)}</span></button>`).join('');
  const pill = box.firstChild, buttons = $$('button', box);
  let now = start;
  const put = k => {
    now = k;
    buttons.forEach((b, j) => isNav ? (j === k ? b.setAttribute('aria-current', 'page') : b.removeAttribute('aria-current')) : b.setAttribute('aria-pressed', j === k));
    const { offsetWidth, offsetHeight, offsetLeft, offsetTop } = buttons[k];
    Object.assign(pill.style, { width: offsetWidth + 'px', height: offsetHeight + 'px', transform: `translate(${offsetLeft}px,${offsetTop}px)` });
    if (box.scrollWidth > box.clientWidth) box.scrollTo({ left: offsetLeft - box.clientWidth / 2 + offsetWidth / 2, behavior: calm ? 'auto' : 'smooth' });
  };
  buttons.forEach((b, k) => b.onclick = () => { put(k); pick(k); });
  new ResizeObserver(() => { pill.style.transition = 'none'; put(now); requestAnimationFrame(() => pill.style.transition = ''); }).observe(box);
  return { put };
}

// ---------- switch: the knob is squashed while it travels ----------
function toggle(text, on, change) {
  const box = make(`<button type="button" class="switch" role="switch" aria-checked="${on}"><span>${safe(text)}</span><i><b></b></i></button>`);
  box.onclick = () => {
    on = !on;
    box.setAttribute('aria-checked', on);
    if (!calm) $('b', box).animate([{ scale: '1 1' }, { scale: '1.5 .74', offset: .4 }, { scale: '.9 1.08', offset: .75 }, { scale: '1 1' }], { duration: 340, easing: 'ease-out' });
    change(on);
  };
  return box;
}

// ---------- search: a round button that opens into a field ----------
function search(label, find) {
  const box = make(`<form class="search" role="search"><button type="button" class="round" aria-label="${safe(label)}" aria-expanded="false">${icon('search')}</button><input type="search" aria-label="${safe(label)}" placeholder="${safe(label)}" tabindex="-1" enterkeyhint="search" autocomplete="off"></form>`);
  const input = $('input', box), opener = $('button', box);
  const open = on => { box.classList.toggle('open', on); opener.setAttribute('aria-expanded', on); input.tabIndex = on ? 0 : -1; if (on) input.focus(); };
  opener.onclick = () => box.classList.contains('open') && !input.value ? open(false) : open(true);
  input.oninput = () => find(input.value);
  input.onkeydown = event => { if (event.key === 'Escape') { input.value = ''; find(''); open(false); opener.focus(); } };
  box.onsubmit = event => { event.preventDefault(); input.blur(); };
  return box;
}

// ---------- menu: grows out of the button that opened it. items: [['Change', run], ['Delete', run, 'bad']] ----------
function menu(opener, items) {
  const old = $('.menu.open');
  if (old) return old.close();
  const box = make('<div class="menu" role="menu"></div>'), a = app.getBoundingClientRect(), b = opener.getBoundingClientRect();
  const close = back => {
    document.removeEventListener('pointerdown', outside, true);
    app.removeEventListener('keydown', keys);
    box.classList.remove('open');
    setTimeout(() => box.remove(), calm ? 0 : 140);
    if (back) opener.focus();
  };
  const outside = event => { if (!box.contains(event.target) && !opener.contains(event.target)) close(); };
  const keys = event => {
    const all = $$('button', box), k = all.indexOf(document.activeElement);
    if (event.key === 'Escape') close(true);
    else if (event.key === 'ArrowDown') all[(k + 1) % all.length].focus();
    else if (event.key === 'ArrowUp') all[(k - 1 + all.length) % all.length].focus();
    else return;
    event.preventDefault();
  };
  for (const [text, run, tone = ''] of items) {
    const item = make(`<button type="button" role="menuitem" class="${tone}">${safe(text)}</button>`);
    item.onclick = () => { if (!box.matches('.open')) return; close(); run(); }; // it needs a moment to go away, and a double tap must not run twice
    box.append(item);
  }
  app.append(box);
  // open towards the side with more room, inside the screen
  const up = b.bottom - a.top > a.height * .58, left = Math.min(Math.max(b.right - a.left - box.offsetWidth, 12), a.width - box.offsetWidth - 12);
  box.style.left = left + 'px';
  box.style[up ? 'bottom' : 'top'] = (up ? a.bottom - b.top : b.bottom - a.top) + 6 + 'px';
  box.style.transformOrigin = `${b.left - a.left + b.width / 2 - left}px ${up ? '100%' : '0'}`;
  box.close = close;
  document.addEventListener('pointerdown', outside, true);
  app.addEventListener('keydown', keys);
  box.offsetWidth;
  box.classList.add('open');
  $('button', box).focus({ preventScroll: true });
}

// ---------- sheet: a form that comes up from the bottom, on a laptop in the middle ----------
function sheet(title, fill) {
  $('.notice')?.remove(); // an old message must not cover the form
  const from = document.activeElement, shade = make('<div class="shade"></div>'), behind = $$('.screen, .nav');
  const box = make(`<form class="sheet" role="dialog" aria-modal="true" aria-label="${safe(title)}" tabindex="-1" novalidate><header><h2>${safe(title)}</h2><button type="button" class="button quiet"><span>Close</span></button></header><div class="body"></div><p class="wrong" role="alert"></p></form>`);
  const close = () => {
    box.inert = true; // the form needs a moment to go away, and a second tap must not save twice
    shade.classList.remove('open');
    box.classList.remove('open');
    app.removeEventListener('keydown', escape);
    behind.forEach(n => n.inert = false);
    setTimeout(() => { shade.remove(); box.remove(); }, calm ? 0 : 260);
    if (from?.isConnected) from.focus({ preventScroll: true });
  };
  const escape = event => { if (event.key === 'Escape' && !$('.menu.open')) close(); };
  const wrong = text => {
    const line = $('.wrong', box);
    line.textContent = text || '';
    if (text) line.scrollIntoView({ block: 'nearest' }); // with the keyboard of the phone open nobody would see it
  };
  shade.onclick = $('header button', box).onclick = close;
  box.onsubmit = event => event.preventDefault();
  behind.forEach(n => n.inert = true);
  app.append(shade, box);
  app.addEventListener('keydown', escape);
  fill($('.body', box), { close, wrong, box });
  box.focus({ preventScroll: true });
  box.offsetWidth;
  shade.classList.add('open');
  box.classList.add('open');
}

// ---------- notice: a short message above the tabs. With 0 it stays until someone removes it ----------
function notice(text, time = 4500) {
  $('.notice')?.remove();
  const box = make('<p class="notice" role="status"></p>');
  box.textContent = text;
  app.append(box);
  if (time) setTimeout(() => box.remove(), time);
  return box;
}

// ---------- waiting: grey shapes keep the place while the real things are on their way ----------
const waiting = (rows = 4) => `<div class="waiting" role="status" aria-label="Loading">${'<i></i>'.repeat(rows)}</div>`;

/* ---------- a job that takes a while: named steps instead of a bare spinner ----------
   list: [['Reading the posting', 2], ['Comparing it with the CV', 4]]  text and usual seconds, at most seven steps.
   The last step waits for the result. When the result comes early, the rest is ticked off quickly, so nobody sees an unfinished list. */
async function steps(box, title, list, work, small = false) {
  const view = make(`<section class="steps ${small ? 'small' : ''}" role="status" lang="en"><h2>${safe(title)}</h2><p class="help"></p><div class="bar"><i></i></div><ul>${list.map(([text]) => `<li>${safe(text)}</li>`).join('')}</ul></section>`);
  const rows = $$('li', view), total = list.reduce((sum, [, seconds]) => sum + seconds, 0);
  let k = 0, ready = false, timer;
  const show = () => {
    rows.forEach((row, j) => row.className = j < k ? 'ok' : j === k ? 'now' : '');
    $('.help', view).textContent = k < list.length ? `Step ${k + 1} of ${list.length}: ${list[k][0]}. Usually ${total} seconds.` : 'Done';
    $('.bar i', view).style.transform = `scaleX(${k / list.length})`;
  };
  const next = () => { if (k < list.length - 1 && !ready) { k++; show(); timer = setTimeout(next, list[k][1] * 1000); } };
  box.replaceChildren(view);
  show();
  timer = setTimeout(next, list[0][1] * 1000);
  try {
    const result = await work();
    ready = true;
    clearTimeout(timer);
    while (k < list.length) { k++; show(); await wait(calm ? 0 : 130); }
    await wait(calm ? 0 : 250);
    return result;
  } catch (problem) {
    clearTimeout(timer);
    rows[k].className = 'stop';
    $('.help', view).textContent = problem.message;
    throw problem;
  }
}

// how to use this screen: about four short steps, the key word in bold, and one tip. On a laptop it stands beside the fields
const guide = (lines, tip) => make(`<section class="card guide"><h2>How to use</h2><ol>${lines.map(line => `<li>${line}</li>`).join('')}</ol><p class="help">${tip}</p></section>`);
// a closed panel for things that only some people need, such as examples
function panel(title, ...things) {
  const box = make(`<details class="card"><summary>${safe(title)}</summary><div class="stack"></div></details>`);
  $('.stack', box).append(...things);
  return box;
}

// change a list and let every line glide from its old to its new place. Each line needs a data-key
function glide(box, change) {
  const lines = () => [...box.children], key = n => n.dataset.key || n, old = new Map(lines().map(n => [key(n), n.getBoundingClientRect().top]));
  change();
  if (calm) return;
  for (const n of lines()) {
    const top = n.getBoundingClientRect().top, was = old.get(key(n));
    if (was === undefined) n.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 220 });
    else if (Math.abs(was - top) > 1) n.animate([{ transform: `translateY(${was - top}px)` }, { transform: 'none' }], { duration: 300, easing: 'cubic-bezier(.22,.8,.25,1)' });
  }
}

// the keyboard of a phone covers the lower half of the screen. Forms and notices move up by its height
const lift = () => app.style.setProperty('--keyboard', Math.max(0, innerHeight - visualViewport.height - visualViewport.offsetTop) + 'px');
for (const type of ['resize', 'scroll']) window.visualViewport?.addEventListener(type, lift);

// small things this device remembers, such as the last view. In a private window it just forgets them
const keep = {
  get(name) { try { return localStorage.getItem(name); } catch { return null; } },
  set(name, value) { try { localStorage.setItem(name, value); } catch { /* not allowed here */ } },
};

/* ---------- the screens of the app ----------
   screens({ Ideas: ['list', ideasScreen], ... }): name, icon and a function that fills the screen. Each one loads when it is opened first */
function screens(all) {
  const names = Object.keys(all), opened = new Set();
  app.innerHTML = names.map(n => `<section class="screen" data-screen="${safe(n)}" aria-label="${safe(n)}" hidden></section>`).join('') + '<nav class="nav" aria-label="Screens"></nav>';
  const go = async k => {
    const view = $$('.screen')[k];
    $$('.screen').forEach(n => n.hidden = n !== view);
    $('.notice')?.remove();
    if (opened.has(k)) return;
    opened.add(k);
    view.innerHTML = waiting();
    try { await all[names[k]][1](view); } catch (problem) {
      opened.delete(k);
      view.innerHTML = `<div class="empty"><h2>This screen could not be loaded</h2><p class="wrong">${safe(problem.message)}</p></div>`;
      $('.empty', view).append(button('Try again', '', () => go(k)));
    }
  };
  pills($('.nav'), names, go, 0, names.map(n => all[n][0]));
  go(0);
}
