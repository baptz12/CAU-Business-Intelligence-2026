"""Evaluate checkout rankings on the CAU synthetic market-basket workbook. Python 3.10+."""
import argparse
import csv
import hashlib
import json
import math
import random
import statistics
from collections import Counter, defaultdict
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent
METHODS = ('Global popularity', 'Market popularity', 'Market + basket', 'Item cosine CF')
SEED = 20261125


def read_workbook(path):
    with ZipFile(path) as archive:
        book = ET.fromstring(archive.read('xl/workbook.xml'))
        sheet = next(s for s in book.findall('.//{*}sheet') if s.get('name') == 'Transactions')
        rel = next(v for k, v in sheet.attrib.items() if k.endswith('}id'))
        rels = ET.fromstring(archive.read('xl/_rels/workbook.xml.rels'))
        target = next(r.get('Target') for r in rels if r.get('Id') == rel)
        xml = ET.fromstring(archive.read(target.lstrip('/') if target.startswith('/') else 'xl/' + target))
        strings = []
        if 'xl/sharedStrings.xml' in archive.namelist():
            strings = [''.join(s.itertext()) for s in ET.fromstring(archive.read('xl/sharedStrings.xml'))]
        rows = []
        for row in xml.findall('.//{*}row'):
            fields = [''.join(c.itertext()) for c in row]
            rows.append([strings[int(v)] if c.get('t') == 's' else v for c, v in zip(row, fields)])
    headers = rows.pop(0)
    catalog = sorted(headers[headers.index('Coffee'):])
    clean = []
    for values in rows:
        if len(values) != len(headers):
            raise ValueError('Incomplete transaction row')
        rec = dict(zip(headers, values))
        if not rec['Transaction_ID'].strip() or not rec['Market_ID'].strip():
            raise ValueError('Each transaction requires an ID and market')
        if any(rec[i] not in {'0','1'} for i in catalog):
            raise ValueError(f"Invalid product flag in {rec['Transaction_ID']}")
        items = sorted(i for i in catalog if rec[i] == '1')
        if items != sorted(x.strip() for x in rec['Basket_Items'].split(',')) or len(items) != int(rec['Basket_Size']):
            raise ValueError(f"Inconsistent basket in {rec['Transaction_ID']}")
        clean.append(dict(id=rec['Transaction_ID'], market=rec['Market_ID'], items=items))
    if len({r['id'] for r in clean}) != len(clean):
        raise ValueError('Repeated transaction ID')
    return catalog, clean


def split(rows):
    groups = defaultdict(list)
    for row in rows:
        groups[row['market']].append(row)
    train, test = [], []
    for market, group in sorted(groups.items()):
        group.sort(key=lambda r: hashlib.sha256(f"{SEED}/{r['id']}".encode()).digest())
        cut = int(len(group) * .8)
        train.extend(group[:cut])
        test.extend(group[cut:])
    return train, test


def fit(catalog, rows):
    counts = {}
    for market in ['ALL'] + sorted({r['market'] for r in rows}):
        group = [r for r in rows if market == 'ALL' or r['market'] == market]
        freq, pairs = Counter(), defaultdict(Counter)
        for r in group:
            freq.update(r['items'])
            for a in r['items']:
                pairs[a].update(b for b in r['items'] if b != a)
        counts[market] = dict(n=len(group), freq=dict(freq), pairs=dict(pairs))
    return dict(catalog=catalog, counts=counts)


def rank(model, market, visible, method, smoothing=10):
    stats = model['counts']['ALL' if method == METHODS[0] else market]
    result = []
    for item in model['catalog']:
        if item in visible:
            continue
        prior = stats['freq'].get(item, 0) / stats['n']
        score = prior
        if method == METHODS[3] and visible:
            # Cosine similarity between two binary basket-incidence vectors.
            score = statistics.mean(stats['pairs'].get(a, {}).get(item, 0) /
                                    math.sqrt(max(1, stats['freq'].get(a, 0) * stats['freq'].get(item, 0)))
                                    for a in visible)
        if method == METHODS[2] and visible:
            score = statistics.mean((stats['pairs'].get(a, {}).get(item, 0) + smoothing * prior)
                                    / max(1, stats['freq'].get(a, 0) + smoothing) for a in visible)
        result.append((item, score))
    return sorted(result, key=lambda p: (-round(p[1], 12), p[0]))


def write_table(path, rows):
    with path.open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def evaluate(model, test, methods=METHODS, smoothing=10):
    metrics, traces = [], []
    for r in test:
        if len(r['items']) < 2:
            continue
        for method in methods:
            ranks = []
            suggested = set()
            for hidden in r['items']:
                visible = [a for a in r['items'] if a != hidden]
                results = [p[0] for p in rank(model, r['market'], visible, method, smoothing)]
                pos = results.index(hidden) + 1
                ranks.append(pos)
                suggested.update(results[:3])
                traces.append(dict(id=r['id'], market=r['market'], visible='|'.join(visible),
                                   hidden=hidden, method=method, first=results[0], rank=pos, top3='|'.join(results[:3])))
            metrics.append(dict(id=r['id'], market=r['market'], method=method,
                                hit1=statistics.mean(k == 1 for k in ranks),
                                hit3=statistics.mean(k <= 3 for k in ranks),
                                precision3=statistics.mean(k <= 3 for k in ranks) / 3,
                                ndcg3=statistics.mean(1 / math.log2(k + 1) if k <= 3 else 0
                                                      for k in ranks),
                                mrr=statistics.mean(1/k for k in ranks),
                                suggested='|'.join(sorted(suggested))))
    return metrics, traces


def summarize(rows, catalog_size):
    summary = []
    for market in ['ALL'] + sorted({r['market'] for r in rows}):
        for method in METHODS:
            group = [r for r in rows if (market == 'ALL' or r['market'] == market) and r['method'] == method]
            coverage = set().union(*(set(r['suggested'].split('|')) for r in group))
            summary.append(dict(market=market, method=method, baskets=len(group),
                                **{k: statistics.mean(r[k] for r in group)
                                   for k in ['hit1','hit3','precision3','ndcg3','mrr']},
                                catalog_coverage3=len(coverage) / catalog_size))
    return summary


def paired_interval(rows):
    by_id = defaultdict(dict)
    for r in rows:
        by_id[(r['market'], r['id'])][r['method']] = r['hit1']
    groups = defaultdict(list)
    for (market, _), scores in by_id.items():
        groups[market].append(scores[METHODS[2]] - scores[METHODS[1]])
    rng = random.Random(SEED)
    sims = sorted(sum(sum(rng.choices(group, k=len(group))) for group in groups.values())
                  / len(by_id) for _ in range(5000))
    return [sims[124], sims[4874]]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workbook', type=Path, default=ROOT/'data'/'course_baskets.xlsx')
    args = parser.parse_args()
    catalog, rows = read_workbook(args.workbook)
    train, test = split(rows)
    model = fit(catalog, train)
    metrics, traces = evaluate(model, test)
    summary = summarize(metrics, len(catalog))
    out = ROOT/'results'
    out.mkdir(exist_ok=True)
    # Validation is a separate slice of the original training data.
    development, validation = split(train)
    inner_model = fit(catalog, development)
    sensitivity = []
    for alpha in (0, 2, 10, 30, 100):
        scores, _ = evaluate(inner_model, validation, [METHODS[2]], alpha)
        sensitivity.append(dict(smoothing=alpha, fit_baskets=len(development),
                                validation_baskets=len(validation),
                                recall1=statistics.mean(s['hit1'] for s in scores),
                                recall3=statistics.mean(s['hit3'] for s in scores)))
    write_table(out/'smoothing_validation.csv', sensitivity)
    write_table(out/'metrics.csv', summary)
    write_table(out/'predictions.csv', traces)
    write_table(out/'basket_scores.csv', metrics)
    write_table(out/'split.csv', [dict(id=r['id'],market=r['market'],split=label) for label,group in
                                  [('train',train),('test',test)] for r in group])
    data = dict(model=model, summary=summary, interval=paired_interval(metrics), train=len(train),
                test=len(test), masks=len(traces)//len(METHODS), eligible=sum(len(r['items']) >= 2 for r in test))
    (out/'model.json').write_text(json.dumps(data, separators=(',',':')))
    template = (ROOT/'interface.html').read_text()
    (ROOT/'Demo.html').write_text(template.replace('__MODEL_DATA__',json.dumps(data)))
    print(json.dumps({k:v for k,v in data.items() if k!='model' and k!='summary'},indent=2))
    for line in summary:
        print(line)


if __name__ == '__main__':
    main()
