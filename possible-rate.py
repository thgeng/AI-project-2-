import random
from itertools import combinations
from collections import Counter
import math

# Define card ranks and suits
RANKS = '23456789TJQKA'
SUITS = 'shdc'

# Generate a standard 52-card deck
def generate_deck():
    return [r + s for r in RANKS for s in SUITS]

# Hand evaluation: score hand strength (simplified for performance)
def hand_rank(hand):
    #Converts card ranks into numbers (e.g. 2 → 2, A → 14) for comparison.
    ranks = sorted(['--23456789TJQKA'.index(r) for r, s in hand], reverse=True)
    #Extracts suits from the hand.
    suits = [s for r, s in hand]
    #count how many times each rank appears.
    counts = Counter(ranks)
    #sorted list of those counts (e.g. [3, 2] means three-of-a-kind + pair).
    freq = sorted(counts.values(), reverse=True)
    #the ranks involved, sorted.
    unique_ranks = sorted(counts.keys(), reverse=True)
    #Checks if it's a flush (all cards same suit) or a straight (consecutive values).
    flush = len(set(suits)) == 1
    straight = all(ranks[i] - 1 == ranks[i + 1] for i in range(len(ranks) - 1))

    if flush and straight:
        return (8, ranks[0])  # straight flush
    if freq[0] == 4:
        return (7, unique_ranks)  # four of a kind
    if freq[0] == 3 and freq[1] == 2:
        return (6, unique_ranks)  # full house
    if flush:
        return (5, ranks)  # flush
    if straight:
        return (4, ranks[0])  # straight
    if freq[0] == 3:
        return (3, unique_ranks)  # three of a kind
    if freq[0] == 2 and freq[1] == 2:
        return (2, unique_ranks)  # two pair
    if freq[0] == 2:
        return (1, unique_ranks)  # one pair
    return (0, ranks)  # high card

# Compare two hands
def compare_hands(hand1, hand2):
    return hand_rank(hand1) > hand_rank(hand2)

# Simulate one game
def simulate_game(hole_cards, num_simulations=1000):
    wins = 0
    total = 0
    #Start counters for wins and total simulations.
    for _ in range(num_simulations):
        deck = generate_deck()
        for card in hole_cards:
            deck.remove(card)
        #Loop num_simulations times. Start with a full deck, remove your 2 hole cards.
        opp_hole = random.sample(deck, 2)
        for card in opp_hole:
            deck.remove(card)

        #Randomly draw 2 hole cards for the opponent, and remove them from the deck too.
        community = random.sample(deck, 5)
        
#Draw 5 random community cards (flop + turn + river).
        my_best = max(combinations(hole_cards + community, 5), key=hand_rank)
        opp_best = max(combinations(opp_hole + community, 5), key=hand_rank)

        if compare_hands(my_best, opp_best):
            wins += 1
        elif hand_rank(my_best) == hand_rank(opp_best):
            wins += 0.5  # split pot

        total += 1

    return wins / total

# Example usage
hole_cards = ['Qh', 'Jh']
win_prob = simulate_game(hole_cards, num_simulations=1000)
win_prob
