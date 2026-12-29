"""Build the Speech triptych offline. See data/speech.md for source and date conventions."""
from datetime import date, timedelta
from pathlib import Path
import json
import re

ROOT = Path(__file__).resolve().parents[1]
SEED = json.loads((ROOT / "scripts/speech-source.json").read_text())
START, NOW, END = '2025-12-28', '2026-12-28', '2027-12-28'
CHARTS = [
    dict(title='Speech to Text', short='Word error rate', color='#8842fd', format='percent', higher=False,
         caption='AA-WER v2.2 · % of words transcribed incorrectly · Lower is better'),
    dict(title='Text to Speech', short='Voice Elo', color='#fde002', format='integer', higher=True,
         caption='Controlled Voice Arena Preference Elo · Higher is better'),
    dict(title='Speech to Speech', short='Speech Index', color='#ff7734', format='integer', higher=True,
         caption='Weighted average of Speech Reasoning, Agentic Performance, Arena Preference, and Task Success Rate results · Higher is better'),
]

# Big Bench Audio was reported before the composite index. Scores in percent.
BBA = [
    [START,'Grok Voice Agent','xai',92.9],
    [START,'Gemini 2.5 Flash Native Audio Dialog Thinking','google',90.7],
    [START,'Nova 2.0 Sonic','aws',86.6],
    [START,'GPT Realtime','openai',83.3],
    [START,'GPT-4o mini Realtime','openai',68.92],
    [START,'Gemini 2.5 Flash Native Audio Dialog','google',68.6],
    [START,'GPT Realtime Mini (Oct 2025)','openai',62.3],
    [START,'Qwen3 Omni Flash','alibaba',58.1],
    [START,'Qwen3 Omni Realtime','alibaba',56.8],
    [START,'GPT-4o Audio','openai',54.27],
    ['2026-02-23','GPT-Realtime-1.5','openai',81.1],
    ['2026-03-25','Step-Audio R1.1 (Realtime)','stepfun',97.0],
    ['2026-03-26','Gemini 3.1 Flash Live Preview - High','google',95.9],
    ['2026-03-30','Qwen3.5 Omni Plus Realtime','alibaba',72.2],
    ['2026-04-18','Nova 2.0 Sonic (Mar 2026)','aws',88.1],
]
# Release dates where known, first captured date otherwise.
APPEARED = {
    'Grok Voice 3.0':'2026-10-14', 'Phonic 1.1 (High)':'2026-11-23',
    'Realtime1-Mini':'2026-12-14', 'Gemini Live 1 (High)':'2026-12-16',
    'Gemini Live Duplex 1 (Medium)':'2026-12-16', 'Muse Realtime Voice':'2026-12-17',
    'GPT-Live-1.2 (Astra, high)':'2026-12-18',
}
for d, name, *_ in BBA:
    APPEARED.setdefault(name,d)
for d, snapshot in SEED['live'].items():
    for name, *_ in snapshot:
        APPEARED.setdefault(name,d)

def row(d, name, brand, value, ci=None):
    slug = 'speech-' + re.sub(r'[^a-z0-9]+','-',name.lower()).strip('-')
    result = dict(slug=slug, name=name, brand=brand, date=d, value=value)
    if ci:
        result['ci'] = ci
    return result

def top(items, higher, n=10):
    return sorted(items, key=lambda x:x['value'], reverse=higher)[:n]

def real_series(day):
    asr = [row(*x) for x in SEED['asr'] if x[0] <= day and
           not (x[1]=='Scribe v2' and day>='2026-11-10')]
    voices = [row(*x) for x in SEED['tts'] if x[0] <= day]
    if day < '2026-07-03':
        live = [row(*x) for x in BBA if x[0] <= day]
    else:
        stamp = max(x for x in SEED['live'] if x <= day)
        index = {name: row(APPEARED[name],name,b,v) for name,b,v in SEED['live'][stamp]}
        if '2026-10-31' <= day < NOW:
            for name,b,v in SEED['live'][NOW]:
                if name not in index and APPEARED[name] <= day:
                    index[name] = row(APPEARED[name],name,b,v)
        live = list(index.values())
    return [top(asr,False),top(voices,True),top(live,True)]

def snapshots():
    events = {x[0] for x in SEED['asr'] + SEED['tts'] + BBA} | set(SEED['live']) | set(APPEARED.values())
    frames = []
    for d in sorted(events | {START, NOW}):
        if not START <= d <= NOW:
            continue
        series = real_series(d)
        if frames and frames[-1]['series'] == series and d!=NOW:
            continue
        frame = dict(day=d, series=series)
        if d < '2026-07-03':
            frame['charts'] = CHARTS[:2] + [dict(CHARTS[2], short='Speech reasoning', format='percent',
                caption='Speech reasoning · Big Bench Audio accuracy · Higher is better')]
        elif d < '2026-08-31':
            frame['charts'] = CHARTS[:2] + [dict(CHARTS[2], short='Speech Index', format='percent',
                caption='Speech reasoning, conversational dynamics and agentic performance · Higher is better')]
        elif d < '2026-10-31':
            frame['charts'] = [*CHARTS[:2], dict(CHARTS[2], format='percent')]
        frames.append(frame)
    return frames

# Deliberately fictional series. Each run is deterministic and fully reversible.
LINES = [
    [('elevenlabs','Scribe v{n}',4), ('google','Gemini Transcribe {n}',2),
     ('microsoft-ai','MAI-Transcribe-{n}',3), ('xai','Grok Voice Transcribe {n}',3),
     ('mistral','Voxtral Transcribe {n}',4), ('bytedance-seed','Seed ASR {n}',3),
     ('salesforce','SOV-Transcribe-{n}',2), ('alibaba','Fun-ASR {n} Pro',2),
     ('openai','GPT Transcribe {n}',2), ('zoom','Zoom Scribe V{n} Pro',3)],
    [('fishaudio','Fish Audio S{n} Pro',4), ('alibaba','QwenAudio{n} TTS',5),
     ('elevenlabs','Eleven v{n} Turbo',5), ('heygen','HeyGen Voice {n}',2),
     ('mosi-ai','MOSS-TTS {n} Pro',3), ('mistral','Voxtral {n} TTS',4),
     ('speechifyai','Simba {n}',4), ('cartesia','Sonic {n}',4),
     ('google','Gemini {n} Flash TTS',4), ('stepfun','StepAudio {n} TTS',4)],
    [('openai','GPT-Live-1.{n} (Astra)',3), ('phonic','Phonic 1.{n} (High)',2),
     ('google','Gemini Live Duplex {n}',2), ('meta','Muse Realtime Voice {n}',2),
     ('xai','Grok Voice {n}',4), ('fishaudio','Realtime{n}-Mini',2),
     ('elevenlabs','Eleven Realtime v{n} Max',2), ('alibaba','Qwen Audio {n} Live',4)],
]

def forward(frames):
    start = date.fromisoformat(NOW)
    for i in range(1,49):
        d = (start+timedelta(days=round(i*365/48))).isoformat()
        series = []
        for metric, lines in enumerate(LINES):
            prev = frames[-1]['series'][metric]
            count,slot = divmod(i-1,len(lines))
            brand,label,n = lines[slot]
            # Let contenders debut at different ranks without changing old results.
            rank = (0,1,0,3,0,0,2,1,0,4,0,2)[(i+metric*3)%12]
            if rank:
                value = (prev[rank-1]['value']+prev[rank]['value'])/2
            elif metric==0:
                value = prev[0]['value'] * (0.92 + (i%4)*0.009)
            elif metric==1:
                value = prev[0]['value'] + 5 + (i*7)%17
            else:
                value = 100 - (100-prev[0]['value'])*0.85
            if label.startswith(('GPT-Live-1.', 'Phonic 1.')):
                version = n + count
            else:
                # Alternate whole releases with smaller incremental revisions.
                version = (str(n), f'{n}.1', f'{n}.2', f'{n}.5', str(n+1), f'{n+1}.1')[count]
            model = row(d,label.format(n=version),brand,round(value,5))
            series.append(top([model]+prev,metric!=0,len(prev)))
        # More precision makes the narrowing gap visible in the last months.
        descriptors = [dict(CHARTS[0], decimals=2), CHARTS[1],
                       dict(CHARTS[2], decimals=2 if i>26 else 1)]
        frames.append(dict(day=d,series=series,charts=descriptors))

if __name__ == '__main__':
    frames = snapshots()
    print(len(frames),'historical frames including today')
    for series in frames[-1]['series']:
        print([(x['name'],x['value']) for x in series])
    forward(frames)
    assert frames[-1]['day']==END
    for frame in frames:
        for m, series in enumerate(frame['series']):
            assert series == top(series,m!=0)
            assert len({x['slug'] for x in series})==len(series)
            assert all(x['date']<=frame['day'] for x in series)
    used = {r['brand'] for f in frames for col in f['series'] for r in col}
    extra = {k:v for k,v in SEED['brands'].items() if k in used}
    result = dict(charts=CHARTS,brands=extra,frames=frames)
    (ROOT/'data/speech.json').write_text(json.dumps(result,separators=(',',':'),ensure_ascii=False)+'\n')
