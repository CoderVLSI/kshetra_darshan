"""Build a local review gallery from capture.gd frames and current source notes."""
from html import escape as esc
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'output' / 'review'
DATA = ROOT / 'godot' / 'data'
notes = json.loads((DATA / 'reference_notes.json').read_text(encoding='utf-8'))
catalog = json.loads((DATA / 'shrine_catalog.json').read_text(encoding='utf-8'))['temples']
sites = sorted((v['stotram_order'], k) for k, v in notes.items() if v.get('stotram_order'))
assert [i for i, _ in sites] == list(range(1, 19))
parts = ['''<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Kshetra Darshan | Eighteen sacred sites</title>
<style>
*{box-sizing:border-box}body{margin:auto;max-width:1540px;background:#101c1e;color:#f3ecdc;padding:5vw;font:16px/1.55 system-ui}
h1,h2{font:normal clamp(29px,4vw,58px)/1.14 Georgia,serif;margin:.5em 0}p{max-width:80ch;color:#bbccca}
small,summary,a{color:#ebc385}a{text-underline-offset:4px}a:hover,summary:hover{color:white}
nav,.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,295px),1fr));gap:14px}
nav a{padding:.65em 0;border-top:1px solid #355057;text-decoration:none}section{padding-top:36px;margin:28px 0;border-top:1px solid #45605c}
figure{margin:0;background:#1b2b2c;border-radius:9px;overflow:hidden}
img{width:100%;height:auto;display:block}figcaption{padding:12px 16px}figcaption p{font-size:.87rem;margin:.45em 0}
details{margin-top:1em;padding:1em;background:#172729;overflow-wrap:anywhere}summary{cursor:pointer}
</style><body id="top"><small>K S H E T R A &nbsp; D A R S H A N &nbsp; / &nbsp; VISUAL REVIEW</small>
<h1>Eighteen Shakti Peethas</h1>
<p>These are in-game renders. Overhead views show the modeled precincts. Dimensions, placement and sculptural details remain approximate. Select a view to inspect it at full size, or expand the notes for evidence and limitations.</p><nav>''']
for i,k in sites:
    parts.append(f'<a href="#{k}">{i:02} &nbsp; {esc(notes[k]["name"])}</a>')
parts.append('</nav>')
total = 0
for i,k in sites:
    v = notes[k]
    stops = {s['id']:s for s in catalog[k]['shrines']}
    parts.append(f'<section id="{k}"><small>{i:02} / 18</small><h2>{esc(v["name"])}</h2>')
    parts.append(f'<p>{esc(v["deity_form"])}</p><div class="grid">')
    prefix = f'ritual_{k}_'
    files = {f.stem[len(prefix):]: f for f in OUT.glob(prefix+'*.png')}
    for key in ('arrival','sky','sanctuary' if i==18 else 'mahakali' if i==15 else 'main'):
        if key not in files:
            raise ValueError(f'Missing {prefix}{key}')
    for key in dict.fromkeys(['arrival','sky','main','sanctuary','mahakali',*stops]):
        if key not in files:
            continue
        f = files[key]
        title = {'arrival':'Arrival','sky':'Overhead model view'}.get(key) or stops[key]['label']
        caption = stops.get(key,{}).get('artwork_description','')
        parts.append(f'<figure><a href="{f.name}"><img loading="lazy" width="960" height="600" src="{f.name}" alt="{esc(title)}"></a><figcaption>{esc(title)}')
        if caption:
            parts.append(f'<p>{esc(caption)}</p>')
        parts.append('</figcaption></figure>')
        total += 1
    parts.append('</div><details><summary>Site evidence and limits</summary>')
    for field in ['architecture','uncertainties']:
        parts.append(f'<p>{esc(str(v[field]))}</p>')
    for source in v['sources']:
        if source.get('url','').startswith(('https://','http://')):
            parts.append(f'<p><a href="{esc(source["url"])}">{esc(source["title"])}</a></p>')
    parts.append('</details><p><a href="#top">Back to the index</a></p></section>')
parts.append('</body></html>')
(OUT / 'temple-review.html').write_text('\n'.join(parts),encoding='utf-8')
print(f'{len(sites)} sites, {total} frames')
