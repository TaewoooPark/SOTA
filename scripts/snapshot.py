"""Extract only the six public homepage chart data series. No app code is shipped."""
import json
import re
import subprocess
from pathlib import Path

base = Path(__file__).resolve().parents[1]
html = subprocess.check_output(['curl', '-fsSL', '--compressed', 'https://artificialanalysis.ai/']).decode()
flight = ''.join(json.loads(s) for s in re.findall(r'self.__next_f.push\(\[1,(".*?")\]\)</script>', html))
charts = [json.JSONDecoder().raw_decode(flight[m.end():])[0] for m in re.finditer(r'"data":(?=\[\{"id":".{36}","hoverGroup")', flight)]
assert len(charts) == 6
out = {}
for mode, start in [('highest', 0), ('api', 3)]:
    records = {}
    for chart, key in zip(charts[start:start+3], ['score', 'time', 'cost']):
        for d in chart:
            row = records.setdefault(d['hoverGroup'], dict(id=d['id'], slug=d['hoverGroup'], name=d['label'],
                score=None, time=None, cost=None, checkered=d['pattern']=='checkered'))
            row[key] = d['value']
    out[mode] = list(records.values())
(base / 'data' / 'snapshot.json').write_text(json.dumps(out, indent=2, ensure_ascii=False) + '\n')
