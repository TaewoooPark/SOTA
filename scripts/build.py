"""Create a deterministic, network-free timeline that also works over file://."""
from collections import defaultdict
import csv, json, random, re
from pathlib import Path

DATA = Path(__file__).resolve().parents[1]/'data'
def load(name):
    return json.loads((DATA/(name+'.json')).read_text())

START, TASKS, TODAY = '2025-12-28','2026-06-15','2026-12-28'
brands = load('../assets/brands')
catalog = load('catalog')
by_id = {r['id']: r for r in catalog}
models = {}
for row in catalog:
    slug = row['releaseSlug']
    # Representative variant for the search index, by maximum available index.
    if slug not in models or (row['score'] or -1) > (models[slug]['score'] or -1):
        models[slug] = row

def compact(item):
    return {k:v for k,v in item.items() if v is not None}

def entry(row):
    return compact(dict(slug=row['releaseSlug'], name=row['release'], brand=row['companySlug'],
        date=row['date'], score=row['score'], rank=row['releaseRank'], retired=row['deprecated'] or None,
        progressRank=row['progressRankAtRelease'], pool=row['progressPoolAtRelease']))
library = {slug:entry(row) for slug,row in models.items()}

# Keep measured values and observation dates, and never mix task measurements
# across major index changes. Dates without a reported result stay blank.
def era(date):
    return sum(date >= boundary for boundary in (TASKS,'2026-09-04','2026-10-27','2026-12-16'))

articles = load('archive')
legacy = load('legacy')
snapshots = defaultdict(list)
measurements = defaultdict(dict)
for row in legacy:
    measurements[row['slug']][row['date']] = {k:row[k] for k in ['speed','price'] if row.get(k) is not None}
    if row['date'] < TASKS:
        if row['score'] is not None and row['slug'] in models:
            snapshots[max(START,row['date'])].append(row)
for key, values in load('observations').items():
    for date, stats in values.items():
        measurements[key].setdefault(date,{}).update(stats)
for key, row in models.items():
    if row['time'] is not None or row['cost'] is not None:
        measurements[key][TODAY]=compact(dict(time=row['time'],cost=row['cost']))
for row in articles:
    if row['date']>=TASKS:
        vals = measurements[row['slug']].setdefault(row['date'],{})
        vals.update({k:row[k] for k in ['time','cost'] if row.get(k) is not None})
    if row['date']!=START:
        if snapshots[row['date']] and 'version' not in snapshots[row['date']][0]: snapshots[row['date']].clear()
        snapshots[row['date']].append(row)

def observation(slug, day, key):
    # Prefer the last reported value in the same evaluation era. Backfill only
    # if the first available measurement was after the chart was published.
    dates = measurements[slug]
    available = sorted(d for d in dates if (key in ('price','speed') or era(d)==era(day)) and key in dates[d])
    if available:
        stamp = max((d for d in available if d<=day),default=available[0])
        return {key:dates[stamp][key],key+'Date':stamp}
    return {}

history=[]
for day, group in sorted(snapshots.items()):
    rows=[]
    group.sort(key=lambda r:r.get('rank',-r['score']))
    keys = ('speed','price') if day<TASKS else ('time','cost')
    for row in group:
        slug=row['slug']
        if slug not in models or models[slug]['date']>day or any(r['slug']==slug for r in rows): continue
        m=models[slug]
        stats=observation(slug,day,keys[0]) | observation(slug,day,keys[1])
        rows.append(dict(slug=slug,brand=m['companySlug'],name=row['name'],score=row['score'],date=m['date'],**stats))
        if len(rows)==12: break
    if len(rows)<10: continue
    version = group[0].get('version','3.0' if day<'2026-01-07' else '4.0')
    history.append(dict(day=day,version=version,source=group[0]['source'],rows=rows))

now=load('snapshot')
for group in now.values():
    for row in group:
        variant=by_id[row.pop('id')]
        row.update(date=variant['date'],brand=variant['companySlug'])
        assert all(row[k]==variant[k] or abs(row[k]-variant[k])<1e-6 for k in ['time','score','cost'])

# Fiction. Later records differ only in increasingly insignificant decimals.
future = []
rng = random.Random(28122026)
with (DATA/'fiction.csv').open() as stream:
    schedule = list(csv.DictReader(stream))
races = {mode:rows.copy() for mode,rows in now.items()}
for i, event in enumerate(schedule,1):
    day,brand,name,effort,place = event.values()
    slug='fiction-'+re.sub('[^a-z0-9]+','-',name.lower()).strip('-')
    place=int(place)
    time = round(rng.uniform(4,42)*(1.38 if 'Fable' in name else 1),1)
    cost = round(rng.uniform(.6,1.4)*{'openai':7.1,'anthropic':17.9,'google':8.7,'xai':12.2,'meta':4.5,'kimi':3.2}.get(brand,1.9),2)
    release = dict(slug=slug,brand=brand,date=day)
    record = dict(day=day)
    for mode,race in races.items():
        default = mode=='api'
        apiEffort = {'openai':'medium','anthropic':'high','google':'high','deepseek':'high','xai':'high'}.get(brand,effort)
        setting = apiEffort if default else effort
        scaled = default and setting!=effort
        if place==1:
            score=100-(41 if default else 34.77)*(1-i/(len(schedule)+2))**2.55
        else:
            score=(race[place-2]['score']+race[place-1]['score'])/2
        row = dict(**release, name=name+(f' ({setting})' if setting else ''), score=round(score,7),
            time=round(time*(.42 if scaled else 1),1), cost=round(cost*(.34 if scaled else 1),2))
        race.insert(place-1,row)
        race.pop()
        record[mode]=row
        assert race==sorted(race,key=lambda r:-r['score'])
    record['place']=place
    future.append(record)
    library[slug]=dict(**release,name=name,score=record['highest']['score'],debut=place)
assert history[0]['day']==START and future[-1]['day']=='2027-12-28'
assert all(r['brand'] in brands for r in library.values())
output=dict(brands=brands,library=list(library.values()),history=history,now=now,future=future,today=TODAY)
(DATA/'timeline.js').write_text('// Generated by scripts/build.py\nwindow.ART = '+json.dumps(output,ensure_ascii=False,separators=(',',':'))+';\n')
print(f'{len(history)} historical frames, {len(models)} releases, {len(future)} fictional premieres')
for h in history:
    print(h['day'],h['version'],h['rows'][0]['name'], *(sum(k in r for r in h['rows']) for k in (['speed','price'] if h['day']<TASKS else ['time','cost'])))
