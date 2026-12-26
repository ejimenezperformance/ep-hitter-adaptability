"""Is pitch-to-pitch velocity adaptability a repeatable hitting skill?
Uses the pitch-level Statcast files built in ep-pitcher-workload (2023-2026, regular season)."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
PITCHES = ROOT.parent / "ep-pitcher-workload" / "data" / "raw" / "pitches_{}.parquet"
SWING = {"swinging_strike", "swinging_strike_blocked", "foul", "foul_tip", "hit_into_play",
         "foul_bunt", "missed_bunt", "bunt_foul_tip"}
WHIFF = {"swinging_strike", "swinging_strike_blocked", "missed_bunt"}
OFF = {"CH", "FS", "SL", "ST", "SV", "CU", "KC", "FO", "SC", "KN"}
FB = {"FF", "SI"}
COLS = ["game_pk", "game_year", "batter", "pitch_type", "release_speed", "at_bat_number", "pitch_number", "description"]


def swings(p: pd.DataFrame) -> pd.DataFrame:
    p = p.dropna(subset=["release_speed"]).sort_values(["game_pk", "at_bat_number", "pitch_number"])
    p["prev_speed"] = p.groupby(["game_pk", "at_bat_number"])["release_speed"].shift(1)  # same plate appearance only
    p = p[p["prev_speed"].notna()].copy()
    p["dv"] = p["release_speed"] - p["prev_speed"]
    p = p[p["description"].isin(SWING)].copy()
    p["whiff"] = p["description"].isin(WHIFF).astype(float)
    return p


def label(s: pd.DataFrame, cls: set, drop: bool) -> pd.DataFrame:
    d = s[s["pitch_type"].isin(cls)].copy()
    big = d["dv"] <= -8 if drop else d["dv"] >= 8
    d["cond"] = np.where(big, "big", np.where(d["dv"].abs() <= 3, "sim", None))
    return d[d["cond"].notna()]


def costs(d: pd.DataFrame, by: list[str], min_n: int) -> pd.DataFrame:
    t = d.groupby(by + ["cond"])["whiff"].agg(["sum", "count"]).unstack("cond")
    t.columns = [f"{a}_{b}" for a, b in t.columns]
    t = t[(t["count_big"] >= min_n) & (t["count_sim"] >= min_n)]
    t["cost"] = t["sum_big"] / t["count_big"] - t["sum_sim"] / t["count_sim"]
    t["whiff"] = (t["sum_big"] + t["sum_sim"]) / (t["count_big"] + t["count_sim"])
    return t


def corr_ci(a, b, ids, n_boot=1000, rng=None):
    rng = rng or np.random.default_rng(1)
    a, b, ids = np.asarray(a), np.asarray(b), np.asarray(ids)
    r = float(np.corrcoef(a, b)[0, 1])
    u = np.unique(ids)
    idx = {i: np.where(ids == i)[0] for i in u}
    bs = []
    for _ in range(n_boot):
        k = np.concatenate([idx[i] for i in rng.choice(u, len(u))])
        bs.append(np.corrcoef(a[k], b[k])[0, 1])
    return {"r": r, "lo": float(np.percentile(bs, 2.5)), "hi": float(np.percentile(bs, 97.5))}


def split_half(d: pd.DataFrame, min_n: int) -> pd.DataFrame:
    d = d.assign(half=d["game_pk"] % 2)
    t = costs(d, ["game_year", "batter", "half"], min_n)
    t["n"] = t[["count_big", "count_sim"]].min(axis=1)
    return t.unstack("half").dropna()


def true_skill(d: pd.DataFrame, min_n: int = 60) -> dict:
    t = costs(d, ["game_year", "batter"], min_n)
    pb, ps = t["sum_big"] / t["count_big"], t["sum_sim"] / t["count_sim"]
    samp = float((pb * (1 - pb) / t["count_big"] + ps * (1 - ps) / t["count_sim"]).mean())
    obs = float(t["cost"].var())
    tv = max(obs - samp, 0.0)
    return {"observed_sd": obs ** 0.5, "sampling_sd": samp ** 0.5, "true_sd": tv ** 0.5, "reliability": tv / obs}


def analyse(d: pd.DataFrame, rng) -> dict:
    out = {"swings": {k: int(v) for k, v in d["cond"].value_counts().items()}}
    lg = d.groupby("cond")["whiff"].mean()
    out["league_whiff"] = {"big": float(lg["big"]), "sim": float(lg["sim"])}
    sh = split_half(d, 30)
    out["split_half"] = {"n": int(len(sh)), "cost_r": float(np.corrcoef(sh[("cost", 0)], sh[("cost", 1)])[0, 1]),
                         "whiff_r": float(np.corrcoef(sh[("whiff", 0)], sh[("whiff", 1)])[0, 1])}
    big = sh[sh[[("n", 0), ("n", 1)]].min(axis=1) >= 60]
    out["split_half_60plus"] = {"n": int(len(big)), "cost_r": float(np.corrcoef(big[("cost", 0)], big[("cost", 1)])[0, 1])}
    # matched-sample whiff% benchmark: same hitters, same number of swings as the smaller condition
    n = sh[[("n", 0), ("n", 1)]].min(axis=1)
    dd = d.assign(half=d["game_pk"] % 2)
    groups = dict(tuple(dd.groupby(["game_year", "batter", "half"])["whiff"]))
    pairs = [[rng.choice(groups[(y, b, h)].to_numpy(), int(k), replace=False).mean() for h in (0, 1)]
             for (y, b), k in n.items()]
    pairs = np.array(pairs)
    out["matched_whiff"] = {"n": int(len(pairs)), "median_swings": int(n.median()),
                            "r": float(np.corrcoef(pairs[:, 0], pairs[:, 1])[0, 1])}
    yy = costs(d, ["game_year", "batter"], 60).reset_index()
    pr = yy.merge(yy.assign(game_year=yy["game_year"] - 1), on=["batter", "game_year"], suffixes=("_t", "_t1"))
    out["year_to_year"] = {"pairs": int(len(pr)), "cost": corr_ci(pr["cost_t"], pr["cost_t1"], pr["batter"], rng=rng),
                           "whiff": corr_ci(pr["whiff_t"], pr["whiff_t1"], pr["batter"], rng=rng)}
    out["true_skill"] = true_skill(d)
    yt = out["year_to_year"]["cost"]
    out["decision"] = "GO" if (yt["r"] >= 0.30 and yt["lo"] > 0) else "NO-GO"
    return out


def main():
    rng = np.random.default_rng(20261226)
    p = pd.concat([pd.read_parquet(str(PITCHES).format(y), columns=COLS) for y in range(2023, 2027)])
    s = swings(p)
    res = {"pitches": int(len(p)), "swings_with_previous_pitch": int(len(s)),
           "offspeed_after_faster": analyse(label(s, OFF, drop=True), rng),
           "fastball_after_slower": analyse(label(s, FB, drop=False), rng)}
    (ROOT / "output").mkdir(exist_ok=True)
    (ROOT / "output" / "results.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
