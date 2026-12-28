"""Deterministic proposal generation and route-aware selection."""

from collections import Counter
import json, hashlib
import numpy as np
from shapely import Polygon
from layout import Site, formatted
from cando.evaluation.scorer import LayoutScorer

S = LayoutScorer()
STAGES = [(12, 6), (18, 7), (24, 8)]


def derive(q, seed):
    return int.from_bytes(
        hashlib.sha256(
            (json.dumps(q["elements"], sort_keys=True) + "|" + str(seed)).encode()
        ).digest()[:4],
        "big",
    )


def soft(layout, verbose=False):
    a = S._assembly_evaluator.evaluate(layout)
    g = a.raw_data["groups"]
    b = S._proximity_evaluator.evaluate(layout, g)
    c = S._orientation_evaluator.evaluate(layout, g)
    if verbose:
        print("SOFT", a.feedback[:350], b.feedback[:450], c.feedback[:220], flush=True)
    return 0.3 * a.score + 0.6 * b.score + 0.1 * c.score


def check(q, pred):
    expect = [a for a in q["elements"] if "width" in a]
    assert len(expect) == len(pred) and Counter(t["class"] for t in expect) == Counter(
        t["class"] for t in pred
    )
    for want, t in zip(expect, pred):
        assert want["class"] == t["class"]
        pts = np.asarray(t["polygon"])
        assert pts.shape == (4, 2) and np.isfinite(pts).all()
        poly = Polygon(pts)
        assert poly.is_valid and poly.area > 0.99999 * poly.minimum_rotated_rectangle.area
        dim = np.sort(np.linalg.norm(pts - np.roll(pts, 1, axis=0), axis=1))
        assert np.max(np.abs(dim - np.sort([want["width"], want["height"]] * 2))) < 0.00001


def select(q):
    site = Site(q)
    examples = []
    history = []
    j = 0
    for upper, rerank in STAGES:
        candidates = []
        for _ in range(upper):
            seed = derive(q, j)
            j += 1
            result = site.arrange(seed)
            if result is None:
                continue
            pred, cost = result
            layout = formatted(q, pred)
            scm = soft(layout)
            candidates.append((scm - 0.001 * cost, j, layout, pred, scm, cost))
        for _, trial, layout, pred, scm, cost in sorted(candidates, reverse=True)[:rerank]:
            hc = S._hc_evaluator.evaluate(layout, q)
            event = dict(trial=trial, scm=round(scm, 6), geo=hc.score, penalty=round(cost, 5))
            try:
                flow = S._flow_evaluator.evaluate(layout)
                event["flow"] = flow.score
                event["compliant"] = flow.compliant
            except Exception as e:
                event["error"] = str(type(e).__name__)
                history.append(event)
                continue
            history.append(event)
            good = bool(hc.compliant and flow.compliant)
            examples.append(
                (
                    (good, 0.6 * flow.score + 0.2 * hc.score + 0.2 * scm, -cost, -trial),
                    pred,
                    trial,
                )
            )
            if good:
                break
        if examples and max(a[0] for a in examples)[0]:
            break
    if not examples:
        raise RuntimeError("No completed geometry for input " + q["id"])
    key, plan, pick = max(examples, key=lambda u: u[0])
    check(q, plan)
    return dict(
        id=q["id"],
        elements=plan,
        chosen=pick,
        attempts=history,
        all_routes_and_geometry=key[0],
        proposals=j,
    )
