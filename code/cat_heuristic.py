"""Diagnosis CAT heuristik (tanpa IRT): naik level bila benar, turun bila salah."""
from prerequisite_graph import node_ids

WEAK_THRESHOLD = 0.70
MIN_ITEMS, MAX_ITEMS = 5, 8


def score(history):
    """Skor berbobot tingkat kesulitan (1=Easy, 2=Medium, 3=Hard)."""
    total = sum(h["level"] for h in history)
    return sum(h["level"] * h["correct"] for h in history) / total if total else 0.0


def pick_item(items, used, node, level):
    pool = [i for i in items if i["item_id"] not in used]
    # utamakan node yang diminta, lalu level terdekat
    return min(pool, key=lambda i: (i["node"] != node, abs(i["level"] - level), i["item_id"]), default=None)


def diagnose_concept(concept, item_bank, answer):
    """answer(item) -> bool. Mengembalikan log, estimasi, dan node lemah."""
    items = [i for i in item_bank if i["concept"] == concept]
    nodes, level, used, log = node_ids(concept), 2, set(), []
    while len(log) < MAX_ITEMS:
        item = pick_item(items, used, nodes[len(log) % 3], level)
        if item is None:
            break
        correct = int(bool(answer(item)))
        used.add(item["item_id"])
        previous = score(log)
        log.append({**item, "correct": correct, "order": len(log) + 1})
        log[-1]["estimate"] = round(score(log), 3)
        if len(log) >= MIN_ITEMS and abs(log[-1]["estimate"] - previous) < 0.05:
            break
        level = min(3, level + 1) if correct else max(1, level - 1)
    weak = []
    for n in nodes:
        h = [x for x in log if x["node"] == n]
        if h and score(h) < WEAK_THRESHOLD:
            weak.append(n)
    return {"concept": concept, "log": log, "estimate": score(log), "weak_nodes": weak}


def concept_is_weak(weak_nodes, min_nodes=2):
    """Aturan agregasi node -> konsep (default: minimal 2 dari 3 node)."""
    return len(weak_nodes) >= min_nodes
