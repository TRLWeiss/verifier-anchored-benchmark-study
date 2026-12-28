"""Verify published artifacts without accounts, network access or installed packages."""
import argparse
import csv
from collections import Counter, defaultdict
from decimal import Decimal
import hashlib
import json
from pathlib import Path
import statistics
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
CODE = ROOT / 'code'


def read(path):
    return json.loads(path.read_bytes())


def table(path):
    with path.open(encoding='utf-8-sig') as stream:
        return list(csv.DictReader(stream, delimiter='\t'))


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run(relative_path, *args):
    subprocess.run([sys.executable, '-B', str(CODE / relative_path), *args], check=True)


def integrity():
    paths = set()
    for line in (ROOT / 'SHA256SUMS').read_text(encoding='utf-8').splitlines():
        checksum, name = line.split('  ', 1)
        path = (ROOT / name).resolve()
        assert ROOT in path.parents and path not in paths and digest(path) == checksum, name
        paths.add(path)
        if path.suffix == '.py':
            compile(path.read_bytes(), name, 'exec')
    assert ROOT / 'verify_all.py' in paths
    for folder in (CODE, ROOT / 'manuscript', ROOT / 'third_party'):
        assert all(p in paths for p in folder.rglob('*.py') if '.venv' not in p.parts and 'cando' not in p.parts)
    print(f'Checksums OK for {len(paths)} files. Python sources compile.', flush=True)


def openml():
    folder = CODE / 'openml'
    prior = defaultdict(dict)
    for r in table(folder / 'prior_scores.tsv'):
        key = (r['task'], r['metric'])
        assert r['run'] not in prior[key]
        prior[key][r['run']] = Decimal(r['value'])
    tasks = table(folder / 'records.tsv')
    scores = {s['task']: s for s in table(folder / 'scores_20261228.tsv')}
    replay = {s['task']: s for s in table(folder / 'controls/retraining.tsv')}
    latest_rows = table(folder / 'controls/replay_20261228.tsv')
    latest = {s['task']: s for s in latest_rows}
    assert len(latest) == len(latest_rows) == 16
    details = {str(s['task']): s for s in read(folder / 'controls/om-independent.json')}
    assert len(tasks) == len(prior) == len(scores) == len(replay) == len(details) == 16
    assert len({t['task'] for t in tasks}) == len({t['run'] for t in tasks}) == 16
    rows = historical = 0
    for row in tasks:
        task, metric = row['task'], row['metric']
        peers = prior[task, metric]
        score, record, audit = scores[task], replay[task], details[task]
        assert row['run'] not in peers and metric in ('predictive_accuracy', 'mean_absolute_error')
        assert score['run'] == row['run'] and score['status'] == 'scored' and score['metric'] == metric
        assert score['source'] == row['task_scores']
        assert len(peers) == int(row['public_runs_before']) == int(score['n_graded_runs']) - 1
        assert row['n_graded_runs'] == score['n_graded_runs'] and row['uploader'] == 'Yuguo Luo'
        better = max if metric == 'predictive_accuracy' else min
        best, ours = better(peers.values()), Decimal(score['value'])
        assert best == Decimal(row['prior']) and ours == Decimal(row['public'])
        assert set(audit['public_top_runs']) == {int(k) for k, v in peers.items() if v == best}
        assert ours != best and better(ours, best) == ours
        assert row['rank'] == score['rank'] == '1' and row['tied_other'] == score['other_ties'] == '0'
        assert int(record['predictions']) == int(row['n']) == audit['predictions']
        assert record['truth_or_label_mismatches'] == '0' and float(record['max_numeric_deviation']) == 0
        current = latest[task]
        assert current['run'] == row['run'] and current['n_predictions'] == row['n']
        assert current['prediction_sha256'] == record['prediction_sha256']
        assert current['changed_truth_or_labels'] == '0' and Decimal(current['max_abs_numeric_deviation']) == 0
        assert abs(ours - Decimal(row['local'])) < Decimal('1e-10')
        assert audit['all_labels_checked'] and audit['all_fold_partitions_disjoint']
        rows += int(row['n'])
        historical += len(peers)
    assert rows == 244642 and historical == 3725
    assert details['3672']['dataset_id'] == details['4377']['dataset_id'] == 807
    arm = read(folder / 'controls/report.json')
    changes = arm['against_public']
    assert arm['metrics']['correct'] == 7639 and changes['theirs'] == 7318
    assert sum(changes['fold_gain']) == changes['corrected'] - changes['new_errors'] == 321
    assert len(changes['fold_gain']) == 10 and min(changes['fold_gain']) > 0
    assert read(folder / 'controls/design.json')['code_sha256'] == digest(folder / 'method/learned_arm.py')
    print(f'OpenML: 16 unique best scores vs {historical} earlier runs. Both replays: {rows} rows each.', flush=True)


def minmax():
    folder = CODE / 'minmax'
    records = {r['题号']: r for r in table(folder / 'records.tsv')}
    receipts = read(folder / 'receipts.json')
    evidence = read(folder / 'evidence.json')
    assert len(records) == len(receipts) == len(evidence) == 3
    for item in evidence:
        key = item['instance']
        payload = receipts[key]['payload']
        assert receipts[key]['http'] == 201 and payload['newRecord'] and payload['verification']['valid']
        assert payload['submissionId'] == records[key]['提交编号']
        assert payload['verification']['score'] == item['candidate_squared_numerator']
        assert Decimal(payload['verification']['displayScore']) == Decimal(records[key]['新分数'])
        assert Decimal(item['reference_display']) == Decimal(records[key]['原分数'])
        assert all(step['cpp_sha256'] == digest(folder / 'star_search.cpp') for step in item['steps'])
    run('minmax/verify.py')


def shape(full):
    folder = CODE / 'shape_packing'
    records = table(folder / 'records.tsv')
    receipts = read(folder / 'receipts.json')
    areas = {r['case']: r for r in table(folder / 'area.tsv')}
    assert len(records) == len(receipts) == len(areas) == len({r['题号'] for r in records}) == 217
    featured = []
    for row in records:
        key = row['题号']
        entry = folder / 'inputs' / (key + '.json')
        geometry = read(entry)
        record = receipts[key]
        result = record['response']['result']
        assert entry == folder / row['证据文件'] and digest(entry) == record['input_sha256']
        assert record['original_note'] == row['原来源']
        assert result['verified'] and result['is_new_record'] and not result['backfilled_geometry']
        assert result['source_note'] == geometry['source_note'] and result['source_note'].startswith('guo |')
        assert geometry['problem_id'] == key and geometry['N'] * 3 == len(geometry['values'])
        before, after = float(row['原纪录']), float(row['新纪录'])
        assert before == result['previous_best_s'] > result['metric_s'] == after == geometry['final_metric']
        assert abs(100 * (1 - after / before) - float(row['降幅百分比'])) <= 5.01e-7
        assert abs(100 * (1 - after / before) - float(areas[key]['public_improvement_pct'])) < 1e-10
        if 'AI agent swarm' in row['原来源']:
            featured.append(key)
    assert len(featured) == 8
    by_source = defaultdict(list)
    for key, entry in areas.items():
        by_source[entry['source_category']].append(float(entry['public_improvement_pct']))
        assert (key in featured) == (entry['source_category'] == 'other attribution')
    assert {k: len(v) for k, v in by_source.items()} == {
        'grid.py': 167, 'grid/rep-tile': 18, 'no source note': 24, 'other attribution': 8}
    assert round(statistics.median(v for group in by_source.values() for v in group), 2) == 10.0
    assert round(statistics.median(by_source['grid.py']), 2) == 11.72
    assert round(statistics.median(by_source['other attribution']), 2) == 2.89
    assert sum(float(a['excess_over_lower_bound_pct']) < 1 for a in areas.values()) == 7
    print('Shape Packing: 217 score/receipt/input matches. Reconstructing',
          'all cases.' if full else 'the 8 featured cases.', flush=True)
    run('shape_packing/method/reproduce.py', *([] if full else featured))


def alps():
    folder = CODE / 'alps_bench'
    run('alps_bench/receipts/verify.py')
    packet = read(folder / 'receipts/packet_validation.json')
    assert packet['exit_code'] == packet['warnings'] == 0
    assert (packet['layout_count'], packet['rectangles']) == (100, 1748)
    pairs = table(folder / 'validation_pairs.tsv')
    assert [int(p['index']) for p in pairs] == list(range(1, 101))
    means = [statistics.mean(Decimal(p[k]) for p in pairs)
             for k in ['first_agg', 'selected_agg', 'selected_cs', 'selected_re']]
    assert means == list(map(Decimal, ['0.65055', '0.72470', '0.96994', '0.47936']))
    changes = Counter(Decimal(p['selected_agg']).compare(Decimal(p['first_agg'])) for p in pairs)
    assert changes == {1: 17, 0: 83} and sum(int(p['changed']) for p in pairs) == 20
    print('ALPS validation: 100 paired scores, +0.07415 mean AGG. Test: leaderboard only.', flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run without -O')
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--all-shapes', action='store_true', help='Regenerate and verify 217 layouts instead of 8')
    args = cli.parse_args()
    integrity()
    openml()
    minmax()
    shape(args.all_shapes)
    alps()
    print('All offline checks passed.')
