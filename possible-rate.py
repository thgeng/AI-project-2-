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

class Node:
    #state = (my_hand, opponent_hand, community_cards)
    def __init__(self, state, parent=None):
        self.state = state  # (my_hand, opp_hand, community)
        self.parent = parent
        self.children = []
        self.visits = 0
        self.wins = 0
    #Upper Confidence Bound formula to balance exploration vs exploitation.
    def ucb1(self, total_simulations, c=math.sqrt(2)):
        if self.visits == 0:
            return float('inf')
        return (self.wins / self.visits) + c * math.sqrt(math.log(total_simulations) / self.visits)
#expension step
def expand_node(node, num_samples=100):
    #Generate child nodes with sampled opponent hands and board
    my_hand = node.state[0]
    deck = generate_deck()
    for card in my_hand:
        deck.remove(card)
    
    for _ in range(num_samples):
        opp_hand = random.sample(deck, 2)
        temp_deck = [c for c in deck if c not in opp_hand]
        community = random.sample(temp_deck, 5)
        state = (my_hand, opp_hand, community)
        node.children.append(Node(state, parent=node))

#simulation step
def simulate_game_state(state):
    #Simulate a complete game and return result: 1 (win), 0.5 (tie), 0 (loss)
    my_hand, opp_hand, community = state
    my_best = max(combinations(my_hand + community, 5), key=hand_rank)
    opp_best = max(combinations(opp_hand + community, 5), key=hand_rank)
    if compare_hands(my_best, opp_best):
        return 1
    elif hand_rank(my_best) == hand_rank(opp_best):
        return 0.5
    return 0

# BACKPROPAGATION
def backpropagate(node, result):
    #Update win statistics up the tree
    while node:
        node.visits += 1
        node.wins += result
        node = node.parent


# MAIN MCTS FUNCTION
def mcts(root_hand, iterations=500):
    #Run Monte Carlo Tree Search starting from known hole cards.
    #Returns the root node with statistics.
    root = Node((root_hand, None, None))
    for _ in range(iterations):
        if not root.children:
            expand_node(root, num_samples=100)  # follow spec: 1000 possible children
        total_visits = sum(child.visits for child in root.children) + 1
        selected = max(root.children, key=lambda n: n.ucb1(total_visits))
        result = simulate_game_state(selected.state)
        backpropagate(selected, result)
    return root


# RUNNING AND PRINTING RESULT
hole_cards = ['Qh', 'Jh']
mcts_root = mcts(hole_cards, iterations=500)
estimated_winrate = mcts_root.wins / mcts_root.visits
print(f"Estimated win rate for {hole_cards}: {estimated_winrate:.2%}")

