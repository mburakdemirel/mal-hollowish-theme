// Preview-only: opens a copy of every popup/panel MAL shows on a list page, from the buttons in the top bar.
// Markup and ids mirror MAL's own scripts. #panel=<name> in the URL opens one directly.
(() => {
const $ = (s, r = document) => r.querySelector(s);
const add = (html) => document.body.insertAdjacentHTML('beforeend', html);
let open = null;

// Inline sizes are deliberately too small: on MAL fancybox measures before the theme applies, the theme must not depend on them.
const fancybox = (content, w = 300, h = 39) => {
  const top = scrollY + (innerHeight - h - 60) / 2, left = (innerWidth - w - 60) / 2;
  add(`<div id="fancybox-overlay" data-rk style="display:block;background-color:#666;opacity:.3"></div>
<div id="fancybox-wrap" data-rk style="display:block;width:${w + 20}px;height:${h + 20}px;top:${top}px;left:${left}px"><div id="fancybox-outer">${['n', 'ne', 'e', 'se', 's', 'sw', 'w', 'nw'].map((d) => `<div class="fancy-bg" id="fancy-bg-${d}"></div>`).join('')}<div id="fancybox-inner" style="top:10px;left:10px;width:${w}px;height:${h}px;overflow:auto">${content}</div><a id="fancybox-close" style="display:inline"></a></div></div>`);
};
const ask = (q, yes, no) => fancybox(`<div style="width: 300px;font-family: verdana, arial; font-size: 11px; text-align: center;">${q}<div style="margin-top: 5px;"><input type="button" id="fancybox-confirm-yes-button" value="${yes}">&nbsp;&nbsp;<input type="button" id="fancybox-confirm-no-button" value="${no}"></div></div>`);

const modal = (subtitle, body) => {
  add(`<div class="mal-modal show" data-rk><div class="mal-modal-dialog"><div class="mal-modal-content"><div class="mal-modal-header"><div class="row row1"><div class="title">Dae Jang Geum: Jang Geum's Dream</div><div class="subtitle">${subtitle}</div></div></div><div class="mal-modal-body">${body}</div><button type="button" class="btn-close" aria-label="Close"><i class="fa-solid fa-times"></i></button></div></div></div><div class="mal-modal-backdrop show" data-rk></div>`);
};
const VOTES = [[5, 'Loved it!'], [4, 'Liked it'], [3, 'It was OK'], [2, 'Disliked it'], [1, 'Hated it']];
const vote = ([n, t], cls = '') => `<li><a href="#" class="modal-vote-score-link ${cls}" rel="${n}"><i class="fa-solid fa-star fa-fw"></i><span class="mr8">${n}</span>${t}</a></li>`;
const list = (li) => `<ul class="modal-vote-score">${li}</ul>`;
const foot = (l, r) => `<div class="modal-vote-score-footer"><div class="left">${l}</div><div class="right">${r}</div></div>`;
const DONT = '<a href="#">Don\'t ask for this series</a>', RESULTS = '<a href="#">View results</a>';
const label = (t, c) => `<div class="modal-vote-score-label">${t}&nbsp;${c ? `<small class="caution">${c}</small>` : ''}</div>`;
const EP = label('What did you think of this episode?', '(English text only; no manga spoilers.)');
const reply = (v) => modal('Episode 1 Discussion', EP + list(vote(v, 'voted')) + `<div class="modal-vote-reply"><textarea id="messageTextVoteDialog" class="textarea" placeholder="Write your thoughts..."></textarea><div class="modal-vote-reply-buttons mal-btn-toolbar"><button class="mal-btn primary" type="button">Reply</button></div></div>` + foot('', RESULTS));

const select = (...o) => `<select>${o.map((x) => `<option>${x}</option>`).join('')}</select>`;
const widget = (cls, name, body) => `<div class="filter-widget ${cls}"><span class="widget-header">${name}</span> ${body}</div>`;
const sort = (n, name) => `<div class="sort-widget ${n}"><span class="widget-header">${name}</span> ${select('Title', 'Score', 'Type')}<input type="radio" name="${n}" id="rk-${n}-a" checked><label for="rk-${n}-a">Asc</label> <input type="radio" name="${n}" id="rk-${n}-d"><label for="rk-${n}-d">Desc</label></div>`;
const filters = () => add(`<div id="advanced-options" class="anime" data-rk style="display:block;top:${scrollY + 24}px"><a id="fancybox-close" href="#" style="display:block"></a><div class="filter"><h2 class="advanced-options-header">Filter <span class="description">Apply one or more filters to all titles on the list.</span></h2>${widget('title', 'Title', '<input type="text">')}${widget('airing-status', 'Status', select('All', 'Airing', 'Finished Airing'))}${widget('producer', 'Producer', select('All'))}${widget('aired-season', 'Season', `<select class="year"><option>2026</option></select><select class="season"><option>Fall</option></select>`)}</div><div class="sort"><h2 class="advanced-options-header">Sort <span class="description">Choose one or two columns to be sorted.</span></h2>${sort('first', 'Primary')}${sort('second', 'Secondary')}</div><div class="advanced-options-button"><a href="#" class="btn-apply">Apply</a> <a href="#" class="btn-clear">Clear</a></div></div>`);
const share = () => fancybox(`<div class="js-sns-post-block"><style>.inputButton {border-style: solid;border-width: 1px;background-color: #4165ba;color: #FFFFFF;font-size: 11px;padding: 1px 3px;} .box-shadow {box-shadow: 0px 0px 0px 1px #1d439b, 0px 0px 0px 10px #e1e7f5;}</style><div style="display:block;margin:12px;padding:12px;width:450px;" class="box-shadow"><form><div style="font-size:12px;text-align:left;">Would you like to share your progress update to <b>X</b>?</div><div style="font-size:12px; padding-top:12px; text-align:left;"><span style="display:inline-block; font-size:12px; margin-right:4px;">Comment for X:</span><br><textarea id="js-twitter-message" style="font-size:12px; width: 440px; height: 48px;">Watched 3 of 12 episodes</textarea><div style="padding:8px;text-align:center;"><input type="button" value="Yes" class="inputButton js-sns-fancybox-yes" style="margin-right:18px;"><input type="button" value="No" class="inputButton js-sns-fancybox-no"></div><div style="font-size:12px; text-align: center;"><input type="checkbox" id="js-sns-save-check"><label for="js-sns-save-check">Always apply above setting to this series and never ask again.</label></div></div></form></div></div>`, 498, 60);

const PANELS = {
  completed: ['Bitti mi?', () => ask('Do you want to set this entry as completed?', 'Set as Completed', 'Do not set as Completed')],
  watching: ['İzleniyora al', () => ask('Move entry to watching?', 'Set as Watching', 'Do not Move')],
  rewatch: ['Tekrar izleme bitti', () => ask('Do you want to set this show as finished rewatching?', 'Yes, I am done Rewatching', 'Not Finished Rewatching')],
  episode: ['Bölüm puanı', () => modal('Episode 1 Discussion', EP + list(VOTES.map((v) => vote(v)).join('')) + foot(DONT, RESULTS))],
  chapter: ['Manga bölümü puanı', () => modal('Chapter 1 Discussion', label('What did you think of this chapter?', '(English text only.)') + list(VOTES.map((v) => vote(v)).join('')) + foot(DONT, RESULTS))],
  reply: ['Puan sonrası yorum', () => reply(VOTES[1])],
  discuss: ['Tartışma aç', () => modal('Episode 1 Discussion', label('No one has created this discussion topic yet.') + list('<li><a href="#" class="js-score-vote">Create and discuss!</a></li>') + foot(DONT, ''))],
  error: ['Oy hatası', () => modal('Episode 1 Discussion', '<div class="error">Failed to vote on this topic.</div>')],
  share: ["X'te paylaş", share],
  edit: ['Düzenleme penceresi', () => fancybox('<iframe id="fancybox-frame" title="edit" srcdoc="<body style=\'font:14px sans-serif;padding:24px\'>MAL loads its own edit form here. A list theme cannot style inside this frame.</body>"></iframe>', Math.min(980, innerWidth - 100), Math.round(innerHeight * 0.6))],
  filters: ['Filtreler', filters],
};

function close() {
  document.querySelectorAll('[data-rk]').forEach((n) => n.remove());
  open = null;
  history.replaceState(null, '', location.pathname + location.search);
}
function show(name) {
  close();
  PANELS[name][1]();
  open = name;
  history.replaceState(null, '', '#panel=' + name);
}

$('#rk-panels').innerHTML = Object.entries(PANELS).map(([k, [t]]) => `<button type="button" class="rk-chip" data-panel="${k}">${t}</button>`).join('') + '<button type="button" class="rk-chip rk-chip-dark" id="rk-dark" aria-pressed="false">MAL koyu modu</button>';
$('#rk-panels').addEventListener('click', (e) => {
  const b = e.target.closest('[data-panel]');
  if (b) show(b.dataset.panel);
});
$('#rk-dark').addEventListener('click', (e) => {
  const on = document.documentElement.classList.toggle('dark-mode');
  e.currentTarget.setAttribute('aria-pressed', String(on));
});
// the popups behave: buttons and backdrop close, a vote moves on to the reply step
document.addEventListener('click', (e) => {
  const t = e.target;
  if (!open || t.closest('.rk-band')) return;
  const v = t.closest('.modal-vote-score-link:not(.voted)');
  const link = t.closest('[data-rk] a');
  if (link) e.preventDefault();
  if (v) {
    const n = VOTES.find(([s]) => String(s) === v.rel);
    close();
    open = 'reply';
    return reply(n);
  }
  if (t.closest('#fancybox-close, .btn-close, #fancybox-confirm-yes-button, #fancybox-confirm-no-button, .inputButton, #fancybox-overlay, .advanced-options-button a, .modal-vote-score-footer .left a, .mal-btn') || t.matches('.mal-modal')) close();
});
document.addEventListener('keydown', (e) => { if (e.key === 'Escape' && open) close(); });
const btn = $('#advanced-options-button');
if (btn) btn.addEventListener('click', () => show('filters'));
const start = () => {
  const m = location.hash.match(/^#panel=(\w+)/);
  if (m && Object.hasOwn(PANELS, m[1])) show(m[1]);
};
addEventListener('hashchange', start);
start();
})();
