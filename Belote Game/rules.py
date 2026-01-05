from typing import List, Optional

from models import Card, Player, Trick, Suite, Team


# ======================================================
# BASIC HELPERS
# ======================================================

def is_atout(card: Card, atout: Suite) -> bool:
    return card.suite == atout


def same_team(p1: Player, p2: Player) -> bool:
    return p1.team == p2.team


# ======================================================
# HAND INSPECTION
# ======================================================

def has_suite(player: Player, suite: Suite) -> bool:
    return any(card.suite == suite for card in player.hand)


def has_atout(player: Player, atout: Suite) -> bool:
    return has_suite(player, atout)


def has_higher_atout(player: Player, atout: Suite, current_highest: Card) -> bool:
    return any(
        card.suite == atout and card.order(True) > current_highest.order(True)
        for card in player.hand
    )


# ======================================================
# TRICK ANALYSIS
# ======================================================

def highest_atout_in_trick(trick: Trick, atout: Suite) -> Optional[Card]:
    atouts = [t.card for t in trick.throws if t.card.suite == atout]
    if not atouts:
        return None
    return max(atouts, key=lambda c: c.order(True))


def highest_following_card(trick: Trick) -> Card:
    leading_suite = trick.leading_suite
    candidates = [
        t.card for t in trick.throws
        if t.card.suite == leading_suite
    ]
    return max(candidates, key=lambda c: c.order(False))


def current_winning_throw(trick: Trick, atout: Suite):
    """
    Returns the Throw that is currently winning the trick.
    """
    highest_atout = highest_atout_in_trick(trick, atout)

    if highest_atout:
        for t in trick.throws:
            if t.card == highest_atout:
                return t

    winning_card = highest_following_card(trick)
    for t in trick.throws:
        if t.card == winning_card:
            return t

    raise RuntimeError("No current winner found")


# ======================================================
# LEGALITY RULES
# ======================================================

def is_legal_play(
    player: Player,
    card: Card,
    trick: Trick,
    atout: Suite
) -> bool:
    # First card of the trick
    if not trick.throws:
        return True

    leading_suite = trick.leading_suite
    winning_throw = current_winning_throw(trick, atout)
    winning_card = winning_throw.card
    winning_player = winning_throw.player

    # --------------------------------------------------
    # Must follow suit
    # --------------------------------------------------
    if has_suite(player, leading_suite):
        return card.suite == leading_suite

    # --------------------------------------------------
    # Cannot follow suit → must cut if possible
    # --------------------------------------------------
    if has_atout(player, atout):
        if card.suite != atout:
            return False

        # Trump already played
        if winning_card.suite == atout:
            # Partner is winning → no mounting obligation
            if same_team(player, winning_player):
                return True

            # Opponent is winning → must overcut if possible
            if has_higher_atout(player, atout, winning_card):
                return card.order(True) > winning_card.order(True)

            return True

        # No trump yet → any trump is fine
        return True

    # --------------------------------------------------
    # No suit, no atout → free play
    # --------------------------------------------------
    return True


def get_legal_moves(
    player: Player,
    trick: Trick,
    atout: Suite
) -> List[Card]:
    return [
        card for card in player.hand
        if is_legal_play(player, card, trick, atout)
    ]


# ======================================================
# TRICK WINNER
# ======================================================

def determine_trick_winner(trick: Trick, atout: Suite) -> Player:
    return current_winning_throw(trick, atout).player


# ======================================================
# SCORING HELPERS (PER TRICK)
# ======================================================

def trick_points(trick: Trick, atout: Suite) -> int:
    return sum(
        card.value(is_atout(card, atout))
        for card in (t.card for t in trick.throws)
    )


# ======================================================
# BELOTE / REBELOTE
# ======================================================

def is_belote_card(card: Card, atout: Suite) -> bool:
    return card.suite == atout and card.number in ("R", "D")


def check_belote(player: Player, card: Card, atout: Suite) -> bool:
    if not is_belote_card(card, atout):
        return False

    needed = "D" if card.number == "R" else "R"
    return any(
        c.suite == atout and c.number == needed
        for c in player.hand
    )
