"""Known-answer tests: the reliability check must find a real skill and must not invent one."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from adaptability import split_half, true_skill  # noqa: E402


def synth(true_sd, n_h=600, swings=200, seed=0):
    rng = np.random.default_rng(seed)
    rows = []
    for b in range(n_h):
        base = rng.normal(0.30, 0.06)
        cost = rng.normal(0.0, true_sd)
        for i in range(swings):
            cond = "big" if rng.random() < 0.45 else "sim"
            p = np.clip(base + (cost if cond == "big" else 0), 0.01, 0.99)
            rows.append((2024, b, i, cond, float(rng.random() < p)))
    return pd.DataFrame(rows, columns=["game_year", "batter", "game_pk", "cond", "whiff"])


def r(sh):
    return np.corrcoef(sh[("cost", 0)], sh[("cost", 1)])[0, 1]


def test_detects_real_skill():
    d = synth(true_sd=0.10, seed=1)
    assert r(split_half(d, 30)) > 0.35
    assert true_skill(d, 60)["reliability"] > 0.4


def test_no_skill_gives_zero():
    d = synth(true_sd=0.0, seed=2)
    assert abs(r(split_half(d, 30))) < 0.1
    assert true_skill(d, 60)["reliability"] < 0.1
