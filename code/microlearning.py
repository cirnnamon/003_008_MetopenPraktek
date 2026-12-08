"""Rekomendasi unit materi mikro berdasarkan node lemah."""
from prerequisite_graph import deepest_weak_prerequisites

UNITS = {
    "N01": "Referensi menyimpan alamat objek. Latihan: gambar dua variabel yang menunjuk node yang sama.",
    "N02": "Kasus dasar menghentikan rekursi. Latihan: tentukan kasus dasar faktorial.",
    "N03": "Rekursi memecah masalah menjadi lebih kecil. Latihan: telusuri call stack sum(4).",
    "N04": "Node tree punya data, anak kiri, dan anak kanan. Latihan: buat kelas Node.",
    "N05": "Preorder: akar, kiri, kanan. Inorder: kiri, akar, kanan. Latihan: telusuri tree 3 node.",
    "N06": "Postorder: kiri, kanan, akar. Level order memakai queue.",
    "N07": "Pada BST, kiri < akar < kanan. Latihan: periksa apakah sebuah tree valid.",
    "N08": "Bandingkan kunci lalu turun ke kiri atau kanan. Latihan: sisipkan 5, 3, 8, 4.",
    "N09": "Hapus node: tanpa anak, satu anak, atau dua anak (pakai successor).",
    "N10": "Balance factor = tinggi kiri - tinggi kanan, sah bila -1, 0, atau 1.",
    "N11": "Kasus LL memakai rotasi kanan, RR memakai rotasi kiri.",
    "N12": "Kasus LR: rotasi kiri pada anak lalu kanan. RL sebaliknya.",
    "N13": "Graph terdiri atas vertex dan edge, bisa berarah atau tidak.",
    "N14": "Adjacency matrix berukuran V x V; cek edge O(1).",
    "N15": "Adjacency list hemat memori untuk graph jarang: O(V + E).",
    "N16": "Queue bersifat FIFO, stack bersifat LIFO.",
    "N17": "BFS menjelajah per lapisan memakai queue.",
    "N18": "DFS menjelajah sedalam mungkin memakai stack atau rekursi.",
}


def recommend(graph, weak_nodes):
    """Unit untuk prasyarat terdalam yang lemah lebih dulu."""
    return [{"node": n, "title": graph.nodes[n]["title"], "content": UNITS[n]}
            for n in deepest_weak_prerequisites(graph, weak_nodes)]
