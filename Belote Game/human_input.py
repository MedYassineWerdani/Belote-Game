from models import Card, Player


def choose_card(player: Player) -> Card:
    print("\nYour hand:")
    for i, card in enumerate(player.hand):
        print(f"{i}: {card}")

    while True:
        try:
            choice = int(input("Choose card index: "))
            return player.hand[choice]
        except (ValueError, IndexError):
            print("Invalid choice. Try again.")
