from dataclasses import dataclass
from enum import Enum
from random import shuffle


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

@dataclass
class Card :
    CardNumbers = ['7','8','9','V','D','R','A']
    #ardNumbers = ['0','1','2','3','4','5','6']
    NumberToPoints = {
    '7' : { 'NORMAL': 0, 'ATOUT': 0 },
    '8' : { 'NORMAL': 0, 'ATOUT': 0 },
    '9' : { 'NORMAL': 0, 'ATOUT':14 },
    '10': { 'NORMAL':10, 'ATOUT':10 },
    'V' : { 'NORMAL': 2, 'ATOUT':20 },
    'D' : { 'NORMAL': 3, 'ATOUT': 3 },
    'R' : { 'NORMAL': 4, 'ATOUT': 4 },
    'A' : { 'NORMAL':11, 'ATOUT':11 },
}   
    suite : Suite
    number : str

    def same_suite(self,other) : return self.suite == other.suite

    def getValue(self, isAtout :bool):
        if isAtout :
            return self.NumberToPoints[self.number]['ATOUT']
        else :
            return self.NumberToPoints[self.number]['NORMAL']

    




@dataclass
class Player :
    hand : list[Card]
    team : Team

    def has_atout(self , suite : Suite):
        for card in self.hand:
            if card.suite == suite :
                return True
        return False
    
    def can_mount(self,last_card:Card , atout : Suite):
        l = 0 
        for card in self.hand :
            if card.getValue(card.suite == atout) > last_card.getValue(last_card.suite == atout):
                l+=1
        if not l : return True
        return False
    

class Throw:
    player : Player
    card : Card

class Trick:
    throws : list[Throw]
    carry : Player

    def get_carry(self):
        if len(self.throws == 0)
        return None

@dataclass
class Table :
    cards : list[Trick]

@dataclass
class GameState :
    phase : Phase
    dealer : int 
    players : list[Player] 
    table : Table 
    atout : Suite
    target_score : int 
    turn : Player


    def isLegalCard(self ,to_throw : Card):
        if not len(self.table.cards[-1]) ==4 : return True
        atout = self.atout
        last_trick = self.table.cards[-1]
        last_card = last_trick.throws[-1]
        last_card_value = last_card.getValue(last_card.suite == atout)
        carry = last_trick.carry
        card_value = to_throw.getValue(to_throw.suite == atout)

        # We throw based on the first card thrown 
        











        
        


print("--- WELCOME TO THE BELOTE GAME ---")
#GAMELOOP
deck = []
suits = [Suite.CLUBS , Suite.DIAMONDS , Suite.HEARTS , Suite.SPADES]
for i in Card.CardNumbers:
    for j in suits :
        deck.append(Card(j,i))


shuffle(deck)
player_1 = Player(deck[:8],Team.TEAM1)
player_2 = Player(deck[8:16],Team.TEAM2)
player_3 = Player(deck[16:24],Team.TEAM1)
player_4 = Player(deck[24:],Team.TEAM2)

game_state = GameState()
game_state.players= [player_1,player_2,player_3,player_4]
game_state.dealer = 0

#TODO BUYphase

game_state.atout = Suite.SPADES
game_state.target_score = 110

#PLAY PHASE






