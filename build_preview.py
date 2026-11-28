"""Builds preview/index.html: a static copy of MAL's modern-list markup with MAL's base list CSS and hollowish.css.

Usage: python3 build_preview.py <items.json> <covers dir>
items.json: list entries (from myanimelist.net/animelist/<user>/load.json), covers: <anime_id>.jpg files.
"""

import html
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).parent
OUT = ROOT / "preview"

items = json.loads(Path(sys.argv[1]).read_text())
covers = Path(sys.argv[2])
base_css = (ROOT / "vendor" / "mal-base-list.css").read_text()
popups_css = (ROOT / "vendor" / "mal-popups.css").read_text()
panels_js = (ROOT / "preview_panels.js").read_text()
theme_css = (ROOT / "hollowish.css").read_text()
assert "</textarea" not in theme_css and "</style" not in theme_css

(OUT / "covers").mkdir(parents=True, exist_ok=True)
for x in items:
    shutil.copy(covers / f"{x['anime_id']}.jpg", OUT / "covers" / f"{x['anime_id']}.jpg")
    x["anime_image_path"] = f"covers/{x['anime_id']}.jpg"

page = f"""<title>Hollowish — MAL teması</title>
<style id="mal-base">{base_css}{popups_css}</style>
<style id="hollowish">{theme_css}</style>
<style>
/* Preview-only parts (the install band); the theme never touches rk- classes */
.rk-band {{ position: relative; z-index: 5; background: #fff8ec; color: #17122b; font: 500 14px/1.55 "Nunito", system-ui, sans-serif; border-bottom: 3px solid #17122b; }}
.rk-band-in {{ display: grid; grid-template-columns: minmax(0, 1.2fr) minmax(0, 1fr); gap: 20px 36px; width: min(1200px, calc(100% - 48px)); margin: 0 auto; padding-block: 22px; }}
.rk-band h1 {{ margin: 0 0 6px; font: 700 24px/1.2 "Fredoka", system-ui, sans-serif; text-wrap: balance; }}
.rk-band p {{ margin: 0; color: #474a56; max-width: 62ch; }}
.rk-band ol {{ margin: 0; padding-left: 1.2em; display: grid; gap: 4px; color: #2a2d37; }}
.rk-band code {{ font: 12px ui-monospace, monospace; background: rgba(25,27,34,.08); padding: 1px 5px; border-radius: 3px; }}
.rk-actions {{ display: flex; flex-wrap: wrap; gap: 10px; align-items: center; margin-top: 14px; }}
.rk-btn {{ appearance: none; border: 0; border: 3px solid #17122b; border-radius: 999px; padding: 8px 18px; font: 600 14px "Fredoka", system-ui, sans-serif; background: #ff8fb1; color: #17122b; box-shadow: 0 4px 0 #17122b; cursor: pointer; }}
.rk-btn:focus-visible {{ outline: 2px solid #191b22; outline-offset: 2px; }}
.rk-note {{ font-size: 12px; color: #5d606c; }}
.rk-css {{ position: absolute; left: -9999px; width: 1px; height: 1px; }}
.rk-legend {{ display: flex; flex-wrap: wrap; gap: 6px 16px; margin-top: 12px; font-size: 12px; color: #474a56; }}
.rk-legend span {{ display: inline-flex; align-items: center; gap: 6px; }}
.rk-legend i {{ display: inline-block; width: 12px; height: 12px; border: 2px solid #17122b; border-radius: 50%; }}
.rk-panels {{ grid-column: 1 / -1; display: flex; flex-wrap: wrap; align-items: center; gap: 8px; padding-top: 14px; border-top: 2px dashed #d8ccb8; }}
.rk-panels b {{ font: 600 15px "Fredoka", system-ui, sans-serif; margin-right: 6px; }}
#rk-panels {{ display: contents; }}
.rk-chip {{ border: 2px solid #17122b; border-radius: 999px; padding: 4px 13px; background: #fff; color: #17122b; font: 600 13px "Fredoka", system-ui, sans-serif; cursor: pointer; }}
.rk-chip:hover {{ background: #ffd84a; }}
.rk-chip-dark[aria-pressed="true"] {{ background: #17122b; color: #fff8ec; }}
.rk-chip:focus-visible {{ outline: 2px solid #191b22; outline-offset: 2px; }}
.fa-star::before {{ content: "★"; font-style: normal; }} .fa-star {{ font-style: normal; margin-right: 4px; }}
@media (max-width: 760px) {{ .rk-band-in {{ grid-template-columns: 1fr; }} }}
</style>

<section class="rk-band" aria-label="Kurulum">
  <div class="rk-band-in">
    <div>
      <h1>Hollowish — MAL listen için tema</h1>
      <p>Aşağıdaki liste senin MyAnimeList kaydından 60 başlıkla kuruldu; MAL'ın kendi liste yapısı ve varsayılan CSS'i üzerinde çalışıyor. Her kart bir çıkartma: gölgesinin rengi durumunu söyler, sol üstteki baloncuk sırayı, sağ üstteki yıldız çıkartma puanı.</p>
      <div class="rk-legend" aria-label="Durum renkleri">
        <span><i style="background:#5ec8ff"></i>İzleniyor</span>
        <span><i style="background:#7ee08a"></i>Bitti</span>
        <span><i style="background:#ffc94a"></i>Beklemede</span>
        <span><i style="background:#ff6b8b"></i>Bırakıldı</span>
        <span><i style="background:#b9a7ff"></i>Planlandı</span>
      </div>
      <div class="rk-actions">
        <button type="button" class="rk-btn" id="rk-copy">CSS'i kopyala</button>
        <button type="button" class="rk-btn" id="rk-low" style="background:#a7ad9c" aria-pressed="false">Puan örnekleri (1–8)</button>
        <span class="rk-note" id="rk-copied" role="status"></span>
      </div>
    </div>
    <ol>
      <li>MAL'da <code>Profile → Edit Profile → List Style</code> sayfasını aç (liste "Modern" tasarımda olmalı).</li>
      <li>Custom CSS kutusundakini sil, kopyaladığını yapıştır, kaydet.</li>
      <li>Liste sütunlarında <b>Image</b> açık kalsın (kapaklar oradan geliyor; şu an açık).</li>
    </ol>
    <div class="rk-panels"><b>Panelleri dene</b><div id="rk-panels"></div></div>
  </div>
  <textarea class="rk-css" id="rk-css" readonly aria-label="Tema CSS'i">{html.escape(theme_css)}</textarea>
</section>

<div class="header">
  <div class="header-menu other">
    <div class="btn-menu">Viewing <a class="username" href="https://myanimelist.net/profile/UluLGM">UluLGM</a>'s <a href="#" id="header-menu-button">Anime List</a></div>
  </div>
  <a href="https://myanimelist.net/" class="header-title">MyAnimeList.net</a>
</div>
<div id="list-container" class="list-container">
  <div class="cover-block"></div>
  <div id="status-menu" class="status-menu-container">
    <div class="status-menu">
      <a href="#all" data-s="7" class="status-button all_anime on">All Anime</a><a href="#watching" data-s="1" class="status-button watching">Currently Watching</a><a href="#completed" data-s="2" class="status-button completed">Completed</a><a href="#onhold" data-s="3" class="status-button onhold">On Hold</a><a href="#dropped" data-s="4" class="status-button dropped">Dropped</a><a href="#plan" data-s="6" class="status-button plantowatch">Plan to Watch</a>
      <div class="search-container"><div id="search-box"><input type="text" id="rk-search" aria-label="Search" placeholder="Ara"></div></div>
    </div>
  </div>
  <div class="list-block">
    <div class="list-unit all_anime" id="unit">
      <div class="list-status-title">
        <span class="text" id="unit-text">ALL ANIME</span>
        <span class="stats"><a href="#" id="show-stats-button">Stats</a><a href="#" id="advanced-options-button">Filters</a></span>
      </div>
      <div class="list-stats" id="stats" style="display:none">TV: 213, OVA: 35, Movies: 95, <span title="Specials">Spcl.</span>: 32, Eps: 4362, Days: 74.23, Mean Score: <span class="score-label score-7">7.3</span>, Score <span title="Deviation">Dev.</span>: -0.63</div>
      <table class="list-table" id="table">
        <tbody><tr class="list-table-header"><th class="header-title status"></th><th class="header-title number">#</th><th class="header-title image">Image</th><th class="header-title title">Anime Title</th><th class="header-title score">Score</th><th class="header-title type">Type</th><th class="header-title progress">Progress</th><th class="header-title tags">Tags</th></tr></tbody>
      </table>
    </div>
  </div>
</div>
<footer><div id="footer-block"><div id="copyright">MyAnimeList.net is a property of MyAnimeList Co., Ltd. Önizleme: Hollowish teması.</div></div></footer>

<script>
const ITEMS = {json.dumps(items, ensure_ascii=False)};
const STATUS = {{1: 'watching', 2: 'completed', 3: 'onhold', 4: 'dropped', 6: 'plantowatch'}};
const UNIT = {{7: ['all_anime', 'ALL ANIME'], 1: ['watching', 'CURRENTLY WATCHING'], 2: ['completed', 'COMPLETED'], 3: ['onhold', 'ON HOLD'], 4: ['dropped', 'DROPPED'], 6: ['plantowatch', 'PLAN TO WATCH']}};
const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({{'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'}})[c]);
const contentStatus = (x) => (x.anime_airing_status === 1 ? 'Airing' : x.anime_airing_status === 3 ? 'Not Yet Aired' : '');
let current = 7;

function row(x, i) {{
  const url = 'https://myanimelist.net' + x.anime_url;
  const done = x.status === 2;
  const prog = done
    ? `<span>${{x.anime_num_episodes || '-'}}</span>`
    : `<span><a href="#" class="link edit-disabled">${{x.num_watched_episodes || '-'}}</a> / </span><span>${{x.anime_num_episodes || '-'}}</span><a href="#" class="icon-add-episode" data-id="${{x.anime_id}}" title="+1 bölüm"><i class="fa fa-plus-circle"></i></a>`;
  return `<tbody class="list-item"><tr class="list-table-data">
<td class="data status ${{STATUS[x.status]}}"></td>
<td class="data number">${{i + 1}}</td>
<td class="data image"><a href="${{url}}" class="link sort" target="_blank" rel="noopener noreferrer"><img src="${{x.anime_image_path}}" class="hover-info image" alt="" loading="lazy"></a></td>
<td class="data title clearfix"><a href="${{url}}" class="link sort" target="_blank" rel="noopener noreferrer">${{esc(x.anime_title)}}</a><div class="icon-watch2"></div><span class="rewatching">${{x.status === 2 && x.is_rewatching ? 'Re-watching' : ''}}</span><span class="content-status">${{contentStatus(x)}}</span><div class="notes"><div class="text">${{esc(x.notes || '')}}</div></div></td>
<td class="data score"><a href="#" class="link"><span class="score-label score-${{x.score > 0 ? x.score : 'na'}}">${{x.score || '-'}}</span></a></td>
<td class="data type">${{esc(x.anime_media_type_string)}}</td>
<td class="data progress"><div class="progress-${{x.anime_id}}">${{prog}}</div></td>
<td class="data tags"><div>${{esc(x.tags || '')}}</div></td>
</tr><tr class="more-info" style="display:none"><td colspan="9" class="more-content"></td></tr></tbody>`;
}}

function render() {{
  const q = document.getElementById('rk-search').value.trim().toLowerCase();
  const list = ITEMS.filter((x) => (current === 7 || x.status === current) && (!q || x.anime_title.toLowerCase().includes(q)));
  const table = document.getElementById('table');
  table.querySelectorAll('tbody.list-item').forEach((n) => n.remove());
  table.insertAdjacentHTML('beforeend', list.map(row).join(''));
  const [cls, text] = UNIT[current];
  document.getElementById('unit').className = 'list-unit ' + cls;
  document.getElementById('unit-text').textContent = text;
  document.querySelectorAll('.status-button').forEach((b) => b.classList.toggle('on', Number(b.dataset.s) === current));
}}

document.body.classList.add('ownlist', 'anime');
document.body.dataset.work = 'anime';
document.querySelectorAll('.status-button').forEach((b) => b.addEventListener('click', (e) => {{ e.preventDefault(); current = Number(b.dataset.s); render(); }}));
document.getElementById('rk-search').addEventListener('input', render);
document.getElementById('show-stats-button').addEventListener('click', (e) => {{
  e.preventDefault();
  const s = document.getElementById('stats');
  s.style.display = s.style.display === 'none' ? 'block' : 'none';
}});
document.querySelectorAll('.list-table, #advanced-options-button, #header-menu-button').forEach((n) => n.addEventListener('click', (e) => {{
  const a = e.target.closest('a[href="#"]');
  if (a) e.preventDefault();
}}));
// preview stand-in for MAL's +1 episode button (on MAL its own script saves it)
document.getElementById('table').addEventListener('click', (e) => {{
  const plus = e.target.closest('.icon-add-episode');
  if (!plus) return;
  e.preventDefault();
  const x = ITEMS.find((i) => String(i.anime_id) === plus.dataset.id);
  if (!x.anime_num_episodes || x.num_watched_episodes < x.anime_num_episodes) x.num_watched_episodes = (x.num_watched_episodes || 0) + 1;
  render();
}});
// preview-only: lend eight cards scores 1–8 to show every score tone, then give them back
const LOW = [[2, 1], [3, 2], [4, 3], [5, 4], [6, 5], [7, 6], [8, 7], [9, 8]];
document.getElementById('rk-low').addEventListener('click', (e) => {{
  const on = e.currentTarget.getAttribute('aria-pressed') !== 'true';
  e.currentTarget.setAttribute('aria-pressed', String(on));
  e.currentTarget.textContent = on ? 'Gerçek puanlara dön' : 'Puan örnekleri (1–8)';
  for (const [i, sc] of LOW) {{
    if (on) {{ ITEMS[i]._score = ITEMS[i].score; ITEMS[i].score = sc; }} else ITEMS[i].score = ITEMS[i]._score;
  }}
  render();
}});
document.getElementById('rk-copy').addEventListener('click', async () => {{
  const ta = document.getElementById('rk-css');
  const msg = document.getElementById('rk-copied');
  try {{
    await navigator.clipboard.writeText(ta.value);
    msg.textContent = 'Kopyalandı. MAL\\'da Custom CSS kutusuna yapıştır.';
  }} catch {{
    ta.style.cssText = 'position:static;width:100%;height:160px;margin-top:10px;font:12px ui-monospace,monospace';
    ta.focus();
    ta.select();
    msg.textContent = 'Pano izin vermedi: metin seçildi, Ctrl+C ile kopyala.';
  }}
}});
render();
</script>
<script>
{panels_js}</script>
"""
(OUT / "index.html").write_text(page)
print("wrote", OUT / "index.html", len(page))
