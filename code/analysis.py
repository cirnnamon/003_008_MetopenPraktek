"""Pipeline analisis RQ1, RQ1b, RQ2, RQ3 (data sintetis)."""
import json
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats
from cat_heuristic import WEAK_THRESHOLD, concept_is_weak, score
from generate_data import DATA, sha256

OUT = DATA.parent / "outputs"
MARGIN, BOOT = 5.0, 10_000


def check_integrity():
    hashes = json.loads((DATA / "hashes.json").read_text())
    for name, h in hashes.items():
        if sha256(DATA / name) != h:
            raise ValueError(f"Hash tidak cocok: {name}")
    a = pd.read_csv(DATA / "pilot/participants.csv")
    b = pd.read_csv(DATA / "experimen/participants.csv")
    assert not set(a.code) & set(b.code), "Kebocoran peserta"
    bank = pd.read_csv(DATA / "item_bank.csv")
    assert bank.item_id.is_unique, "item_id ganda antar-form"


def load(folder):
    return {p.stem: pd.read_csv(p) for p in (DATA / folder).glob("*.csv")}


def predictions(cat_log, min_nodes):
    rows = []
    for (code, concept), g in cat_log.groupby(["code", "concept"]):
        weak = [n for n, h in g.groupby("node") if score(h.to_dict("records")) < WEAK_THRESHOLD]
        rows.append((code, concept, int(concept_is_weak(weak, min_nodes))))
    return pd.DataFrame(rows, columns=["code", "concept", "pred"])


def confusion(df):
    tp = int(((df.pred == 1) & (df.rater1 == 1)).sum())
    fp = int(((df.pred == 1) & (df.rater1 == 0)).sum())
    fn = int(((df.pred == 0) & (df.rater1 == 1)).sum())
    return tp, fp, fn, len(df) - tp - fp - fn


def ratio(a, b):
    return a / b if b else float("nan")


def f1(df):
    tp, fp, fn, _ = confusion(df)
    return ratio(2 * tp, 2 * tp + fp + fn) if tp + fp + fn else 0.0


def choose_rule(pilot):
    """Pilih aturan agregasi dari pilot saja; seri -> 2 dari 3."""
    data = {k: predictions(pilot["cat_log"], k).merge(pilot["expert_validation"]) for k in (1, 2, 3)}
    best = lambda codes: max((2, 1, 3), key=lambda k: f1(data[k][data[k].code.isin(codes)]))
    codes = set(data[2].code)
    held = pd.concat([data[best(codes - {c})].query("code == @c") for c in codes])  # LOPO
    return best(codes), f1(held)


def wilson(k, n):
    ci = stats.binomtest(k, n).proportion_ci(method="wilson")
    return [ci.low, ci.high]


def kappa(a, b):
    po = (a == b).mean()
    pe = a.mean() * b.mean() + (1 - a.mean()) * (1 - b.mean())
    return (po - pe) / (1 - pe)


def kr20(responses):
    m = responses.pivot(index="code", columns="item_id", values="correct")
    k, p = m.shape[1], m.mean()
    return k / (k - 1) * (1 - (p * (1 - p)).sum() / m.sum(axis=1).var(ddof=0))


def efficiency(d, rng):
    a, b = (d[d.group == g].minutes.to_numpy() for g in "AB")
    test = stats.mannwhitneyu(a, b, alternative="less")
    delta = np.sign(a[:, None] - b[None, :]).mean()
    reduction = lambda x, y: 100 * (1 - np.median(x) / np.median(y))
    boot = [reduction(rng.choice(a, a.size), rng.choice(b, b.size)) for _ in range(BOOT)]
    return dict(U=test.statistic, p=test.pvalue, cliffs_delta=delta, reduction_pct=reduction(a, b),
                ci95=list(np.percentile(boot, [2.5, 97.5])), shapiro_p=[stats.shapiro(a).pvalue, stats.shapiro(b).pvalue])


def noninferiority(d):
    a, b = (d[d.group == g].gain.to_numpy() for g in "AB")
    test = stats.ttest_ind(a + MARGIN, b, equal_var=False, alternative="greater")
    diff = a.mean() - b.mean()
    va, vb = a.var(ddof=1) / a.size, b.var(ddof=1) / b.size
    se = np.sqrt(va + vb)
    dof = se**4 / (va**2 / (a.size - 1) + vb**2 / (b.size - 1))
    pooled = np.sqrt(((a.size - 1) * a.var(ddof=1) + (b.size - 1) * b.var(ddof=1)) / (a.size + b.size - 2))
    half = stats.t.ppf(0.975, dof) * se
    return dict(diff=diff, p=test.pvalue, ci95=[diff - half, diff + half],
                hedges_g=diff / pooled * (1 - 3 / (4 * (a.size + b.size) - 9)),
                levene_p=stats.levene(a, b).pvalue)


def diagnosis(exp, rule, rng):
    df = predictions(exp["cat_log"], rule).merge(exp["expert_validation"])
    tp, fp, fn, tn = confusion(df)
    groups = [g for _, g in df.groupby("code")]
    boot = []
    for _ in range(2000):  # cluster bootstrap per peserta
        s = pd.concat([groups[i] for i in rng.integers(0, len(groups), len(groups))])
        t, f, n, _ = confusion(s)
        boot.append((ratio(t, t + n), ratio(t, t + f)))
    lo, hi = np.nanpercentile(boot, [2.5, 97.5], axis=0)
    return dict(TP=tp, FP=fp, FN=fn, TN=tn, recall=ratio(tp, tp + fn), precision=ratio(tp, tp + fp),
                f1=f1(df), specificity=ratio(tn, tn + fp), kappa=kappa(df.rater1, df.rater2),
                recall_wilson=wilson(tp, tp + fn), precision_wilson=wilson(tp, tp + fp),
                recall_cluster=[lo[0], hi[0]], precision_cluster=[lo[1], hi[1]])


def participant_table(exp):
    t = exp["study_time"]
    g = t[t.attended == 1].groupby("code").minutes_system
    d = exp["participants"].copy()
    d["minutes"] = d.code.map(g.sum() / g.count())  # rerata menit per sesi hadir
    d["attendance"] = d.code.map(t.groupby("code").attended.mean())
    d["gain"] = d.posttest - d.pretest
    return d


def run():
    check_integrity()
    rng = np.random.default_rng(42)
    pilot, exp = load("pilot"), load("experimen")
    rule, lopo_f1 = choose_rule(pilot)
    d = participant_table(exp)
    result = {"catatan": "DATA SINTETIS: hasil hanya uji pipeline", "rule_min_nodes": rule,
              "lopo_f1": lopo_f1, "kr20_pretest": kr20(exp["responses"].query("stage == 'PRE'"))}
    # ITT: data sintetis lengkap, jadi ITT memakai semua peserta
    for name, sub in (("per_protocol", d[d.attendance >= 0.8]), ("itt", d)):
        result[name] = {"RQ1": efficiency(sub, rng), "RQ1b": noninferiority(sub)}
    result["RQ2"] = diagnosis(exp, rule, rng)
    sus = d[d.group == "A"].sus.dropna()
    t = stats.ttest_1samp(sus, 70, alternative="greater")
    result["RQ3"] = dict(mean=sus.mean(), p=t.pvalue, n=len(sus))
    return result


def main():
    OUT.mkdir(exist_ok=True)
    text = json.dumps(run(), indent=2, default=float)
    (OUT / "hasil.json").write_text(text)
    print(text)


if __name__ == "__main__":
    main()
