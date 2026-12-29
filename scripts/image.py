#!/usr/bin/env python3
"""Build the Image tab using the Overall tables and the artwork's release schedule."""
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta
from pathlib import Path
import json
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / 'output/image'
CACHE.mkdir(parents=True, exist_ok=True)
SITE = 'https://artificialanalysis.ai'
START, TODAY, END = '2025-12-28', '2026-12-28', '2027-12-28'
known = json.loads((ROOT / 'assets/brands.json').read_text())
names = {info['name']: key for key, info in known.items()}
brands = {}
logos = {}

def download(url, path):
    if not path.exists():
        assert url.startswith('/')
        response = subprocess.check_output(['curl', '-fsSL', '--retry', '2', '--compressed', SITE + url])
        if path.suffix == '.svg':
            assert b'<svg' in response[:2000]
        if path.suffix == '.png':
            assert response.startswith(b'\x89PNG')
        path.write_bytes(response)

def load_table(key):
    page = CACHE / (key + '.html')
    download('/image/leaderboard/' + key, page)
    chunks = re.findall(r'self.__next_f.push\(\[(1,".+?")\]\)', page.read_text())
    text = ''.join(json.loads('[' + item + ']')[1] for item in chunks)
    # The first public leaderboard table contains Overall, followed by prompt categories.
    table = json.JSONDecoder().raw_decode(text[text.index('[{"formatted":'):])[0]
    rows = []
    for item in table:
        record = item['values']
        row = {k: record[k] for k in ('name', 'releaseDate', 'elo', 'ciDelta', 'pricePer1kImages')}
        row['creator'] = {k: record['creator'][k] for k in ('name', 'color', 'logo')}
        rows.append(row)
    return rows

def slug(name):
    return re.sub('[^a-z0-9]+', '-', name.lower()).strip('-')

def brand(creator):
    name = creator['name']
    if name in names:
        return names[name]
    key = slug(name)
    names[name] = key
    local = 'assets/logos/image-' + key + Path(creator['logo']).suffix
    brands[key] = dict(name=name, color=creator['color'], logo=local)
    logos[local] = creator['logo']
    return key

def chart(title, caption, short, fmt, higher, color):
    return dict(title=title, caption=caption, short=short, format=fmt, higher=higher, color=color)

charts = [
    chart('Text to Image', 'Image Arena Elo · Higher is better', 'Image Arena Elo', 'integer', True, '#8842FD'),
    chart('Text to Image Cost', 'API price per 1,000 images (USD) · Lower is better', 'USD / 1,000 images', 'usd', False, '#FF7734'),
    chart('Image Editing', 'Image Arena Elo · Higher is better', 'Image Arena Elo', 'integer', True, '#FDE002')
]
snapshot = ROOT / 'scripts/image-2026-12-28.json'
tables = (json.loads(snapshot.read_text()) if snapshot.exists() else
          {key: load_table(key) for key in ('text-to-image', 'editing')})
generation, editing = tables['text-to-image'], tables['editing']
assert len(generation) == 87 and len(editing) == 62, 'Use 2026-12-28 snapshot for this edition'
assert generation[0]['elo'] == 1265.42 and editing[0]['elo'] == 1219.74
if not snapshot.exists():
    snapshot.write_text(json.dumps(tables, ensure_ascii=False, separators=(',', ':')) + '\n')
frames = []

def featured(table, day):
    return sorted((r for r in table if r['releaseDate'] <= day), key=lambda r: -r['elo'])[:10]

def row(r, metric='elo'):
    model = dict(slug=slug(r['name']), name=r['name'], brand=brand(r['creator']),
                 date=r['releaseDate'], value=r[metric])
    if metric == 'elo' and r.get('ciDelta') is not None:
        model['ci'] = r['ciDelta']
    return model

def add(day):
    top = featured(generation, day)
    series = [[row(r) for r in top],
              [row(r, 'pricePer1kImages') for r in sorted(top, key=lambda r: r['pricePer1kImages'])],
              [row(r) for r in featured(editing, day)]]
    if not frames or day == TODAY or frames[-1]['series'] != series:
        frames.append(dict(day=day, series=series))

days = {r['releaseDate'] for r in generation + editing}
for day in sorted({START, TODAY} | {d for d in days if START < d < TODAY}):
    add(day)

# Fictional model, price per 1000, generation and editing positions. All values are authored.
schedule = """
google 57 2 1 Nano Banana 3 Pro
black-forest-labs 27 4 3 FLUX 3.2 Image (Quality)
meta 9 3 6 Muse Image 2.1
microsoft-ai 33 1 1 MAI-Image-2.8
bytedance-seed 26 5 2 Seedream 5.6
openai 175 1 3 GPT Image 2.7 Flare (max)
openai 210 1 1 GPT Image 2.7 Sunburst (max)
klingai 47 4 2 Kling Image 4.1
xai 35 3 4 Grok Imagine Image 2.5
alibaba 26 2 3 Qwen-Image-3.5-Pro
google 29 1 2 Nano Banana 3.1
microsoft-ai 9 4 1 MAI-Image-2.8-Flash
black-forest-labs 22 2 4 FLUX 3.3 Image (Pro)
meta 11 1 2 Muse Image 2.5
krea 38 5 3 Krea 3.5 (Ultra)
bytedance-seed 25 3 1 Seedream 6.0
google 46 1 3 Nano Banana 3.5 Pro
openai 144 2 1 GPT Image 2.8 Flare (max)
openai 189 1 2 GPT Image 2.8 Sunburst (max)
microsoft-ai 29 2 1 MAI-Image-2.9
alibaba 22 4 3 Qwen-Image-4.0
xai 32 1 5 Grok Imagine Image 3
klingai 42 5 1 Kling Image 4.5
black-forest-labs 21 1 2 FLUX 4 Image (Quality)
black-forest-labs 7 4 6 FLUX 4 Image (Fast)
meta 8 3 1 Muse Image 3
google 24 1 3 Nano Banana 4
canva 15 5 2 Canva Craft 2
bytedance-seed 17 2 1 Seedream 6.1
openai 130 3 2 GPT Image 2.9 Flare (max)
openai 168 1 1 GPT Image 2.9 Sunburst (max)
microsoft-ai 23 2 1 MAI-Image-3
google 38 1 2 Nano Banana 4 Pro
xai 20 3 4 Grok Imagine Image 3.1
alibaba 17 1 3 Qwen-Image-4.5-Pro
klingai 36 4 1 Kling Image 5
meta 7 2 2 Muse Image 3.1
bytedance-seed 16 3 1 Seedream 6.5
black-forest-labs 19 1 3 FLUX 4.1 Image (Pro)
google 20 1 2 Nano Banana 4.1
microsoft-ai 7 4 1 MAI-Image-3-Flash
openai 99 2 1 GPT Image 3 Flare (max)
openai 149 1 2 GPT Image 3 Sunburst (max)
meta 5 3 4 Muse Image 3.5
microsoft-ai 19 1 1 MAI-Image-3.1
alibaba 14 4 3 Qwen-Image-5
google 31 1 2 Nano Banana 5
openai 127 1 1 GPT Image 3.1 Sunburst (max)
""".strip().splitlines()

def insert(table, day, name, company, price, rank, i):
    top = featured(table, day)
    below = top[rank-1]['elo']
    above = top[rank-2]['elo'] if rank > 1 else below + 9 + i * 7 % 13
    table.append(dict(name=name, releaseDate=day, creator=(known | brands)[company],
                      pricePer1kImages=price, elo=round((above + below) / 2, 4)))

for i, record in enumerate(schedule, 1):
    key, price, g, e, name = record.split(' ', 4)
    delta = round(365 * i / len(schedule)) + ((i * 5 % 7) - 3 if i != len(schedule) else 0)
    day = (date.fromisoformat(TODAY) + timedelta(days=delta)).isoformat()
    insert(generation, day, name, key, int(price), int(g), i)
    insert(editing, day, name, key, int(price), int(e), i + 3)
    add(day)

with ThreadPoolExecutor(max_workers=4) as pool:
    list(pool.map(lambda path: download(logos[path], ROOT / path), logos))
assert frames[-1]['day'] == END
assert all(b['day'] > a['day'] for a, b in zip(frames, frames[1:]))
for frame in frames:
    for chart, series in zip(charts, frame['series']):
        assert len({r['slug'] for r in series}) == len(series) == 10
        assert all(r['date'] <= frame['day'] for r in series)
        assert series == sorted(series, key=lambda r: r['value'], reverse=chart['higher'])
        assert all((ROOT / (known | brands)[r['brand']]['logo']).is_file() for r in series)
out = dict(charts=charts, brands=brands, frames=frames)
(ROOT / 'data/image.json').write_text(json.dumps(out, ensure_ascii=False, separators=(',', ':')) + '\n')
print('Dated frames:', len(frames), 'of which fictional:', len(schedule))
print('Real models shown:', len({r['slug'] for f in frames if f['day'] <= TODAY for s in f['series'] for r in s}))
print('Additional logos:', list(brands))
