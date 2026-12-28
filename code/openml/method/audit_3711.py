"""Recheck MLP matrix products that emit NumPy warnings during task 3711.

Run as a single-threaded diagnostic in the OpenML reproduction environment.
The estimator always receives the original result. A second contraction checks
flagged matrix products only. The number of warnings depends on the BLAS build.
"""
from collections import Counter
from unittest.mock import patch
import warnings

import retrain
import numpy as np
from sklearn.neural_network import _multilayer_perceptron as mlp


def main():
    if not __debug__:
        raise RuntimeError('Run without -O')
    retrain.read_only_sdk()
    original = mlp.safe_sparse_dot
    flags = Counter()
    calls = checked = 0
    max_error = 0.0

    def observe(a, b, **kwargs):
        nonlocal calls, checked, max_error
        calls += 1
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter('always', RuntimeWarning)
            actual = original(a, b, **kwargs)
        if not caught:
            return actual
        for entry in caught:
            if not (issubclass(entry.category, RuntimeWarning)
                    and str(entry.message).endswith('encountered in matmul')):
                raise entry.message
            flags[str(entry.message)] += 1
        assert a.ndim == b.ndim == 2
        assert all(np.isfinite(arr).all() for arr in [a, b, actual])
        # Avoid the matrix-multiply backend for this reference calculation.
        expected = np.einsum('ij,jk->ik', a, b, optimize=False)
        assert np.isfinite(expected).all()
        np.testing.assert_allclose(actual, expected, rtol=1e-10, atol=1e-10)
        max_error = max(max_error, float(np.abs(actual - expected).max()))
        checked += 1
        return actual

    with patch.object(mlp, 'safe_sparse_dot', observe):
        retrain.verify(3711)
    assert calls > 0
    print('MLP products observed:', calls)
    print('Flagged products rechecked:', checked)
    print('Warnings:', dict(flags))
    if checked:
        print('Largest absolute difference from einsum:', max_error)


if __name__ == '__main__':
    main()
