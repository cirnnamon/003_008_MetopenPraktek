"""Algoritma SuperMemo-2 (Wozniak, 1990)."""
from dataclasses import dataclass, replace
from datetime import date, timedelta


@dataclass(frozen=True)
class Card:
    repetition: int = 0
    interval: int = 0
    easiness: float = 2.5
    due: date | None = None


def quality_from_score(score):
    """Skor 0..1 menjadi kualitas 0..5."""
    if not 0 <= score <= 1:
        raise ValueError("score harus 0..1")
    return int(score * 5 + 0.5)


def review(card, quality, today):
    if quality not in range(6):
        raise ValueError("quality harus 0..5")
    ef = max(1.3, card.easiness + 0.1 - (5 - quality) * (0.08 + (5 - quality) * 0.02))
    if quality < 3:
        rep, interval = 0, 1
    else:
        rep = card.repetition + 1
        interval = 1 if rep == 1 else 6 if rep == 2 else round(card.interval * card.easiness)
    return replace(card, repetition=rep, interval=interval, easiness=ef,
                   due=today + timedelta(days=interval))
