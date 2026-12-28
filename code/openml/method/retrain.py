"""Refit published models using official OpenML folds and check every prediction.

Run from any directory. Only public GET and HEAD requests are permitted. The
reference predictions are used for verification, never passed to fit().
"""
import csv
import hashlib
import io
import os
import re
import sys
import tempfile
from pathlib import Path

for name in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ[name] = '1'

import requests
import openml
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
import digits
from learned_arm import LearnedArmClassifier
from standard import model_for

ROOT = Path(__file__).resolve().parents[1]


def read_table(filename):
    with (ROOT / filename).open(encoding='utf-8-sig') as stream:
        return {int(row['task']): row for row in csv.DictReader(stream, delimiter='\t')}


RECORDS = read_table('records.tsv')
AUDIT = read_table('controls/retraining.tsv')


def read_only_sdk():
    original = requests.Session.send

    def send(session, req, **kwargs):
        if req.method not in ('GET', 'HEAD'):
            raise PermissionError('This replay only reads public files')
        return original(session, req, **kwargs)

    requests.Session.send = send
    openml.config.apikey = None
    openml.config.server = 'https://www.openml.org/api/v1/xml'
    if os.environ.get('GUO_OPENML_CACHE'):
        openml.config.set_root_cache_directory(Path(os.environ['GUO_OPENML_CACHE']).resolve())


def model(task):
    if task in (3672, 4377):
        return LearnedArmClassifier()
    if task in (3843, 3858):
        return digits.create()
    return model_for(task)


def scores(content):
    header, rows = content.decode().split('@DATA', 1)
    columns = re.findall('(?im)^@attribute +([^ ]+) +', header)
    out = {}
    for row in csv.DictReader(io.StringIO(rows), fieldnames=columns):
        key = tuple(int(row[name]) for name in ('repeat', 'fold', 'row_id'))
        assert key not in out
        if 'correct' in row:
            conf = {name[11:]: float(value) for name, value in row.items() if name.startswith('confidence.')}
            assert len(conf) == 2 and all(0 <= p <= 1 for p in conf.values()) and abs(sum(conf.values()) - 1) < 1e-9
            out[key] = (row['correct'], row['prediction'], max(conf, key=conf.get), conf[sorted(conf)[1]])
        else:
            out[key] = (float(row['truth']), '', '', float(row['prediction']))
    return out


def reference(task):
    url = RECORDS[task]['predictions']
    if not re.fullmatch(r'https://openml\.org/data/download/\d+/predictions\.arff', url):
        raise ValueError('Unexpected prediction URL')
    with requests.Session() as session:
        session.mount('https://', HTTPAdapter(max_retries=Retry(
            total=3, backoff_factor=1, status_forcelist=[429, 500, 502, 503, 504])))
        response = session.get(url, timeout=(15, 90))
        response.raise_for_status()
    if hashlib.sha256(response.content).hexdigest() != AUDIT[task]['prediction_sha256']:
        raise ValueError(f'OpenML prediction digest changed for task {task}')
    result = scores(response.content)
    assert len(result) == int(RECORDS[task]['n'])
    return result


def verify(k):
    print(f'Task {k} — loading official splits and predictions', flush=True)
    expected = reference(k)
    task = openml.tasks.get_task(k, download_splits=True, download_data=True, download_qualities=False)
    nr, nf, ns = task.get_split_dimensions()
    assert ns == 1 and task.task_id == k
    for r in range(nr):
        for f in range(nf):
            train, test = task.get_train_test_split_indices(repeat=r, fold=f)
            assert not set(train).intersection(test)
            assert set(test) == {j for a, b, j in expected if a == r and b == f}
    run = openml.runs.run_model_on_task(model(k), task, seed=810, n_jobs=1,
                                         upload_flow=False, avoid_duplicate_runs=False)
    with tempfile.TemporaryDirectory() as tmp:
        dest = Path(tmp) / 'export'
        run.to_filesystem(dest, store_model=False)
        current = scores((dest / 'predictions.arff').read_bytes())
    assert current.keys() == expected.keys()
    diff = sum(a[:3] != expected[t][:3] for t, a in current.items())
    eps = max(abs(a[-1] - expected[t][-1]) for t, a in current.items())
    print('task', k, 'predictions', len(current), 'changed truth or labels', diff,
          'max numeric deviation', eps, flush=True)
    assert not diff and eps < 1e-6


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run without -O')
    todo = list(RECORDS) if sys.argv[1:] == ['--all'] else [int(t) for t in sys.argv[1:]] or [3672]
    if not set(todo) <= RECORDS.keys():
        raise ValueError('Choose a task in records.tsv or pass --all')
    read_only_sdk()
    for task_id in todo:
        verify(task_id)
