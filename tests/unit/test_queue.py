import pytest
from src.nodes.queue_node import ConsistentHashRing

def test_consistent_hashing():
    nodes = ["node1", "node2", "node3"]
    ring = ConsistentHashRing(nodes, virtual_nodes=10)
    
    # Kunci yang sama harus selalu diarahkan ke node yang sama
    target1 = ring.get_node("task_123")
    target2 = ring.get_node("task_123")
    assert target1 == target2
    
    # Pastikan distribusi (minimal node harus terpilih)
    distribution = set()
    for i in range(100):
        distribution.add(ring.get_node(f"task_{i}"))
    assert len(distribution) > 1 # Menunjukkan distribusi berjalan