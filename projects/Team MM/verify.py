"""Independently audit the exported ranks against the workbook and reported metrics."""
import csv
import math
from collections import defaultdict
from pathlib import Path
from statistics import mean
from analyze import METHODS, read_workbook

ROOT = Path(__file__).resolve().parent


def table(stem):
    with (ROOT / 'results' / (stem + '.csv')).open(newline='') as stream:
        return list(csv.DictReader(stream))


def verify():
    catalog, transactions = read_workbook(ROOT / 'data/course_baskets.xlsx')
    source = {row['id']: row for row in transactions}
    partition = table('split')
    assert len(partition) == len(source) == len({r['id'] for r in partition}) == 900
    assert all(source[r['id']]['market'] == r['market'] for r in partition)
    test = {r['id'] for r in partition if r['split'] == 'test'}
    assert len(test) == 180
    assert sum(r['split'] == 'train' for r in partition) == 720
    expected = {(tid, item, method) for tid in test for item in source[tid]['items'] for method in METHODS}
    rows = table('predictions')
    assert len(rows) == len(expected)
    grouped = defaultdict(lambda: defaultdict(list))
    coverage = defaultdict(set)
    for r in rows:
        tid, hidden, method = r['id'], r['hidden'], r['method']
        expected.remove((tid, hidden, method))
        visible = set(r['visible'].split('|'))
        assert visible == set(source[tid]['items']) - {hidden}
        assert r['market'] == source[tid]['market']
        top = r['top3'].split('|')
        assert len(set(top)) == 3 and set(top) <= set(catalog) - visible and top[0] == r['first']
        rank = int(r['rank'])
        assert 1 <= rank <= len(catalog) - len(visible)
        assert (rank <= 3) == (hidden in top)
        if hidden in top:
            assert top.index(hidden) + 1 == rank
        scores = [rank == 1, rank <= 3, (rank <= 3) / 3,
                  1 / math.log2(rank + 1) if rank <= 3 else 0, 1 / rank]
        for market in ('ALL', r['market']):
            grouped[market, method][tid].append(scores)
            coverage[market, method].update(top)
    assert not expected
    summary = table('metrics')
    assert len(summary) == len(grouped)
    for row in summary:
        key = (row['market'], row['method'])
        baskets = grouped.pop(key)
        assert len(baskets) == int(row['baskets'])
        for i, metric in enumerate(['hit1', 'hit3', 'precision3', 'ndcg3', 'mrr']):
            value = mean(mean(mask[i] for mask in masks) for masks in baskets.values())
            assert math.isclose(float(row[metric]), value, abs_tol=1e-12), (key, metric)
        assert math.isclose(float(row['catalog_coverage3']), len(coverage[key]) / len(catalog))
    print(f'Passed: {len(rows)} masks/methods, {len(summary)} metric rows, split and coverage.')


if __name__ == '__main__':
    verify()
