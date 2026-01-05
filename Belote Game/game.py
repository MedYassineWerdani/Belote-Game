import os
import random

from models import (
    GameState,
    Player,
    Team,
    Phase,
    Round,
    Trick,
    Throw,
    Suite
)

from deck import create_deck, shuffle_deck, deal
from rules import (
    is_legal_play,
    determine_trick_winner,
    trick_points,
    check_belote,
)

from scoring import DIX_DE_DER

from human_input import choose_card



def initialize_game() -> GameState:
    deck = create_deck()
    shuffle_deck(deck)
    hands = deal(deck)

    players = [
        Player(hand=hands[0], team=Team.TEAM1),
        Player(hand=hands[1], team=Team.TEAM2),
        Player(hand=hands[2], team=Team.TEAM1),
        Player(hand=hands[3], team=Team.TEAM2),
    ]

    return GameState(
        players=players,
        dealer_index=0,
        phase=Phase.BUY,
    )




# def start_new_round(game_state: GameState) -> None:
#     game_state.current_round = Round()
#     game_state.current_trick = None
#     game_state.phase = Phase.PLAY
#     game_state.turn_index = (game_state.dealer_index + 1) % 4

def start_new_round(game_state: GameState) -> None:
    game_state.current_round = Round()
    game_state.current_trick = None
    game_state.phase = Phase.PLAY

    game_state.atout = random.choice(list(Suite))
    print(f"\nAtout for this round: {game_state.atout.name}")

    game_state.turn_index = (game_state.dealer_index + 1) % 4


def start_new_trick(game_state: GameState) -> None:
    trick = Trick()
    game_state.current_trick = trick
    game_state.current_round.tricks.append(trick)



def play_card(game_state: GameState, card) -> None:
    player = game_state.players[game_state.turn_index]
    trick = game_state.current_trick
    atout = game_state.atout

    if not is_legal_play(player, card, trick, atout):
        raise ValueError("Illegal move")

    # Belote check (announcement responsibility is here)
    if check_belote(player, card, atout):
        player.belote_announced = True

    player.remove_card(card)
    trick.add_throw(Throw(player, card))

    # Advance turn
    game_state.turn_index = (game_state.turn_index + 1) % 4



def end_trick_if_complete(game_state: GameState):
    trick = game_state.current_trick

    if not trick.is_complete():
        return None

    winner = determine_trick_winner(trick, game_state.atout)
    trick.winner = winner
    trick.points = trick_points(trick, game_state.atout)

    # Winner starts next trick
    game_state.turn_index = game_state.players.index(winner)
    game_state.current_trick = None

    return trick



def prepare_next_round(game_state: GameState) -> None:
    deck = create_deck()
    shuffle_deck(deck)
    hands = deal(deck)

    for i, player in enumerate(game_state.players):
        player.hand = hands[i]
        player.belote_announced = False

    game_state.dealer_index = (game_state.dealer_index + 1) % 4



def end_round(game_state: GameState) -> None:
    game_state.phase = Phase.SCORING
    game_state.dealer_index = (game_state.dealer_index + 1) % 4


def score_round(game_state: GameState) -> None:
    round_points = {Team.TEAM1: 0, Team.TEAM2: 0}

    for trick in game_state.current_round.tricks:
        round_points[trick.winner.team] += trick.points

    # Dix de der
    last_trick = game_state.current_round.tricks[-1]
    round_points[last_trick.winner.team] += DIX_DE_DER

    # Belote
    for player in game_state.players:
        if player.belote_announced:
            round_points[player.team] += 20

    # Apply to total score
    for team in round_points:
        game_state.scores[team] += round_points[team]

    print("\nRound scores:", round_points)
    print("Total scores:", game_state.scores)


    
def clear_screen():
    os.system("cls" if os.name == "nt" else "clear")





def game_loop() -> None:
    game_state = initialize_game()
    TARGET_SCORE = 2000

    while max(game_state.scores.values()) < TARGET_SCORE:
        start_new_round(game_state)

        while game_state.phase == Phase.PLAY:
            if game_state.current_trick is None:
                start_new_trick(game_state)

            player = game_state.players[game_state.turn_index]
            trick = game_state.current_trick

            clear_screen()
            print(f"Player {game_state.turn_index + 1} ({player.team.name})")
            print(f"Atout: {game_state.atout.name}")
            print("Current trick:", [t.card for t in trick.throws])


            card = choose_card(player)

            if not is_legal_play(player, card, trick, game_state.atout):
                print("Illegal move.")
                input("Press Enter...")
                continue

            play_card(game_state, card)

            if trick.is_complete():
                completed_trick = end_trick_if_complete(game_state)

                clear_screen()
                print("Trick completed!")
                print("Cards played:", [t.card for t in completed_trick.throws])
                print("Winner:", completed_trick.winner.team)
                print("Points:", completed_trick.points)

                input("\nPress Enter to continue...")


            if game_state.current_round.is_complete():
                score_round(game_state)
                game_state.phase = Phase.SCORING

        prepare_next_round(game_state)

    print("\n🎉 GAME OVER 🎉")
    print("Final scores:", game_state.scores)




game_loop()
