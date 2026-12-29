"""Collect the public model-release directory and each release's public chart data."""
import argparse
import collections
import csv
import json
from pathlib import Path
import re
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / 'output' / 'catalog'
OUTPUT = ROOT / 'data'
BASE = 'https://artificialanalysis.ai'
FIELDS = ('release', 'creator', 'effort', 'id', 'slug', 'name', 'shortName', 'releaseDate',
          'deprecated', 'intelligenceIndex', 'progressIndex', 'intelligenceIndexTimePerTask',
          'price1mInputTokens', 'price1mOutputTokens', 'isOpenWeights', 'hosts', 'headline')


def fetch(endpoint):
    data = subprocess.check_output(
        ['curl', '-sfL', '--max-time', '20', '--compressed', '--retry', '2', BASE + endpoint],
        encoding='utf8')
    return ''.join(json.loads(entry)[1] for entry in re.findall(
        r'<script>self\.__next_f\.push\((\[1,.*?\])\)</script>', data, re.DOTALL))


def read_group(text, key):
    start = text.index('[', text.index(f'"{key}":['))
    return json.JSONDecoder().raw_decode(text, start)[0]


def write(file, data):
    tmp = file.with_suffix('.tmp')
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + '\n', encoding='utf8')
    tmp.replace(file)


def get_rows(release):
    slug = release['slug']
    raw = fetch('/models/' + slug)
    result = []
    for item in read_group(raw, 'initialModels'):
        if item['release']['slug'] != slug:
            continue
        row = {k: item.get(k) for k in FIELDS}
        row['cost'] = ((item.get('intelligenceIndexCostPerTask') or {}).get('cost') or {}).get('total')
        result.append(row)
    if len(result) != release['modelCount']:
        raise ValueError(f"{slug}: {len(result)} records (expected {release['modelCount']})")
    return result


def collect(refresh):
    CACHE.mkdir(parents=True, exist_ok=True)
    path = CACHE / 'directory.json'
    if refresh or not path.exists():
        text = fetch('/models/releases')
        write(path, {name: read_group(text, name) for name in ('releases', 'creatorOptions', 'hostOptions')})
    snapshot_time = path.stat().st_mtime_ns
    directory = json.loads(path.read_text())
    releases = sorted(directory['releases'], key=lambda r: r['releaseDate'], reverse=True)
    print(f"{len(releases)} releases, {sum(r['modelCount'] for r in releases)} variants")
    rows = []
    errors = []
    for i, release in enumerate(releases, 1):
        slug = release['slug']
        if slug == 'directory' or not re.fullmatch(r'[a-zA-Z0-9][a-zA-Z0-9_.-]*', slug):
            raise ValueError(f"Unexpected model slug: {slug}")
        path = CACHE / f"{slug}.json"
        if not path.exists() or path.stat().st_mtime_ns < snapshot_time:
            time.sleep(.36)
            try:
                write(path, get_rows(release))
            except (subprocess.CalledProcessError, ValueError, KeyError, TypeError, IndexError) as exc:
                print(slug, exc, file=sys.stderr)
                errors.append(slug)
                if len(errors) > 12:
                    break
                continue
        rows.extend(json.loads(path.read_text()))
        if i % 25 == 0:
            print(i, release['releaseDate'], len(rows), 'variants', flush=True)
    if errors:
        raise RuntimeError(f'Missing model releases, retry to resume: {errors}')
    return rows, directory


def normalized(row):
    release = row['release']
    company = row['creator']
    effort = row.get('effort') or {}
    seconds = row.get('intelligenceIndexTimePerTask')
    return {
        'id': row['id'], 'slug': row['slug'], 'name': row['shortName'] or row['name'],
        'fullName': row['name'], 'release': release['name'], 'releaseSlug': release['slug'],
        'company': company['name'], 'companySlug': company['slug'],
        'logo': company['logo'], 'color': company['color'], 'date': row['releaseDate'],
        'deprecated': row['deprecated'], 'deprecatedTo': release.get('deprecatedTo'),
        'effort': effort.get('slug'), 'effortLevel': effort.get('level'),
        'defaultEffort': (release.get('defaultEffort') or {}).get('slug'),
        'score': row['intelligenceIndex'], 'time': seconds / 60 if seconds is not None else None,
        'cost': row['cost'], 'progressIndex': row['progressIndex'],
        'price1mInputTokens': row['price1mInputTokens'], 'price1mOutputTokens': row['price1mOutputTokens'],
        'outputSpeed': (row['headline'] or {}).get('outputSpeed'),
        'openWeights': row['isOpenWeights'], 'hosts': [x['slug'] for x in row['hosts'] or []],
    }


def ranked(rows):
    catalog = list(map(normalized, rows))
    by_release = collections.defaultdict(list)
    for x in catalog:
        by_release[x['releaseSlug']].append(x)

    def rank(value, pool, lower_is_better=False):
        if value is None:
            return None
        if lower_is_better:
            return 1 + sum(v < value for v in pool)
        return 1 + sum(v > value for v in pool)

    active = {key: [x[key] for x in catalog if not x['deprecated'] and x[key] is not None]
              for key in ('score', 'time', 'cost')}
    all_scores = [x['score'] for x in catalog if x['score'] is not None]

    latest, progress = {}, {}
    for slug, variants in by_release.items():
        current = [x['score'] for x in variants if x['score'] is not None and not x['deprecated']]
        if current:
            latest[slug] = max(current)
        measured = [x['progressIndex'] for x in variants if x['progressIndex'] is not None]
        if measured:
            progress[slug] = max(measured)

    for slug, variants in by_release.items():
        date = variants[0]['date']
        earlier = [v for key, v in progress.items() if by_release[key][0]['date'] <= date]
        for x in variants:
            x['rank'] = None if x['deprecated'] else rank(x['score'], active['score'])
            x['timeRank'] = None if x['deprecated'] else rank(x['time'], active['time'], True)
            x['costRank'] = None if x['deprecated'] else rank(x['cost'], active['cost'], True)
            x['rankAll'] = rank(x['score'], all_scores)
            x['releaseRank'] = rank(latest.get(slug), latest.values())
            x['progressRankAtRelease'] = rank(progress.get(slug), earlier)
            x['progressPoolAtRelease'] = len(earlier)
    return sorted(catalog, key=lambda x: (x['date'], x['releaseSlug'], x['effortLevel'] or 0), reverse=True)


def validate(catalog, directory):
    """Guard against cached HTML, page shape changes, and mixed snapshots."""
    grouped = collections.defaultdict(list)
    for x in catalog:
        grouped[x['releaseSlug']].append(x)
    if len({x['id'] for x in catalog}) != len(catalog):
        raise ValueError('Duplicate model ID')
    if len(grouped) != len(directory['releases']):
        raise ValueError('Missing or duplicate release')
    for release in directory['releases']:
        slug = release['slug']
        rows = grouped[slug]
        score = max((x['score'] for x in rows if x['score'] is not None), default=None)
        if (len(rows) != release['modelCount'] or score != release['intelligenceIndex']
                or any(x['date'] != release['releaseDate'] or
                       x['deprecated'] != release['isDeprecated'] or
                       x['companySlug'] != release['creator']['slug'] for x in rows)):
            raise ValueError(f'Directory and model page disagree for {slug}. Check cache or use --refresh.')


def releases_csv(catalog, path):
    """One row per model. Efforts with the best values can differ across indices."""
    releases = collections.defaultdict(list)
    for row in catalog:
        releases[row['releaseSlug']].append(row)
    with path.open('w', encoding='utf-8-sig', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['date', 'company', 'release', 'deprecated', 'variants', 'releaseRank',
                         'bestIntelligenceIndex', 'intelligenceVariant', 'timeMinutes', 'costUSD',
                         'bestProgressIndex', 'progressVariant', 'progressRankAtRelease',
                         'progressPoolAtRelease', 'source'])
        for slug, models in releases.items():
            x = models[0]
            def best(key):
                return max((m for m in models if m[key] is not None), key=lambda m: m[key], default={})
            score, progress = best('score'), best('progressIndex')
            writer.writerow([x['date'], x['company'], x['release'], x['deprecated'], len(models),
                             x['releaseRank'], score.get('score'), score.get('name'), score.get('time'),
                             score.get('cost'), progress.get('progressIndex'), progress.get('name'),
                             x['progressRankAtRelease'], x['progressPoolAtRelease'], BASE + '/models/' + slug])


def build(rows, directory, target):
    target.mkdir(parents=True, exist_ok=True)
    catalog = ranked(rows)
    validate(catalog, directory)
    write(target / 'catalog.json', catalog)
    releases_csv(catalog, target / 'releases.csv')
    metadata = {x['creator']['slug']: x['creator'] for x in rows}
    for field, options, label in [('companySlug', 'creatorOptions', 'companies'), ('hosts', 'hostOptions', 'providers')]:
        organizations = []
        for org in directory[options]:
            slug = org['slug']
            subset = [x for x in catalog if slug in x[field]] if field == 'hosts' else [x for x in catalog if x[field] == slug]
            summary = {
                **org, **(metadata.get(slug, {}) if field == 'companySlug' else {}),
                'releases': len({x['releaseSlug'] for x in subset}),
                'currentReleases': len({x['releaseSlug'] for x in subset if not x['deprecated']}),
                'variants': len(subset), 'currentVariants': sum(not x['deprecated'] for x in subset),
            }
            organizations.append(summary)
        write(target / (label + '.json'), organizations)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--refresh', action='store_true', help='Discard existing cached responses')
    args = parser.parse_args()
    build(*collect(args.refresh), OUTPUT)
