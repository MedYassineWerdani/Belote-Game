from dataclasses import dataclass, field
from enum import Enum
from typing import List, Optional


# =====================
# ENUMS
# =====================

class Team(Enum):
    TEAM1 = 1
    TEAM2 = 2


class Phase(Enum):
    BUY = 0
    PLAY = 1
    SCORING = 2


class Suite(Enum):
    SPADES = 1
    CLUBS = 2
    DIAMONDS = 3
    HEARTS = 4


# =====================
# CARD
# =====================

@dataclass(frozen=True)
class Card:
    suite: Suite
    number: str

    CARD_NUMBERS = ['7', '8', '9', '10', 'V', 'D', 'R', 'A']

    NUMBER_TO_POINTS = {
        '7':  {'NORMAL': 0,  'ATOUT': 0},
        '8':  {'NORMAL': 0,  'ATOUT': 0},
        '9':  {'NORMAL': 0,  'ATOUT': 14},
        '10': {'NORMAL': 10, 'ATOUT': 10},
        'V':  {'NORMAL': 2,  'ATOUT': 20},
        'D':  {'NORMAL': 3,  'ATOUT': 3},
        'R':  {'NORMAL': 4,  'ATOUT': 4},
        'A':  {'NORMAL': 11, 'ATOUT': 11},
    }

    NUMBER_TO_ORDER = {
        '7':  {'NORMAL': 1,  'ATOUT': 10},
        '8':  {'NORMAL': 2,  'ATOUT': 20},
        '9':  {'NORMAL': 3,  'ATOUT': 70},
        '10': {'NORMAL': 4,  'ATOUT': 50},
        'D':  {'NORMAL': 6,  'ATOUT': 30},
        'R':  {'NORMAL': 7,  'ATOUT': 40},
        'A':  {'NORMAL': 8,  'ATOUT': 60},
        'V':  {'NORMAL': 5,  'ATOUT': 80},
    }

    def same_suite(self, other: "Card") -> bool:
        return self.suite == other.suite

    def value(self, is_atout: bool) -> int:
        return self.NUMBER_TO_POINTS[self.number]['ATOUT' if is_atout else 'NORMAL']

    def order(self, is_atout: bool) -> int:
        return self.NUMBER_TO_ORDER[self.number]['ATOUT' if is_atout else 'NORMAL']

    def __repr__(self) -> str:
        symbols = {
            Suite.SPADES: "♠",
            Suite.CLUBS: "♣",
            Suite.HEARTS: "♥",
            Suite.DIAMONDS: "♦",
        }
        return f"|{self.number}{symbols[self.suite]}|"


# =====================
# PLAYER
# =====================

@dataclass
class Player:
    hand: List[Card]
    team: Team
    belote_announced: bool = False

    def has_card(self, card: Card) -> bool:
        return card in self.hand

    def has_suite(self, suite: Suite) -> bool:
        return any(card.suite == suite for card in self.hand)

    def remove_card(self, card: Card) -> None:
        self.hand.remove(card)


# =====================
# THROW
# =====================

@dataclass
class Throw:
    player: Player
    card: Card


# =====================
# TRICK
# =====================

@dataclass
class Trick:
    throws: List[Throw] = field(default_factory=list)

    @property
    def leading_suite(self) -> Optional[Suite]:
        if not self.throws:
            return None
        return self.throws[0].card.suite

    def is_complete(self) -> bool:
        return len(self.throws) == 4

    def add_throw(self, throw: Throw) -> None:
        self.throws.append(throw)


# =====================
# ROUND
# =====================

@dataclass
class Round:
    tricks: List[Trick] = field(default_factory=list)

    def is_complete(self) -> bool:
        return len(self.tricks) == 8


# =====================
# GAME STATE
# =====================

@dataclass
class GameState:
    players: List[Player]
    dealer_index: int
    phase: Phase
    atout: Optional[Suite] = None
    scores: dict = field(default_factory=lambda: {Team.TEAM1: 0, Team.TEAM2: 0})
    current_round: Optional[Round] = None
    current_trick: Optional[Trick] = None
    turn_index: int = 0
