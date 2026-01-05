from random import shuffle
from typing import List

from models import Card, Suite


def create_deck() -> List[Card]:
    """
    Creates a standard 32-card Belote deck.
    """
    deck: List[Card] = []

    for suite in Suite:
        for number in Card.CARD_NUMBERS:
            deck.append(Card(suite=suite, number=number))

    return deck


def shuffle_deck(deck: List[Card]) -> None:
    """
    Shuffles the deck in place.
    """
    shuffle(deck)


def deal(deck: List[Card], players_count: int = 4, cards_per_player: int = 8) -> List[List[Card]]:
    """
    Deals cards to players.

    Returns a list of hands.
    """
    hands = [[] for _ in range(players_count)]

    for i in range(players_count * cards_per_player):
        hands[i % players_count].append(deck[i])

    return hands
