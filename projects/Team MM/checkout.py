"""Inspect the same held-out model that powers Demo.html."""
import argparse
import json
from analyze import ROOT, METHODS, rank


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('market', nargs='?', help='Market code; omit to list markets')
    parser.add_argument('items', nargs='*', help='Products already in basket')
    args = parser.parse_args()
    data = json.loads((ROOT/'results'/'model.json').read_text())
    model = data['model']
    markets = sorted(set(model['counts']) - {'ALL'})
    if not args.market:
        print('Available markets:', ', '.join(markets))
        print('Catalog:', ', '.join(model['catalog']))
        return
    if args.market not in markets or not set(args.items).issubset(model['catalog']):
        parser.error('Unknown market or product. Run without arguments for valid values.')
    print('Market:', args.market, '   Visible basket:', ', '.join(args.items) or '(empty)')
    for method in METHODS:
        results = rank(model, args.market, sorted(set(args.items)), method)
        print(f'{method:19s}  ' + '  |  '.join(f'{i} {s:.3f}' for i,s in results[:3]))
    print('Higher scores rank first within each method.')


if __name__ == '__main__':
    main()
