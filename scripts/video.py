"""Build the three video charts from dated source rows and a fictional 2027 schedule."""
import json
import math
import random
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
START, NOW, END = '2025-12-28', '2026-12-28', '2027-12-28'
SOURCE = json.loads(Path(__file__).with_name('video_sources.json').read_text())
BOARDS = SOURCE['archive']
CHARTS = [
    dict(title=label, caption='Video Arena Elo · Higher is better', short=short, format='integer',
         higher=True, color=color) for label, short, color in [
        ('Text to Video', 'Text', '#8842fd'), ('Image to Video', 'Image', '#fde002'),
        ('Video Editing', 'Editing', '#ff7734')]]
EARLY = CHARTS[:2] + [dict(title='Price per Minute', short='Price', format='usd', decimals=2,
        caption='Text to Video API price (USD per minute) · Lower is better',
        higher=False, color='#ff7734')]


def snapshot(i, day):
    # Use one dated comparison at a time, so Elo scales are never mixed.
    if day == START:
        return '2025-12-27'
    if i == 2:
        return min(d for d in BOARDS[i] if d >= day)
    choices = sorted(BOARDS[i])
    return next(d for d in choices if d >= day)


def series(i, day, price=False):
    stamp = snapshot(i, day)
    if price and day == START:
        stamp = '2025-12-03'
    source = BOARDS[i][stamp]
    rows = []
    for m in source['models']:
        if m['date'] > day or (price and not m.get('price')):
            continue
        row = dict(slug='video-' + m['id'], name=m['name'], brand=m['brand'], date=m['date'],
                   value=m['price'] if price else math.floor(m['value'] + .5))
        if not price and m.get('ci') and stamp == day:
            row['ci'] = m['ci']
        rows.append(row)
        if len(rows) == 10:
            break
    return sorted(rows, key=lambda m: m['value'], reverse=not price)


def historical():
    days = {START, NOW, '2026-07-04'}
    for source in BOARDS:
        for stamp, board in source.items():
            days.add(stamp)
            days.update(m['date'] for m in board['models'][:20])
    previous = None
    for day in sorted(days):
        if day < START or day > NOW:
            continue
        early = day < '2026-07-04'
        charts = [series(0, day), series(1, day), series(0, day, True) if early else series(2, day)]
        signature = [[(x['slug'], x['value']) for x in chart] for chart in charts]
        if previous == signature and day != NOW:
            continue
        frame = dict(day=day, series=charts)
        if early:
            frame['charts'] = EARLY
        previous = signature
        yield frame


# Each line lists a fictional product family in order of appearance.
FAMILIES = {
    'bytedance-seed': ('Dreamina Seedance', '2.7|2.8 Flash|2.9|3.0 Preview|3.0|3.1 Pro'),
    'klingai': ('Kling', '4.5 Pro|4.6|4.7 Omni|5.0 Preview|5.0|5.1 Ultra'),
    'google': ('Gemini Omni', 'Flash 1.3|Pro 1.5|Flash 1.6|Pro 2.0|2.1 Ultra|2.2 Pro'),
    'meta': ('Muse Video', '2.1 (1080p)|2.2 Fast|2.5|3 Preview|3 (4K)|3.1'),
    'alibaba': ('Wan', '3.1|3.2 Turbo|3.5 Preview|3.5|3.6 Pro|4 Preview'),
    'pixverse': ('PixVerse', 'V7.1|V7.5|V8|V8.1 Max'),
    'minimax': ('MiniMax', 'H3.5|H4 Preview|H4 Pro|H4.5'),
    'video-rebirth': ('Bach', '1.1 Pro|1.5|2.0|2.1 Pro'),
    'runway': ('Runway', 'Gen-5|Gen-5 Turbo|Gen-5.5|Gen-6 Preview'),
    'xai': ('Grok Imagine Video', '2|2.1|2.5|3 Preview'),
    'black-forest-labs': ('FLUX', '3.2 Motion|4 Video'),
    'utopai-studios': ('Utopai', 'X2|X3'),
}


def simulated(now):
    rng = random.Random(12282026)
    lineup = []
    for brand, (family, versions) in FAMILIES.items():
        names = versions.split('|')
        for j, suffix in enumerate(names):
            lineup.append(((j + rng.random()) / len(names), brand, family + ' ' + suffix))
    races = now['series']
    for i, (_, brand, name) in enumerate(sorted(lineup), 1):
        day = (date.fromisoformat(NOW) + timedelta(days=round(365 * i / len(lineup)))).isoformat()
        result = []
        for k, chart in enumerate(races):
            place = rng.choice([0, 0, 0, 1, 2, 3, 5] if k == 0 else [0, 0, 1, 2, 4, 6, 8])
            if not place:
                value = chart[0]['value'] + rng.randint(3, 15)
            else:
                value = (chart[place-1]['value'] + chart[place]['value']) // 2
            row = dict(slug=f'fiction-video-{i}', name=name, brand=brand, date=day, value=value)
            result.append((chart[:place] + [row] + chart[place:])[:10])
        races = result
        yield dict(day=day, series=races)


frames = list(historical())
frames.extend(list(simulated(frames[-1])))
for frame in frames:
    for chart in frame['series']:
        assert chart and all(x['date'] <= frame['day'] for x in chart)
        assert len(set(x['slug'] for x in chart)) == len(chart)
assert frames[0]['day'] == START and frames[-1]['day'] == END
used = {x['brand'] for f in frames for c in f['series'] for x in c}
shared = json.loads((ROOT / 'assets/brands.json').read_text())
brands = {}
for key in sorted(used - set(shared)):
    b = SOURCE['brands'][key]
    brands[key] = dict(name=b['name'], color=b['color'], logo='assets/video/' + b['url'].split('/')[-1])
output = dict(charts=CHARTS, brands=brands, frames=frames)
(ROOT / 'data/video.json').write_text(json.dumps(output, ensure_ascii=False, separators=(',', ':'))+'\n')
print('frames:', len(frames), 'history:', sum(x['day'] < NOW for x in frames), 'brands:', list(brands))
