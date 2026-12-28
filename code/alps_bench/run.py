"""Generate one automatic plan per layout from the ALPS-Bench constraints."""

import argparse
from concurrent.futures import ProcessPoolExecutor
import hashlib
import json
import os
from pathlib import Path
import statistics
import sys
import zipfile

HOME = Path(__file__).resolve().parent


def digest(b):
    return hashlib.sha256(b).hexdigest()


def load_inputs(repo, split):
    manifest = json.loads((HOME / "upstream.json").read_bytes())
    for name, expected in manifest["sources"].items():
        if digest((repo / name).read_bytes()) != expected:
            raise RuntimeError("Unexpected CANDO source file " + name)
    path = repo / "data" / split / (split + "_constraints.jsonl")
    contents = path.read_bytes()
    if digest(contents) != manifest[split + "_constraints"]:
        raise RuntimeError("Unexpected constraints file")
    queries = [json.loads(b) for b in contents.splitlines()]
    if len(queries) != len(set(q["id"] for q in queries)) or len(queries) != 100:
        raise ValueError("Expected 100 unique layouts")
    return queries


def initialize(repo):
    global engine
    for name in (
        "OPENBLAS_NUM_THREADS",
        "OMP_NUM_THREADS",
        "VECLIB_MAXIMUM_THREADS",
        "MKL_NUM_THREADS",
    ):
        os.environ[name] = "1"
    sys.path.insert(0, str(repo / "src"))
    import engine


def generate(q):
    chosen = engine.select(q)
    return {"id": q["id"], "elements": chosen["elements"]}


def evaluate(job):
    query, plan, truth = job
    assert plan["id"] == query["id"] == truth["id"]
    generated = engine.formatted(query, plan["elements"])
    try:
        score = engine.S.score(generated, truth, query)
        return dict(
            id=query["id"], agg=score.score, cs=score.cs.score, re=score.re.score, error=None
        )
    except Exception as error:
        return dict(id=query["id"], agg=0.0, cs=0.0, re=0.0, error=type(error).__name__)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument(
        "--repo",
        type=Path,
        required=True,
        help="Local directory containing the pinned CANDO checkout",
    )
    cli.add_argument("--split", choices=["val", "test"], default="val")
    cli.add_argument("--out", type=Path, required=True, help="A new directory")
    cli.add_argument("--workers", type=int, default=2)
    cli.add_argument(
        "--score",
        action="store_true",
        help="Run the reference scorer on the public validation set",
    )
    cli.add_argument(
        "--sample",
        type=int,
        help="Smoke test on the first N validation cases, no submission archive",
    )
    opt = cli.parse_args()
    if opt.workers < 1:
        cli.error("At least one worker is required")
    if opt.split == "test" and (opt.score or opt.sample is not None):
        cli.error("Test mode only generates the full prediction packet")
    if opt.sample is not None and not 1 <= opt.sample < 100:
        cli.error("Choose between 1 and 99 sample cases")
    repo = opt.repo.resolve()
    queries = load_inputs(repo, opt.split)[: opt.sample]
    out = opt.out.resolve()
    out.mkdir(exist_ok=False, parents=True)
    with ProcessPoolExecutor(opt.workers, initializer=initialize, initargs=(repo,)) as pool:
        plans = []
        for q, row in zip(queries, pool.map(generate, queries), strict=True):
            assert row["id"] == q["id"]
            plans.append(row)
            print("Generated", len(plans), "/", len(queries), flush=True)
        payload = "".join(
            json.dumps(d, separators=(",", ":"), allow_nan=False) + "\n" for d in plans
        ).encode()
        (out / "predictions.jsonl").write_bytes(payload)
        report = dict(split=opt.split, n=len(queries), prediction_sha256=digest(payload))
        if opt.split == "test":
            with zipfile.ZipFile(out / "submission.zip", "x") as z:
                z.writestr(
                    zipfile.ZipInfo("predictions.jsonl", (2026, 12, 24, 0, 0, 0)),
                    payload,
                    compress_type=zipfile.ZIP_DEFLATED,
                )
        if opt.score:
            # Only after all validation predictions have been finalized.
            gold = (repo / "data/val/val.jsonl").read_bytes()
            if digest(gold) != json.loads((HOME / "upstream.json").read_bytes())["val_truth"]:
                raise RuntimeError("Unexpected validation reference data")
            refs = {v["id"]: v for v in map(json.loads, gold.splitlines())}
            jobs = [(q, row, refs[q["id"]]) for q, row in zip(queries, plans, strict=True)]
            scores = []
            for result in pool.map(evaluate, jobs):
                scores.append(result)
                print("Scored", len(scores), "/", len(queries), flush=True)
            (out / "scores.json").write_text(json.dumps(scores, indent=2))
            report["means"] = {
                m: statistics.mean(v[m] for v in scores) for m in ("agg", "cs", "re")
            }
            report["exceptions"] = sum(x["error"] is not None for x in scores)
        (out / "summary.json").write_text(json.dumps(report, indent=2))
        print(report)


if __name__ == "__main__":
    main()
