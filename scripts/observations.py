"""Supplement published AA charts with dated observations of time/cost."""
import json
import subprocess
from collections import defaultdict
from pathlib import Path

base = Path(__file__).resolve().parents[1]
url = 'https://raw.githubusercontent.com/catalystneuro/llm-frontier/main/data/'
def read(name):
    return json.loads(subprocess.check_output(['curl','-fsSL',url+name+'.json']))

models = read('history')['models']
times = read('wayback_times')
series = defaultdict(dict)
aliases = {'claude-sonnet-4-6-adaptive':'claude-sonnet-4-6','deepseek-v4-1-flash':'deepseek-v4-1-flash-0910'}
included = {r['slug'] for r in json.loads((base/'data/archive.json').read_text())}
for slug, item in models.items():
    key = aliases.get(slug, slug)
    if key not in included: continue
    for day, price, score, *seconds in item['observations']:
        if day > '2026-12-28': continue
        if price is not None: series[key].setdefault(day,{})['cost'] = price
        if seconds and seconds[0]: series[key].setdefault(day,{})['time'] = round(seconds[0]/60,5)
    for day, values in times.items():
        if values.get(slug): series[key].setdefault(day,{})['time'] = round(values[slug]/60,5)
(base/'data/observations.json').write_text(json.dumps(series, sort_keys=True, indent=1)+'\n')
