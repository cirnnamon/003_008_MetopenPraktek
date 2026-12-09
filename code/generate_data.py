"""Pembangkit synthetic cohort (seed 42). BUKAN data mahasiswa nyata.

Selisih antarkelompok di bawah adalah ASUMSI yang ditanam peneliti, sehingga
hasil analisis hanya menguji pipeline, bukan membuktikan efektivitas sistem.
"""
import hashlib
import json
from pathlib import Path
import numpy as np
import pandas as pd
from cat_heuristic import diagnose_concept
from prerequisite_graph import CONCEPTS, node_ids

DATA = Path(__file__).resolve().parents[1] / "data"
SEED = 42
MINUTES = {"A": 30, "B": 48}   # asumsi menit per sesi
GAIN = {"A": 0.45, "B": 0.45}  # asumsi peluang node lemah menjadi paham


def make_item_bank():
    rows = []
    for form, per_node in (("CAT", [1, 2, 3]), ("PRE", None), ("POST", None)):
        for c in CONCEPTS:
            nodes = node_ids(c)
            spec = ([(n, l) for n in nodes for l in per_node] if per_node
                    else list(zip(nodes + [nodes[0]], [1, 2, 3, 2])))
            for k, (n, level) in enumerate(spec, 1):
                iid = f"{form}-{c}-{k:02d}"
                rows.append(dict(item_id=iid, form=form, concept=c, node=n, level=level,
                                 stem=f"[PLACEHOLDER] Butir {iid} tentang node {n}"))
    return pd.DataFrame(rows)


def p_correct(mastered, level):
    return (0.95 if mastered else 0.40) - 0.08 * level


def simulate(codes, groups, bank, rng):
    out = {k: [] for k in ("participants", "responses", "study_time", "cat_log", "expert_validation")}
    abilities = np.sort(rng.uniform(0.35, 0.75, len(codes)))
    nodes = [n for c in CONCEPTS for n in node_ids(c)]
    for code, group, ability in zip(codes, groups, abilities):
        mastery = {n: rng.random() < ability for n in nodes}

        def take(form, state):
            items = bank[bank.form == form].to_dict("records")
            ans = [int(rng.random() < p_correct(state[i["node"]], i["level"])) for i in items]
            out["responses"] += [dict(code=code, stage=form, item_id=i["item_id"], concept=i["concept"],
                                      node=i["node"], correct=a) for i, a in zip(items, ans)]
            return 100 * np.mean(ans)

        pre = take("PRE", mastery)
        cat_bank = bank[bank.form == "CAT"].to_dict("records")
        for c in CONCEPTS:
            res = diagnose_concept(c, cat_bank, lambda i: rng.random() < p_correct(mastery[i["node"]], i["level"]))
            out["cat_log"] += [dict(code=code, concept=c, order=x["order"], item_id=x["item_id"], node=x["node"],
                                    level=x["level"], correct=x["correct"], estimate=x["estimate"]) for x in res["log"]]
            truth = int(sum(not mastery[n] for n in node_ids(c)) >= 2)
            out["expert_validation"].append(dict(code=code, concept=c, rater1=truth,
                                                 rater2=truth if rng.random() > 0.08 else 1 - truth))
        after = {n: m or rng.random() < GAIN.get(group, 0.45) for n, m in mastery.items()}
        post = take("POST", after)
        sus = round(float(np.clip(rng.normal(76, 8), 0, 100)) / 2.5) * 2.5 if group != "B" else np.nan
        out["participants"].append(dict(code=code, group=group, pretest=round(pre, 2),
                                        posttest=round(post, 2), sus=sus))
        for session in range(1, 7):
            minutes = max(10, rng.normal(MINUTES.get(group, 30), 5))
            out["study_time"].append(dict(code=code, session=session, attended=int(rng.random() < 0.95),
                                          minutes_logbook=round(minutes + rng.normal(0, 2), 1),
                                          minutes_system=round(minutes, 1)))
    return {k: pd.DataFrame(v) for k, v in out.items()}


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    rng = np.random.default_rng(SEED)
    DATA.mkdir(exist_ok=True)
    bank = make_item_bank()
    bank.to_csv(DATA / "item_bank.csv", index=False, lineterminator="\n")
    # pasangan berdasarkan urutan kemampuan, lalu diacak A/B dalam tiap pasangan
    groups = [g for _ in range(14) for g in rng.permutation(["A", "B"])]
    sets = {"pilot": ([f"P{i:02d}" for i in range(1, 13)], ["pilot"] * 12),
            "experimen": ([f"R{i:02d}" for i in range(1, 29)], groups)}
    for folder, (codes, grp) in sets.items():
        (DATA / folder).mkdir(exist_ok=True)
        for name, frame in simulate(codes, grp, bank, rng).items():
            frame.to_csv(DATA / folder / f"{name}.csv", index=False, lineterminator="\n")
    hashes = {p.relative_to(DATA).as_posix(): sha256(p) for p in sorted(DATA.rglob("*.csv"))}
    (DATA / "hashes.json").write_text(json.dumps(hashes, indent=2) + "\n", newline="\n")
    print(f"{len(hashes)} berkas data dibuat (sintetis, seed {SEED})")


if __name__ == "__main__":
    main()
