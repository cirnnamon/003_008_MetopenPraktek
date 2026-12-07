"""Graf prasyarat (DAG) 18 node, 6 konsep inti, materi Struktur Data."""
import networkx as nx

CONCEPTS = {
    "C01": ("Dasar Rekursi dan Pointer", ["Referensi/pointer", "Kasus dasar rekursi", "Pemanggilan rekursif"]),
    "C02": ("Binary Tree dan Traversal", ["Struktur node tree", "Preorder dan inorder", "Postorder dan level order"]),
    "C03": ("Binary Search Tree", ["Sifat BST", "Pencarian dan penyisipan BST", "Penghapusan BST"]),
    "C04": ("AVL Tree", ["Tinggi dan balance factor", "Rotasi tunggal", "Rotasi ganda"]),
    "C05": ("Representasi Graph", ["Vertex dan edge", "Adjacency matrix", "Adjacency list"]),
    "C06": ("Traversal Graph", ["Queue dan stack", "Breadth-First Search", "Depth-First Search"]),
}
# Prasyarat antarkonsep: node terakhir konsep asal -> node pertama konsep tujuan
CONCEPT_EDGES = [("C01", "C02"), ("C02", "C03"), ("C03", "C04"), ("C01", "C05"), ("C05", "C06")]


def node_ids(concept):
    start = (int(concept[1:]) - 1) * 3 + 1
    return [f"N{i:02d}" for i in range(start, start + 3)]


def build_graph():
    g = nx.DiGraph()
    for c, (_, titles) in CONCEPTS.items():
        ids = node_ids(c)
        for n, title in zip(ids, titles):
            g.add_node(n, concept=c, title=title)
        nx.add_path(g, ids)
    for a, b in CONCEPT_EDGES:
        g.add_edge(node_ids(a)[-1], node_ids(b)[0])
    if not nx.is_directed_acyclic_graph(g):
        raise ValueError("Graf prasyarat harus berupa DAG")
    return g


def deepest_weak_prerequisites(graph, weak_nodes):
    """Node lemah yang tidak punya prasyarat lemah lain (titik mulai belajar)."""
    weak = set(weak_nodes)
    return sorted(n for n in weak if not (nx.ancestors(graph, n) & weak))
