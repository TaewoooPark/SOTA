"""Export one year of releases, keeping historical comparison ranks separate."""
import csv
import json
from collections import Counter, defaultdict
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / 'data'
START, END = '2025-12-28', '2026-12-28'


def load(name):
    return json.loads((DATA / f'{name}.json').read_text(encoding='utf-8'))


def comparisons():
    # Article charts occasionally combine more than one citation on the same day.
    # Retain the archived order, even for rounded scores that look like ties.
    for kind in ('archive', 'legacy'):
        groups = defaultdict(list)
        for row in load(kind):
            if row['score'] is not None:
                groups[row.get('published', row['date'])].append(row)
        for day, rows in groups.items():
            if not START <= day <= END or len(rows) < 2:
                continue
            assert len({x['slug'] for x in rows}) == len(rows)
            sources = {x['source'] for x in rows}
            if kind == 'archive':
                assert sorted(x['rank'] for x in rows) == list(range(1, len(rows) + 1))
            else:
                assert len(sources) == 1
            for row in rows:
                if kind == 'archive':
                    rank = row['rank']
                else:
                    rank = 1 + sum(peer['score'] > row['score'] for peer in rows)
                others = sources - {row['source']}
                yield row['slug'], {
                    'firstObservedDate': day,
                    'firstObservedScore': row['score'],
                    'firstObservedRank': rank,
                    'comparisonCount': len(rows),
                    'indexVersion': row.get('version'),
                    'dataset': kind,
                    'source': row['source'],
                    'otherComparisonSources': ' | '.join(sorted(others)),
                }


def main():
    releases = {}
    for row in load('catalog'):
        if START <= row['date'] <= END:
            releases[row['releaseSlug']] = row

    first = {}
    for slug, observation in comparisons():
        if slug not in releases:
            continue
        day = observation['firstObservedDate']
        assert day >= releases[slug]['date']
        # Archive is visited first, so a same-day tie keeps the published chart.
        if slug not in first or day < first[slug]['firstObservedDate']:
            first[slug] = observation

    fields = [
        'releaseDate', 'company', 'name', 'firstObservedDate', 'firstObservedScore',
        'firstObservedRank', 'comparisonCount', 'indexVersion', 'dataset', 'source',
        'otherComparisonSources', 'currentIntelligenceRank', 'progressRankAtRelease',
        'progressPoolAtRelease', 'releaseSlug', 'modelUrl',
    ]
    with (DATA / 'year.csv').open('w', newline='', encoding='utf-8-sig') as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        for slug, row in sorted(releases.items(), key=lambda entry: (entry[1]['date'], entry[0])):
            writer.writerow({
                'releaseDate': row['date'], 'company': row['company'], 'name': row['release'],
                **first.get(slug, {}),
                'currentIntelligenceRank': row['releaseRank'],
                'progressRankAtRelease': row['progressRankAtRelease'],
                'progressPoolAtRelease': row['progressPoolAtRelease'],
                'releaseSlug': slug, 'modelUrl': f'https://artificialanalysis.ai/models/{slug}',
            })
    print(f'{len(releases)} releases, {len(first)} observed in comparisons, {len(releases)-len(first)} gaps')
    print(dict(Counter(x['dataset'] for x in first.values())))


if __name__ == '__main__':
    main()
