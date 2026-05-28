"""
Branch & Bound para TSP — Laboratorio
Instancia: 5 ciudades A, B, C, D, E (asimétrica, no euclidiana)
Estrategias: LIFO (Depth-First), Best-First (Least-Cost)
Instrumentación: exporta árbol completo a JSON y Graphviz DOT
"""
import json, math
from copy import deepcopy

INF = math.inf
CITIES = ['A', 'B', 'C', 'D', 'E']
N = 5

BASE_COSTS = [
    [INF, 14,  4, 10, 20],
    [14, INF,  7,  8, 12],
    [ 4,   5, INF, 16,  3],
    [11,   7, 16, INF,  2],
    [18,  10,  4,  2, INF],
]

MOD_COSTS = [
    [INF, 14,  4, 10, 20],
    [14, INF,  7,  8, 12],
    [ 4,   5, INF, 16, 99],  # C->E modificado
    [11,   7, 16, INF,  2],
    [18,  10,  4,  2, INF],
]

node_counter = 0

def reduce_matrix(mat):
    """Reducción completa de filas y columnas."""
    m = [row[:] for row in mat]
    cost = 0
    for i in range(N):
        vals = [v for v in m[i] if v != INF]
        if not vals: continue
        mn = min(vals)
        if mn == 0: continue
        cost += mn
        m[i] = [v - mn if v != INF else INF for v in m[i]]
    for j in range(N):
        vals = [m[i][j] for i in range(N) if m[i][j] != INF]
        if not vals: continue
        mn = min(vals)
        if mn == 0: continue
        cost += mn
        for i in range(N):
            if m[i][j] != INF:
                m[i][j] -= mn
    return m, cost

def block_edges(mat, frm, to, path):
    m = [row[:] for row in mat]
    for j in range(N): m[frm][j] = INF
    for i in range(N): m[i][to] = INF
    m[to][path[0]] = INF
    return m

def path_str(path):
    return '->'.join(CITIES[i] for i in path)

def mat_serial(m):
    return [['inf' if v == INF else v for v in row] for row in m]

class Node:
    def __init__(self, id_, path, matrix, bound, level, parent_id):
        self.id = id_; self.path = path; self.matrix = matrix
        self.bound = bound; self.level = level; self.parent_id = parent_id
        self.state = 'created'; self.children_ids = []

def create_root(costs):
    global node_counter
    node_counter = 0
    mat, c = reduce_matrix([row[:] for row in costs])
    n = Node(node_counter, [0], mat, c, 0, None)
    node_counter += 1; n.state = 'expanded'
    return n

def expand_node(node, all_nodes):
    global node_counter
    last = node.path[-1]; children = []
    for j in range(N):
        if j in node.path or node.matrix[last][j] == INF: continue
        ec = node.matrix[last][j]
        blocked = block_edges(node.matrix, last, j, node.path)
        nm, rc = reduce_matrix(blocked)
        nb = node.bound + ec + rc
        ch = Node(node_counter, node.path + [j], nm, nb, node.level + 1, node.id)
        node_counter += 1
        node.children_ids.append(ch.id); all_nodes[ch.id] = ch; children.append(ch)
    return children

def run_bnb(costs, strategy='LIFO'):
    global node_counter
    all_nodes = {}; root = create_root(costs); all_nodes[root.id] = root
    incumbent = INF; best_path = None; queue = [root]
    while queue:
        if strategy == 'LIFO': node = queue.pop()
        else: queue.sort(key=lambda n: n.bound); node = queue.pop(0)
        if node.bound >= incumbent: node.state = 'pruned_bound'; continue
        if len(node.path) == N:
            last = node.path[-1]; ret = costs[last][0]
            if ret != INF:
                if node.bound < incumbent:
                    incumbent = node.bound; best_path = node.path + [0]; node.state = 'solution'
                else: node.state = 'pruned_bound'
            else: node.state = 'infeasible'
            continue
        node.state = 'expanded'
        for ch in expand_node(node, all_nodes):
            if ch.bound < incumbent: queue.append(ch)
            else: ch.state = 'pruned_bound'
    return all_nodes, incumbent, best_path

def naive_bnb(costs):
    global node_counter
    all_nodes = {}; root = create_root(costs); all_nodes[root.id] = root
    incumbent = INF; queue = [root]
    while queue:
        queue.sort(key=lambda n: n.bound); node = queue.pop(0)
        if node.bound >= incumbent: node.state = 'pruned_bound'; continue
        if len(node.path) == N:
            last = node.path[-1]; ret = costs[last][0]
            if ret != INF:
                if node.bound < incumbent: incumbent = node.bound; node.state = 'solution'
                else: node.state = 'pruned_bound'
            else: node.state = 'infeasible'
            continue
        node.state = 'expanded'; last = node.path[-1]
        for j in range(N):
            if j in node.path or costs[last][j] == INF: continue
            ec = costs[last][j]; np_ = node.path + [j]
            nb = node.bound + ec
            for r in [i for i in range(N) if i not in np_]:
                cands = [costs[r][k] for k in range(N) if (k not in np_[1:] or k == 0) and costs[r][k] != INF]
                if cands: nb += min(cands)
            ch = Node(node_counter, np_, None, nb, node.level + 1, node.id)
            node_counter += 1; node.children_ids.append(ch.id); all_nodes[ch.id] = ch
            if ch.bound < incumbent: queue.append(ch)
            else: ch.state = 'pruned_bound'
    return all_nodes, incumbent

def to_json_file(all_nodes, incumbent, best_path, fname):
    nodes_list = [{
        'id': n.id, 'path': [CITIES[i] for i in n.path], 'path_str': path_str(n.path),
        'bound': None if n.bound == INF else round(n.bound, 4),
        'state': n.state, 'level': n.level, 'parent_id': n.parent_id,
        'children_ids': n.children_ids,
        'matrix': mat_serial(n.matrix) if n.matrix else None
    } for _, n in sorted(all_nodes.items())]
    data = {'incumbent': None if incumbent == INF else incumbent,
            'best_path': [CITIES[i] for i in best_path] if best_path else None,
            'total_nodes': len(nodes_list), 'nodes': nodes_list}
    with open(fname, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"  {fname}: {len(nodes_list)} nodos, óptimo={data['incumbent']}")

def to_dot(all_nodes, fname):
    sc = {'expanded': 'blue', 'pruned_bound': 'red', 'solution': 'green',
          'infeasible': 'orange', 'created': 'gray'}
    lines = ['digraph TSP_Tree {', '  node [shape=box, fontname="Courier New"];']
    for _, n in sorted(all_nodes.items()):
        b = 'inf' if n.bound == INF else round(n.bound, 2)
        lbl = f"ID: {n.id}\\nCamino: [{path_str(n.path)}]\\nCota: {b}\\nEstado: {n.state}"
        lines.append(f'  Node{n.id} [label="{lbl}", color={sc.get(n.state, "gray")}];')
    for _, n in sorted(all_nodes.items()):
        if n.parent_id is not None:
            lines.append(f'  Node{n.parent_id} -> Node{n.id};')
    lines.append('}')
    with open(fname, 'w') as f: f.write('\n'.join(lines))
    print(f"  {fname}")

if __name__ == '__main__':
    print("=== Branch & Bound — TSP (5 ciudades) ===\n")
    n1, i1, p1 = run_bnb(BASE_COSTS, 'LIFO')
    print("LIFO (Depth-First):"); to_json_file(n1, i1, p1, 'tsp_bb_lifo.json'); to_dot(n1, 'tsp_bb_lifo.dot')

    n2, i2, p2 = run_bnb(BASE_COSTS, 'BEST')
    print("Best-First:"); to_json_file(n2, i2, p2, 'tsp_bb_bestfirst.json'); to_dot(n2, 'tsp_bb_bestfirst.dot')

    n3, i3 = naive_bnb(BASE_COSTS)
    print("Cota Ingenua:"); to_json_file(n3, i3, None, 'tsp_bb_naive.json')

    n4, i4, p4 = run_bnb(MOD_COSTS, 'BEST')
    print("C->E=99 (Best-First):"); to_json_file(n4, i4, p4, 'tsp_bb_modified.json'); to_dot(n4, 'tsp_bb_modified.dot')

    print("\n✓ Exportación completa.")
