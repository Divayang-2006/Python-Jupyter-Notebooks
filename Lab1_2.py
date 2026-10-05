import time
import heapq
from collections import deque

# 1. BASE CLASSES (Nodes and Problem Interface)

class Node:
    def __init__(self, state, parent=None, action=None, path_cost=0):
        self.state = state
        self.parent = parent
        self.action = action
        self.path_cost = path_cost
        self.depth = 0
        if parent:
            self.depth = parent.depth + 1

    def __lt__(self, node):
        return self.path_cost < node.path_cost

    def get_path(self):
        node, path_back = self, []
        while node:
            if node.action:
                path_back.append(node.action)
            node = node.parent
        return list(reversed(path_back))

class Problem:
    def __init__(self, initial):
        self.initial = initial

    def is_goal(self, state):
        raise NotImplementedError

    def get_successors(self, state):
        raise NotImplementedError

    def heuristic(self, state):
        return 0

# 2. SEARCH ALGORITHMS

def track_search(func):
    """Decorator to measure time and node expansions."""
    def wrapper(problem, *args, **kwargs):
        start_time = time.time()
        result, expanded = func(problem, *args, **kwargs)
        end_time = time.time()
        return result, expanded, end_time - start_time
    return wrapper

@track_search
def bfs(problem):
    node = Node(problem.initial)
    if problem.is_goal(node.state): return node, 0
    frontier = deque([node])
    explored = {node.state}
    expanded = 0

    while frontier:
        node = frontier.popleft()
        expanded += 1
        for action, next_state, cost in problem.get_successors(node.state):
            if next_state not in explored:
                child = Node(next_state, node, action, node.path_cost + cost)
                if problem.is_goal(next_state): return child, expanded
                explored.add(next_state)
                frontier.append(child)
    return None, expanded

@track_search
def dfs(problem):
    frontier = [Node(problem.initial)]
    explored = set()
    expanded = 0

    while frontier:
        node = frontier.pop()
        if problem.is_goal(node.state): return node, expanded
        if node.state in explored: continue
        explored.add(node.state)
        expanded += 1
       
        for action, next_state, cost in problem.get_successors(node.state):
            if next_state not in explored:
                child = Node(next_state, node, action, node.path_cost + cost)
                frontier.append(child)
    return None, expanded

@track_search
def ucs(problem):
    # UCS is equivalent to A* with h(n) = 0
    return a_star_base(problem, lambda n: n.path_cost)

@track_search
def greedy_bfs(problem):
    return a_star_base(problem, lambda n: problem.heuristic(n.state))

@track_search
def a_star(problem):
    return a_star_base(problem, lambda n: n.path_cost + problem.heuristic(n.state))

def a_star_base(problem, f_cost_func):
    node = Node(problem.initial)
    frontier = []
    heapq.heappush(frontier, (f_cost_func(node), id(node), node))
    explored = {}
    expanded = 0

    while frontier:
        _, _, node = heapq.heappop(frontier)
        if problem.is_goal(node.state): return node, expanded
       
        if node.state in explored and explored[node.state] <= node.path_cost:
            continue
           
        explored[node.state] = node.path_cost
        expanded += 1

        for action, next_state, cost in problem.get_successors(node.state):
            child = Node(next_state, node, action, node.path_cost + cost)
            if next_state not in explored or child.path_cost < explored[next_state]:
                heapq.heappush(frontier, (f_cost_func(child), id(child), child))
    return None, expanded

def dls_base(node, problem, limit, explored):
    if problem.is_goal(node.state):
        return node, 1
    if limit == 0:
        return "cutoff", 1
   
    cutoff_occurred = False
    expanded = 1
    explored[node.state] = node.depth

    for action, next_state, cost in problem.get_successors(node.state):
        child = Node(next_state, node, action, node.path_cost + cost)
        if next_state not in explored or explored[next_state] > child.depth:
            result, exp = dls_base(child, problem, limit - 1, explored)
            expanded += exp
            if result == "cutoff":
                cutoff_occurred = True
            elif result is not None:
                return result, expanded
    return "cutoff" if cutoff_occurred else None, expanded

@track_search
def dls(problem, limit=20):
    result, expanded = dls_base(Node(problem.initial), problem, limit, {})
    return (None if result == "cutoff" else result), expanded

@track_search
def ids(problem, max_depth=50):
    total_expanded = 0
    for depth in range(max_depth):
        result, expanded = dls_base(Node(problem.initial), problem, depth, {})
        total_expanded += expanded
        if result != "cutoff" and result is not None:
            return result, total_expanded
    return None, total_expanded

# 3. MISSIONARIES AND CANNIBALS PROBLEM

class MissionariesCannibals(Problem):
    def __init__(self):
        super().__init__((3, 3, 1))
        self.goal = (0, 0, 0)

    def is_goal(self, state):
        return state == self.goal

    def is_valid(self, state):
        m, c, _ = state
        m_right, c_right = 3 - m, 3 - c
        if m >= 0 and m <= 3 and c >= 0 and c <= 3:
            if (m == 0 or m >= c) and (m_right == 0 or m_right >= c_right):
                return True
        return False

    def get_successors(self, state):
        successors = []
        m, c, b = state
        moves = [(1,0), (2,0), (0,1), (0,2), (1,1)]
       
        for dm, dc in moves:
            if b == 1:  
                new_state = (m - dm, c - dc, 0)
            else:      
                new_state = (m + dm, c + dc, 1)
               
            if self.is_valid(new_state):
                successors.append((f"Move {dm}M {dc}C", new_state, 1))
        return successors

    def heuristic(self, state):
        m, c, _ = state
        return (m + c) / 2


# 4. EXECUTION & COMPARISON

def run_comparison(problem, name, dls_limit):
    print(f"\n{'='*60}")
    print(f"Comparing Algorithms on: {name}")
    print(f"{'='*60}")
   
    algorithms = [
        ("BFS", bfs, {}),
        ("DFS", dfs, {}),
        ("UCS", ucs, {}),
        (f"DLS (limit={dls_limit})", dls, {'limit': dls_limit}),
        ("IDS", ids, {}),
        ("Greedy BFS", greedy_bfs, {}),
        ("A*", a_star, {})
    ]
   
    print(f"{'Algorithm':<20} | {'Found?':<6} | {'Cost/Length':<11} | {'Nodes Exp.':<10} | {'Time (s)'}")
    print("-" * 65)
   
    for algo_name, func, kwargs in algorithms:
        result_node, expanded, exec_time = func(problem, **kwargs)
       
        if result_node:
            path_len = result_node.path_cost
            found = "Yes"
        else:
            path_len = "N/A"
            found = "No"
           
        print(f"{algo_name:<20} | {found:<6} | {str(path_len):<11} | {expanded:<10} | {exec_time:.5f}")


if __name__ == "__main__":
    mc_problem = MissionariesCannibals()
   
    run_comparison(mc_problem, "Missionaries & Cannibals", dls_limit=15)


