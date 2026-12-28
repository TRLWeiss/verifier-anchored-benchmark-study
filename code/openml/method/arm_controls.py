"""Recompute the fold comparison, gradient check and two controls for OpenML 3672."""
import csv
import hashlib
import io
import json
import re

from retrain import ROOT, read_only_sdk, reference, requests
from learned_arm import LearnedArmClassifier, geometry, initialize, nll
import numpy as np
from sklearn.metrics import roc_auc_score


def read(name):
    return json.loads((ROOT / 'controls' / name).read_bytes())


def arff(key):
    source = read('sources.json')[key]
    if not source['url'].startswith('https://openml.org/'):
        raise ValueError('Unexpected URL')
    response = requests.get(source['url'], timeout=(15, 90))
    response.raise_for_status()
    data = response.content
    if hashlib.sha256(data).hexdigest() != source['sha256']:
        raise ValueError(f'Public input changed: {key}')
    header, body = re.split(r'(?im)^\s*@data\s*$', data.decode('utf-8-sig'), maxsplit=1)
    names = re.findall(r'(?im)^\s*@attribute\s+(\S+)', header)
    return csv.DictReader(io.StringIO(body), fieldnames=names, skipinitialspace=True)


def load():
    rows = list(arff('binary'))
    X = np.array([[float(r[f'theta{i}']) for i in range(1, 9)] for r in rows])
    y = np.array([r['binaryClass'] for r in rows])
    assert X.shape == (8192, 8) and set(y) == {'P', 'N'}
    splits = [{'TRAIN': [], 'TEST': []} for _ in range(10)]
    for z in arff('folds'):
        assert int(z['repeat']) == 0
        splits[int(z['fold'])][z['type']].append(int(z['rowid']))
    folds = [(np.array(s['TRAIN']), np.array(s['TEST'])) for s in splits]
    assert all(np.array_equal(np.sort(np.r_[u, v]), np.arange(len(y))) for u, v in folds)
    assert np.array_equal(np.sort(np.concatenate([v for u, v in folds])), np.arange(len(y)))
    return X, y, folds


def compare(y, folds):
    # Run 520653 predates our submission. We only use it for a paired comparison.
    baseline = {(int(z['repeat']), int(z['fold']), int(z['row_id'])): z for z in arff('best')}
    ours = reference(3672)
    assert set(ours) == set(baseline) and len(ours) == len(y)
    gains = []
    fixed = introduced = 0
    for fold, (_, test) in enumerate(folds):
        gain = 0
        for i in test:
            key = (0, fold, int(i))
            old, new = baseline[key], ours[key]
            assert old['truth'] == new[0] == y[i]
            was = ('P' if float(old['confidence.P']) > 0.5 else 'N') == y[i]
            now = new[2] == y[i]
            fixed += int(now and not was)
            introduced += int(was and not now)
            gain += int(now) - int(was)
        gains.append(gain)
    reference_stats = read('report.json')['against_public']
    assert (fixed, introduced, gains) == (reference_stats['corrected'], reference_stats['new_errors'],
                                          reference_stats['fold_gain'])
    print('vs. run 520653:', fixed, 'corrected,', introduced, 'introduced. Fold gains:', gains, flush=True)


def main():
    if not __debug__:
        raise RuntimeError('Run without -O')
    read_only_sdk()
    X, y, folds = load()
    compare(y, folds)
    expected = read('controls.json')
    w = initialize(np.random.default_rng(115))
    ix = folds[0][0][:125]
    trig, target = geometry(X[ix]), (y[ix] == 'P').astype(float)
    _, gradient = nll(w, trig, target, 1e-5)
    approx = np.array([(nll(w+h, trig, target, 1e-5)[0] - nll(w-h, trig, target, 1e-5)[0]) / 2e-6
                       for h in np.eye(26) * 1e-6])
    error = np.max(np.abs(approx - gradient))
    assert error < 1e-7
    print('Max absolute gradient error:', error, flush=True)
    rng = np.random.default_rng(expected['seed'])
    order = rng.permutation(X.shape[1])
    assert (order + 1).tolist() == expected['order_one_based']
    for name in ('training_labels', 'link_order'):
        data = X if name == 'training_labels' else X[:, order]
        prob = np.full(len(y), np.nan)
        for train, test in folds:
            target = rng.permutation(y[train]) if name == 'training_labels' else y[train]
            model = LearnedArmClassifier().fit(data[train], target)
            prob[test] = model.predict_proba(data[test])[:, 1]
        assert np.isfinite(prob).all()
        correct = (prob > 0.5) == (y == 'P')
        auc = roc_auc_score(y == 'P', prob)
        print(name, 'accuracy:', correct.mean(), 'AUC:', auc, flush=True)
        assert int(correct.sum()) == expected[name]['correct']
        assert np.allclose([correct[t].mean() for _, t in folds], expected[name]['by_fold'], atol=1e-8)
        assert abs(auc - expected[name]['auc']) < 1e-6


if __name__ == '__main__':
    main()
