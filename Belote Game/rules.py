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
    for card in player.hand:
        if card.suite == atout and card.order(True) > current_highest.order(True):
            return True
    return False


# ======================================================
# TRICK ANALYSIS
# ======================================================

def highest_atout_in_trick(trick: Trick, atout: Suite) -> Optional[Card]:
    atouts = [throw.card for throw in trick.throws if throw.card.suite == atout]
    if not atouts:
        return None
    return max(atouts, key=lambda c: c.order(True))


def highest_following_card(trick: Trick, atout: Suite) -> Card:
    leading_suite = trick.leading_suite
    candidates = []

    for throw in trick.throws:
        card = throw.card
        if card.suite == leading_suite:
            candidates.append(card)

    return max(candidates, key=lambda c: c.order(False))


# ======================================================
# LEGALITY RULES
# ======================================================

def must_follow_suite(player: Player, trick: Trick) -> bool:
    return has_suite(player, trick.leading_suite)


def must_cut(player: Player, trick: Trick, atout: Suite) -> bool:
    if has_suite(player, trick.leading_suite):
        return False
    return has_atout(player, atout)


def must_overcut(player: Player, trick: Trick, atout: Suite) -> bool:
    highest_atout = highest_atout_in_trick(trick, atout)
    if not highest_atout:
        return False
    return has_higher_atout(player, atout, highest_atout)


def is_legal_play(
    player: Player,
    card: Card,
    trick: Trick,
    atout: Suite
) -> bool:
    # First card of the trick: always legal
    if not trick.throws:
        return True

    leading_suite = trick.leading_suite
    highest_atout = highest_atout_in_trick(trick, atout)

    # Must follow suit
    if has_suite(player, leading_suite):
        return card.suite == leading_suite

    # No leading suit, must cut if possible
    if has_atout(player, atout):
        if card.suite != atout:
            return False

        # Must overcut if required
        if highest_atout and has_higher_atout(player, atout, highest_atout):
            return card.order(True) > highest_atout.order(True)

        return True

    # No suit, no atout → free play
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
    highest_atout = highest_atout_in_trick(trick, atout)

    if highest_atout:
        for throw in trick.throws:
            if throw.card == highest_atout:
                return throw.player

    winning_card = highest_following_card(trick, atout)
    for throw in trick.throws:
        if throw.card == winning_card:
            return throw.player

    raise RuntimeError("No winner found (this should never happen)")


# ======================================================
# SCORING HELPERS (PER TRICK)
# ======================================================

def trick_points(trick: Trick, atout: Suite) -> int:
    points = 0
    for throw in trick.throws:
        card = throw.card
        points += card.value(is_atout(card, atout))
    return points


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
