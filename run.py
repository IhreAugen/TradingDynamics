"""Restore the pinned 2025–2026 panel and run the original analysis."""
import argparse
import csv
import hashlib
import io
import os
from pathlib import Path
import subprocess
import sys
import time
import urllib.request
from collections import defaultdict
from zipfile import ZipFile

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
SOURCES = ('base/TradingScale/data/sources.csv', 'base/TradingScale/extra/sources.csv',
           'dyn/fresh/source.csv', 'dyn/nov/source.csv')
FIELDS = ('op', 'cl', 'quote', 'buy', 'count')


def inventory():
    groups = defaultdict(list)
    for i, name in enumerate(SOURCES):
        with (ROOT / name).open(encoding='utf-8', newline='') as stream:
            for row in csv.DictReader(stream):
                key = row['symbol'] + '_' + (row.get('venue') or row['market'])
                if i >= 2:
                    key += '_' + str(int(row['month']))
                groups[Path(name).parent / (key + '.npz')].append(row)
    rows = [row for group in groups.values() for row in group]
    if (len(groups), len(rows), len({row['url'] for row in rows}), sum(int(r['rows']) for r in rows)) != (108, 276, 276, 12078720):
        raise ValueError('Source manifest size or coverage has changed')
    return groups


def digest(data):
    return hashlib.sha256(data).hexdigest()


def field_digest(path):
    h = hashlib.sha256()
    with np.load(path, allow_pickle=False) as data:
        for field in FIELDS:
            h.update(np.asarray(data[field], dtype='<f8').tobytes())
    return h.hexdigest()


def download(row):
    url = row['url']
    if not url.startswith('https://data.binance.vision/data/'):
        raise ValueError('Unexpected archive host')
    for attempt in range(3):
        try:
            with urllib.request.urlopen(url, timeout=45) as response:
                data = response.read()
            break
        except OSError:
            if attempt == 2:
                raise
            time.sleep(2 ** attempt)
    if digest(data) != row['sha256']:
        raise ValueError(f'Archived SHA-256 differs for {url}')
    with ZipFile(io.BytesIO(data)) as z:
        with z.open(z.namelist()[0]) as stream:
            has_header = not stream.read(64).split(b',')[0].isdigit()
    frame = pd.read_csv(io.BytesIO(data), compression='zip', header=None,
                        skiprows=int(has_header), usecols=[0, 1, 4, 7, 8, 10])
    if len(frame) != int(row['rows']):
        raise ValueError(f'Unexpected length for {url}')
    return {field: frame[index].to_numpy(float) for field, index in zip(FIELDS, (1, 4, 7, 10, 8))}


def restore(archive=None, offline=False):
    groups = inventory()
    hashes = {Path(line.split()[1]): line.split()[0] for line in
              (ROOT / 'PANEL.sha256').read_text(encoding='utf-8').splitlines()}
    if hashes.keys() != groups.keys():
        raise ValueError('Panel files do not match manifests')
    for i, (rel, rows) in enumerate(sorted(groups.items()), 1):
        dest = ROOT / rel
        if not dest.exists():
            print(f'[{i}/108] {rel}', flush=True)
            if offline and not archive:
                raise FileNotFoundError(f'{rel} missing. Run python run.py or pass --archive PATH')
            tmp = dest.with_suffix('.npz.part')
            try:
                if archive:
                    with ZipFile(archive) as z:
                        tmp.write_bytes(z.read(rel.as_posix()))
                else:
                    parts = [download(r) for r in sorted(rows, key=lambda r: int(r['month']))]
                    with tmp.open('wb') as stream:
                        np.savez_compressed(stream, **{k: np.concatenate([p[k] for p in parts]) for k in FIELDS})
                if field_digest(tmp) != hashes[rel]:
                    raise ValueError(f'Reconstructed fields differ for {rel}')
                os.replace(tmp, dest)
            finally:
                tmp.unlink(missing_ok=True)
        elif field_digest(dest) != hashes[rel]:
            raise ValueError(f'Existing data changed. Move {rel} aside before restoring.')
    print('Panel verified: 108 snapshots, 276 source archives, 12,078,720 rows.', flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--archive', type=Path, help='Local Dynamics.zip. No network needed.')
    parser.add_argument('--offline', action='store_true', help='Never download data.')
    parser.add_argument('--data-only', action='store_true', help='Restore and check data, skip analysis.')
    args = parser.parse_args()
    restore(args.archive, args.offline)
    if not args.data_only:
        env = dict(os.environ, FORWARD_BASE=str(ROOT/'base'/'TradingScale'), NOV_CHECK='0')
        env.pop('PYTHONOPTIMIZE', None)
        subprocess.run([sys.executable, str(ROOT/'dyn'/'reproduce.py')], cwd=ROOT, env=env, check=True)
