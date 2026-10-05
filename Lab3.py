import math
# 1. UTILITY MODEL & ASSUMPTIONS
# Activities: (Name, Duration, Utility A, Utility B)
activities = {
    'Coding': (2, 10, -5),
    'Research': (3, 12, -6),
    'Movie': (3, -5, 12),
    'Sleep': (2, -2, 10),
    'Eat Outside': (2, -4, 8),
    'Game': (1, -3, 9),
    'Reading': (2, 8, -8)
}

class GameNode:
    def __init__(self, name, path=None, is_max=True):
        self.name = name
        self.children = []
        self.path = path if path else []
        self.is_max = is_max
        self.value = self.calculate_terminal_utility()

    def calculate_terminal_utility(self):
        # U(s) = U_A - U_B
        u_a = sum(activities[act][1] for act in self.path)
        u_b = sum(activities[act][2] for act in self.path)
        return u_a - u_b

    def add_child(self, child_node):
        self.children.append(child_node)

# 2. CONSTRUCT THE GAME TREE (A -> B -> A)
def build_tree():
    root = GameNode("Start", [], is_max=True)
    level_1_actions = ['Coding', 'Research', 'Movie']
    level_2_actions = ['Sleep', 'Eat Outside', 'Game']
    level_3_actions = ['Reading', 'Movie']

    for a1 in level_1_actions:
        node1 = GameNode(a1, [a1], is_max=False)
        root.add_child(node1)
        for a2 in level_2_actions:
            node2 = GameNode(a2, [a1, a2], is_max=True)
            node1.add_child(node2)
            for a3 in level_3_actions:
                node3 = GameNode(a3, [a1, a2, a3], is_max=False)
                node2.add_child(node3)
    return root

# Global counters
stats = {'mm_gen': 1+3+9+18, 'mm_eval': 0, 'mm_pruned': 0,
        'ab_gen': 1+3+9+18, 'ab_eval': 0, 'ab_pruned': 0}

# 3. MINIMAX ALGORITHM
def minimax(node):
    if not node.children:
        stats['mm_eval'] += 1
        return node.value, node.path

    if node.is_max:
        best_val = -math.inf
        best_path = None
        for child in node.children:
            val, path = minimax(child)
            if val > best_val:
                best_val = val
                best_path = path
        return best_val, best_path
    else:
        best_val = math.inf
        best_path = None
        for child in node.children:
            val, path = minimax(child)
            if val < best_val:
                best_val = val
                best_path = path
        return best_val, best_path

# 4. ALPHA-BETA PRUNING
def alpha_beta(node, alpha, beta):
    if not node.children:
        stats['ab_eval'] += 1
        return node.value, node.path

    if node.is_max:
        best_val = -math.inf
        best_path = None
        for child in node.children:
            val, path = alpha_beta(child, alpha, beta)
            if val > best_val:
                best_val = val
                best_path = path
            alpha = max(alpha, best_val)
            if alpha >= beta:
                print(f"[Pruned] at MAX node '{node.name}' (alpha={alpha} >= beta={beta}). Pruning remaining branches.")
                stats['ab_pruned'] += len(node.children) - node.children.index(child) - 1
                break
        return best_val, best_path
    else:
        best_val = math.inf
        best_path = None
        for child in node.children:
            val, path = alpha_beta(child, alpha, beta)
            if val < best_val:
                best_val = val
                best_path = path
            beta = min(beta, best_val)
            if alpha >= beta:
                print(f"[Pruned] at MIN node '{node.name}' (alpha={alpha} >= beta={beta}). Pruning remaining branches.")
                stats['ab_pruned'] += len(node.children) - node.children.index(child) - 1
                break
        return best_val, best_path

if __name__ == "__main__":
    root = build_tree()
   
    print("--- MINIMAX ---")
    mm_val, mm_path = minimax(root)
    print(f"Optimal Path: {' -> '.join(mm_path)}")
    print(f"Final Utility (U_A - U_B): {mm_val}\n")

    print("--- ALPHA-BETA PRUNING ---")
    ab_val, ab_path = alpha_beta(root, -math.inf, math.inf)
    print(f"\nOptimal Path: {' -> '.join(ab_path)}")
    print(f"Final Utility (U_A - U_B): {ab_val}\n")

    assert mm_val == ab_val and mm_path == ab_path, "Algorithms produced different results!"

    print("--- COMPARISON TABLE ---")
    print(f"{'Algorithm':<15} | {'Nodes Generated':<15} | {'Nodes Evaluated':<15} | {'Nodes Pruned'}")
    print("-" * 65)
    print(f"{'Minimax':<15} | {stats['mm_gen']:<15} | {stats['mm_eval']:<15} | {stats['mm_pruned']}")
    print(f"{'Alpha-Beta':<15} | {stats['ab_gen']:<15} | {stats['ab_eval']:<15} | {stats['ab_pruned']}")


# TASK 7: (Move Ordering Investigation)
# move_ordering.py
import math
from minimax_alphabeta import build_tree, alpha_beta, stats

def sort_tree(node, heuristic_type):
    # heuristic_type: 'good' (MAX explores highest first, MIN lowest first)
    # 'poor' (MAX explores lowest first, MIN highest first)
    if not node.children:
        return
   
    # We estimate child value by peaking at their terminal utility potential
    if node.is_max:
        node.children.sort(
            key=lambda c: c.calculate_terminal_utility(),
            reverse=(heuristic_type == 'good')
        )
    else:
        node.children.sort(
            key=lambda c: c.calculate_terminal_utility(),
            reverse=(heuristic_type == 'poor')
        )
       
    for child in node.children:
        sort_tree(child, heuristic_type)

def test_ordering():
    orderings = ['original', 'good', 'poor']
   
    for order in orderings:
        # Reset tree and stats
        root = build_tree()
        if order != 'original':
            sort_tree(root, order)
           
        stats['ab_eval'] = 0
        stats['ab_pruned'] = 0
       
        print(f"\n--- {order.upper()} ORDERING ---")
        ab_val, _ = alpha_beta(root, -math.inf, math.inf)
        print(f"Nodes Evaluated: {stats['ab_eval']} | Nodes Pruned: {stats['ab_pruned']}")

if __name__ == "__main__":
    test_ordering()

# TASK 8 and 9 (Max-N Multiplayer Extension)

# maxn_multiplayer.py

# N Roommates. Each activity yields (U_A, U_B, U_C)
activities_3p = {
    'Coding': (10, -5, 2),
    'Research': (12, -6, 4),
    'Movie': (-5, 12, 10),
    'Sleep': (-2, 10, 8),
    'Eat Outside': (-4, 8, 12),
    'Game': (-3, 9, 15),
    'Reading': (8, -8, 5)
}

class MaxNNode:
    def __init__(self, name, path=None, player_turn=0, num_players=3):
        self.name = name
        self.children = []
        self.path = path if path else []
        self.player_turn = player_turn
        self.num_players = num_players
        self.value = self.calculate_terminal_utility()

    def calculate_terminal_utility(self):
        # Returns tuple: (u_1, u_2, ..., u_N)
        utilities = [0] * self.num_players
        for act in self.path:
            for i in range(self.num_players):
                utilities[i] += activities_3p[act][i]
        return tuple(utilities)

    def add_child(self, child_node):
        self.children.append(child_node)

def build_maxn_tree(num_players=3):
    # A -> B -> C
    root = MaxNNode("Start", [], player_turn=0)
    level_1 = ['Coding', 'Research']
    level_2 = ['Sleep', 'Eat Outside']
    level_3 = ['Movie', 'Game']

    for a1 in level_1:
        n1 = MaxNNode(a1, [a1], player_turn=1)
        root.add_child(n1)
        for a2 in level_2:
            n2 = MaxNNode(a2, [a1, a2], player_turn=2)
            n1.add_child(n2)
            for a3 in level_3:
                n3 = MaxNNode(a3, [a1, a2, a3], player_turn=0) # terminal
                n2.add_child(n3)
    return root

def max_n(node):
    if not node.children:
        return node.value, node.path
   
    p = node.player_turn
    best_val = None
    best_path = None
   
    for child in node.children:
        val, path = max_n(child)
        # Select the child that maximizes the current player's utility component
        if best_val is None or val[p] > best_val[p]:
            best_val = val
            best_path = path
           
    return best_val, best_path

if __name__ == "__main__":
    root = build_maxn_tree(num_players=3)
    val, path = max_n(root)
    print("--- MAX-N (3 PLAYERS: A, B, C) ---")
    print(f"Optimal Path: {' -> '.join(path)}")
    print(f"Final Utility Vector (U_A, U_B, U_C): {val}")