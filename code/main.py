"""Demo interaktif: diagnosis -> materi mikro -> jadwal ulang."""
from datetime import date
import pandas as pd
from cat_heuristic import diagnose_concept
from microlearning import recommend
from prerequisite_graph import CONCEPTS, build_graph
from sm2_scheduler import Card, quality_from_score, review
from generate_data import DATA


def ask(item):
    print(f"\n[{item['item_id']}] level {item['level']}: {item['stem']}")
    return input("Simulasi jawaban, benar? (y/n): ").strip().lower() == "y"


def main():
    print("\n".join(f"{c}: {name}" for c, (name, _) in CONCEPTS.items()))
    concept = input("Pilih konsep: ").strip().upper()
    if concept not in CONCEPTS:
        raise SystemExit("Konsep tidak dikenal")
    bank = pd.read_csv(DATA / "item_bank.csv").query("form == 'CAT'").to_dict("records")
    result = diagnose_concept(concept, bank, ask)
    print(f"\nEstimasi penguasaan: {result['estimate']:.0%}")
    for unit in recommend(build_graph(), result["weak_nodes"]):
        print(f"- {unit['node']} {unit['title']}: {unit['content']}")
    card = review(Card(), quality_from_score(result["estimate"]), date.today())
    print(f"Tinjau ulang pada {card.due}")


if __name__ == "__main__":
    main()
