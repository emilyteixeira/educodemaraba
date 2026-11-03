"""Motor de adaptação por regras (sem IA generativa). Ver docs/PLANO_POC.md §6."""
from dataclasses import dataclass

MIN_LEVEL, MAX_LEVEL = 1, 3
PROMOTE_STREAK = 3
DEMOTE_STREAK = 2
HINT_PENALTY = 3
MIN_XP = 2
ALERT_HINTS = 3
ALERT_WINDOW = 6
ALERT_ACCURACY = 0.5


@dataclass
class AttemptView:
    level: int
    correct: bool
    hints_used: int


def xp_for(correct: bool, level: int, hints_used: int) -> int:
    if not correct:
        return 0
    return max(MIN_XP, 10 * level - HINT_PENALTY * hints_used)


def _streak_at_level(history: list[AttemptView], level: int):
    """Conta a sequência final (mais recente) de tentativas no nível atual."""
    correct_no_hint = wrong = 0
    for a in reversed(history):
        if a.level != level:
            break
        if a.correct and a.hints_used == 0 and wrong == 0:
            correct_no_hint += 1
        elif not a.correct and correct_no_hint == 0:
            wrong += 1
        else:
            break
    return correct_no_hint, wrong


def next_level(history: list[AttemptView], current: int) -> int:
    """history em ordem cronológica, já incluindo a tentativa mais recente."""
    ok, wrong = _streak_at_level(history, current)
    if ok >= PROMOTE_STREAK and current < MAX_LEVEL:
        return current + 1
    if wrong >= DEMOTE_STREAK and current > MIN_LEVEL:
        return current - 1
    return current


def alerts(history: list[AttemptView]) -> list[str]:
    out = []
    if history and history[-1].hints_used >= ALERT_HINTS:
        out.append("Usou todas as dicas na última questão")
    if len(history) >= 2 and not history[-1].correct and not history[-2].correct:
        out.append("2 erros seguidos")
    window = history[-ALERT_WINDOW:]
    if len(window) >= ALERT_WINDOW:
        acc = sum(a.correct for a in window) / len(window)
        if acc < ALERT_ACCURACY:
            out.append(f"Acerto de {acc:.0%} nas últimas {ALERT_WINDOW}")
    return out
