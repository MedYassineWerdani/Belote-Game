from typing import List, Dict

from models import Trick, Team


# ======================================================
# CONSTANTS
# ======================================================

BELOTE_BONUS = 20
DIX_DE_DER = 10


# ======================================================
# TRICK-LEVEL SCORING
# ======================================================

def score_trick(trick: Trick) -> int:
    """
    Returns raw points for a trick (no dix de der here).
    """
    return sum(throw.card.value(trick.is_atout(throw.card)) for throw in trick.throws)


# ======================================================
# ROUND SCORING
# ======================================================

def score_round(
    tricks: List[Trick],
    last_trick_team: Team,
    belote_team: Team | None,
    contract_team: Team,
    contract_points: int = 82,
    contre: int = 1
) -> Dict[Team, int]:
    """
    Computes final score of a round.

    contre:
        1 -> normal
        2 -> contrée
        4 -> sur-contrée
    """

    scores = {Team.A: 0, Team.B: 0}

    # --- Sum tricks ---
    for trick in tricks:
        scores[trick.winner.team] += trick.points

    # --- Dix de der ---
    scores[last_trick_team] += DIX_DE_DER

    # --- Belote ---
    if belote_team:
        scores[belote_team] += BELOTE_BONUS

    # --- Contract resolution ---
    if scores[contract_team] < contract_points:
        # Failed contract → opponents take everything
        opponents = Team.A if contract_team == Team.B else Team.B
        scores[opponents] = 162 + (BELOTE_BONUS if belote_team == opponents else 0)
        scores[contract_team] = 0

    # --- Capot ---
    if scores[contract_team] == 162:
        scores[contract_team] = 250
        scores[Team.A if contract_team == Team.B else Team.B] = 0

    # --- Apply contre ---
    scores[Team.A] *= contre
    scores[Team.B] *= contre

    return scores
